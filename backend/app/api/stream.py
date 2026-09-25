"""
Server-Sent Events (SSE) streaming endpoint for live real-time task updates.
"""

import asyncio
import json
import logging
from typing import AsyncGenerator
from fastapi import APIRouter, Request, HTTPException
from sse_starlette.sse import EventSourceResponse

from backend.app.database.session import AsyncSessionLocal
from backend.app.models.enums import TaskStatus
from backend.app.services.task_service import TaskService

router = APIRouter(prefix="/tasks", tags=["Streaming"])
logger = logging.getLogger("kira.stream")


@router.get("/{task_id}/stream")
async def stream_task_events(task_id: str, request: Request):
    """
    Subscribes to real-time execution events for an active task via Server-Sent Events (SSE).
    Streams state transitions, plan steps, tool executions, and verification checks.
    """
    async def event_generator() -> AsyncGenerator[dict, None]:
        last_event_index = 0
        terminal_states = {TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED}
        poll_interval = 0.5  # 500ms poll

        while True:
            # Detect client disconnect
            if await request.is_disconnected():
                logger.info(f"Client disconnected from SSE stream for task {task_id}")
                break

            async with AsyncSessionLocal() as db:
                task = await TaskService.get_task(db, task_id)
                if not task:
                    yield {
                        "event": "error",
                        "data": json.dumps({"error": f"Task {task_id} not found"}),
                    }
                    break

                events = task.events
                # Stream any new events
                if len(events) > last_event_index:
                    for ev in events[last_event_index:]:
                        payload = {
                            "id": ev.id,
                            "task_id": ev.task_id,
                            "event_type": ev.event_type.value,
                            "summary": ev.summary,
                            "payload": ev.payload,
                            "step_id": ev.step_id,
                            "timestamp": ev.timestamp.isoformat() if ev.timestamp else None,
                            "task_status": task.status.value,
                            "current_step": task.current_step,
                            "steps_total": task.steps_total,
                        }
                        yield {
                            "event": "task_event",
                            "data": json.dumps(payload),
                        }
                    last_event_index = len(events)

                # Check if task reached terminal state
                if task.status in terminal_states:
                    final_payload = {
                        "task_id": task.id,
                        "status": task.status.value,
                        "final_response": task.final_response,
                        "verification_result": task.verification_result,
                        "error_summary": task.error_summary,
                    }
                    yield {
                        "event": "task_finished",
                        "data": json.dumps(final_payload),
                    }
                    break

            await asyncio.sleep(poll_interval)

    return EventSourceResponse(event_generator())
