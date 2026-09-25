"""
Asynchronous Execution Manager for KIRA tasks.
Runs agent tasks in the background without blocking HTTP requests.
"""

import asyncio
import logging
from typing import Dict, Optional
from backend.app.agents.orchestrator import AgentOrchestrator

logger = logging.getLogger("kira.execution_manager")


class ExecutionManager:
    _instance: Optional["ExecutionManager"] = None

    def __init__(self):
        self._running_tasks: Dict[str, asyncio.Task] = {}
        self.orchestrator = AgentOrchestrator()

    @classmethod
    def get_instance(cls) -> "ExecutionManager":
        if cls._instance is None:
            cls._instance = ExecutionManager()
        return cls._instance

    def submit_task(self, task_id: str) -> asyncio.Task:
        """Schedules a task to run asynchronously in the background."""
        logger.info(f"Submitting background task execution: {task_id}")
        coro = self.orchestrator.execute_task(task_id)
        task = asyncio.create_task(coro)
        self._running_tasks[task_id] = task

        def _cleanup(fut):
            self._running_tasks.pop(task_id, None)
            if fut.exception():
                logger.error(f"Background task {task_id} failed with error: {fut.exception()}")

        task.add_done_callback(_cleanup)
        return task

    def cancel_task(self, task_id: str) -> bool:
        """Cancels an active background execution if running."""
        task = self._running_tasks.get(task_id)
        if task and not task.done():
            task.cancel()
            self._running_tasks.pop(task_id, None)
            logger.info(f"Cancelled background execution for task: {task_id}")
            return True
        return False

    def is_running(self, task_id: str) -> bool:
        task = self._running_tasks.get(task_id)
        return task is not None and not task.done()


execution_manager = ExecutionManager.get_instance()
