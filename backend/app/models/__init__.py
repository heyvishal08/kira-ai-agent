"""
SQLAlchemy models module.
Re-exports all tables so that Base.metadata contains the complete schema.
"""

from backend.app.database.session import Base
from backend.app.models.enums import (
    TaskStatus,
    StepStatus,
    EventType,
    ActionRiskLevel,
    ApprovalStatus,
    ToolCategory,
    MemoryType,
)
from backend.app.models.user import User
from backend.app.models.task import Task, TaskStep, TaskEvent
from backend.app.models.tool import ToolCall, Approval
from backend.app.models.document import Document, DocumentChunk, Artifact, Source
from backend.app.models.memory import Memory
from backend.app.models.evaluation import EvaluationScenario, EvaluationRun

__all__ = [
    "Base",
    "TaskStatus",
    "StepStatus",
    "EventType",
    "ActionRiskLevel",
    "ApprovalStatus",
    "ToolCategory",
    "MemoryType",
    "User",
    "Task",
    "TaskStep",
    "TaskEvent",
    "ToolCall",
    "Approval",
    "Document",
    "DocumentChunk",
    "Artifact",
    "Source",
    "Memory",
    "EvaluationScenario",
    "EvaluationRun",
]
