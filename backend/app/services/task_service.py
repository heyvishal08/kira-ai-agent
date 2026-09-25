"""
Task lifecycle and persistence service.
Manages database operations for Tasks, Steps, Events, Sources, Artifacts, and Approvals.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, desc
from sqlalchemy.orm import selectinload

from backend.app.models.task import Task, TaskStep, TaskEvent
from backend.app.models.tool import ToolCall, Approval
from backend.app.models.document import Source, Artifact
from backend.app.models.enums import TaskStatus, StepStatus, EventType, ActionRiskLevel, ApprovalStatus
from backend.app.models.schemas import TaskCreateRequest, PlanSchema


class TaskService:
    @staticmethod
    async def create_task(db: AsyncSession, req: TaskCreateRequest) -> Task:
        from backend.app.database.session import init_db
        task = Task(
            goal=req.goal,
            status=TaskStatus.PENDING,
            requires_approval=bool(req.require_approval),
            current_step=0,
            steps_total=0,
        )
        try:
            db.add(task)
            await db.flush()
        except Exception as exc:
            if "no such table" in str(exc).lower():
                await init_db()
                db.add(task)
                await db.flush()
            else:
                raise

        # Emit initial TASK_CREATED event
        event = TaskEvent(
            task_id=task.id,
            event_type=EventType.TASK_CREATED,
            summary=f"Task received: {task.goal[:80]}",
            payload={"goal": task.goal, "preferred_tools": req.preferred_tools},
        )
        db.add(event)
        await db.commit()
        await db.refresh(task)
        return task

    @staticmethod
    async def get_task(db: AsyncSession, task_id: str) -> Optional[Task]:
        stmt = (
            select(Task)
            .options(
                selectinload(Task.steps),
                selectinload(Task.events),
                selectinload(Task.sources),
                selectinload(Task.artifacts),
                selectinload(Task.tool_calls),
                selectinload(Task.approvals),
            )
            .where(Task.id == task_id)
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    @staticmethod
    async def list_tasks(
        db: AsyncSession, limit: int = 50, offset: int = 0
    ) -> List[Task]:
        stmt = (
            select(Task)
            .order_by(desc(Task.created_at))
            .limit(limit)
            .offset(offset)
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def add_event(
        db: AsyncSession,
        task_id: str,
        event_type: EventType,
        summary: str,
        payload: Optional[Dict[str, Any]] = None,
        step_id: Optional[str] = None,
    ) -> TaskEvent:
        event = TaskEvent(
            task_id=task_id,
            event_type=event_type,
            summary=summary,
            payload=payload or {},
            step_id=step_id,
        )
        db.add(event)
        await db.commit()
        await db.refresh(event)
        return event

    @staticmethod
    async def get_task_events(db: AsyncSession, task_id: str) -> List[TaskEvent]:
        stmt = (
            select(TaskEvent)
            .where(TaskEvent.task_id == task_id)
            .order_by(TaskEvent.timestamp.asc())
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def set_task_plan(
        db: AsyncSession, task_id: str, plan: PlanSchema
    ) -> Task:
        task = await TaskService.get_task(db, task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")

        task.status = TaskStatus.EXECUTING if not plan.is_direct else TaskStatus.PLANNING
        task.steps_total = len(plan.steps)
        task.plan_data = plan.model_dump()

        # Delete any existing steps
        for step in task.steps:
            await db.delete(step)

        # Create steps
        for step_data in plan.steps:
            step = TaskStep(
                task_id=task.id,
                step_order=step_data.id,
                description=step_data.description,
                tool_name=step_data.tool,
                status=StepStatus.PENDING,
                input_params=step_data.input_hint or {},
            )
            db.add(step)

        event = TaskEvent(
            task_id=task.id,
            event_type=EventType.PLAN_CREATED,
            summary=f"Created {len(plan.steps)}-step execution plan",
            payload=plan.model_dump(),
        )
        db.add(event)
        await db.commit()
        await db.refresh(task)
        return task

    @staticmethod
    async def update_step_status(
        db: AsyncSession,
        step_id: str,
        status: StepStatus,
        output_data: Optional[Dict[str, Any]] = None,
        execution_time: float = 0.0,
    ) -> Optional[TaskStep]:
        stmt = select(TaskStep).where(TaskStep.id == step_id)
        result = await db.execute(stmt)
        step = result.scalar_one_or_none()
        if step:
            step.status = status
            if output_data is not None:
                step.output_data = output_data
            step.execution_time_seconds = execution_time
            await db.commit()
            await db.refresh(step)
        return step

    @staticmethod
    async def add_source(
        db: AsyncSession,
        task_id: str,
        source_data: Dict[str, Any],
    ) -> Source:
        source = Source(
            task_id=task_id,
            claim=source_data.get("claim"),
            source_type=source_data.get("source_type", "document"),
            title=source_data.get("title", "Evidence"),
            url=source_data.get("url"),
            document_id=source_data.get("document_id"),
            page_number=source_data.get("page_number"),
            chunk_id=source_data.get("chunk_id"),
            snippet=source_data.get("snippet", ""),
            confidence_score=source_data.get("confidence_score", 1.0),
        )
        db.add(source)
        await db.commit()
        await db.refresh(source)
        return source

    @staticmethod
    async def add_artifact(
        db: AsyncSession,
        task_id: str,
        title: str,
        artifact_type: str,
        content: Optional[str] = None,
        file_path: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Artifact:
        artifact = Artifact(
            task_id=task_id,
            title=title,
            artifact_type=artifact_type,
            content=content,
            file_path=file_path,
            artifact_metadata=metadata or {},
        )
        db.add(artifact)
        await db.commit()
        await db.refresh(artifact)
        return artifact

    @staticmethod
    async def cancel_task(db: AsyncSession, task_id: str) -> Optional[Task]:
        task = await TaskService.get_task(db, task_id)
        if not task:
            return None
        task.status = TaskStatus.CANCELLED
        event = TaskEvent(
            task_id=task.id,
            event_type=EventType.TASK_CANCELLED,
            summary="Task execution cancelled by user request",
        )
        db.add(event)
        await db.commit()
        await db.refresh(task)
        return task
