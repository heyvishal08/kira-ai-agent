"""
Tasks REST API router for task creation, inspection, cancellation, and approvals.
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.app.database.session import get_db
from backend.app.models.task import Task
from backend.app.models.tool import Approval
from backend.app.models.enums import ApprovalStatus, EventType
from backend.app.models.schemas import (
    TaskCreateRequest,
    TaskResponse,
    TaskDetailResponse,
    TaskEventResponse,
    ApprovalDecisionRequest,
)
from backend.app.services.task_service import TaskService
from backend.app.services.execution_manager import execution_manager

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    request: TaskCreateRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Submits a new task to KIRA.
    Initializes the state machine in PENDING status, queues background execution,
    and returns immediately with the task ID.
    """
    task = await TaskService.create_task(db, request)
    # Dispatch execution in background
    execution_manager.submit_task(task.id)
    return task


@router.get("", response_model=List[TaskResponse])
async def list_tasks(
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """List recent tasks ordered chronologically."""
    tasks = await TaskService.list_tasks(db, limit=limit, offset=offset)
    return tasks


@router.get("/{task_id}", response_model=TaskDetailResponse)
async def get_task(
    task_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Retrieves full execution details, steps, sources, events, and artifacts for a task."""
    task = await TaskService.get_task(db, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID '{task_id}' was not found.",
        )
    return task


@router.post("/{task_id}/cancel", response_model=TaskResponse)
async def cancel_task(
    task_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Halts and cancels an active task execution."""
    execution_manager.cancel_task(task_id)
    task = await TaskService.cancel_task(db, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID '{task_id}' was not found.",
        )
    return task


@router.get("/{task_id}/events", response_model=List[TaskEventResponse])
async def get_task_events(
    task_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Fetches the chronological event log for a given task."""
    events = await TaskService.get_task_events(db, task_id)
    return events


@router.post("/{task_id}/approve", response_model=TaskResponse)
async def approve_task_action(
    task_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Approves a protected tool execution halted in WAITING_FOR_APPROVAL status."""
    task = await TaskService.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    stmt = select(Approval).where(
        Approval.task_id == task_id,
        Approval.status == ApprovalStatus.PENDING,
    )
    result = await db.execute(stmt)
    approval = result.scalar_one_or_none()
    if approval:
        approval.status = ApprovalStatus.APPROVED
        await TaskService.add_event(
            db,
            task_id,
            EventType.APPROVAL_GRANTED,
            f"Action approved: {approval.action_type}",
            payload={"tool": approval.tool_name},
        )
        await db.commit()
        await db.refresh(task)

    return task


@router.post("/{task_id}/reject", response_model=TaskResponse)
async def reject_task_action(
    task_id: str,
    decision: ApprovalDecisionRequest,
    db: AsyncSession = Depends(get_db),
):
    """Rejects a protected tool execution and cancels or marks the step failed."""
    task = await TaskService.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    stmt = select(Approval).where(
        Approval.task_id == task_id,
        Approval.status == ApprovalStatus.PENDING,
    )
    result = await db.execute(stmt)
    approval = result.scalar_one_or_none()
    if approval:
        approval.status = ApprovalStatus.REJECTED
        approval.rejection_reason = decision.rejection_reason or "User rejected action."
        await TaskService.add_event(
            db,
            task_id,
            EventType.APPROVAL_REJECTED,
            f"Action rejected: {approval.action_type}",
            payload={"reason": approval.rejection_reason},
        )
        await db.commit()
        await db.refresh(task)

    return task
