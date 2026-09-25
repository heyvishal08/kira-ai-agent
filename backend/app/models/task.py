"""
Task, TaskStep, and TaskEvent SQLAlchemy entities.
"""

import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    String,
    Text,
    Integer,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    JSON,
    Enum as SQLEnum,
    Index,
)
from sqlalchemy.orm import relationship
from backend.app.database.session import Base
from backend.app.models.enums import TaskStatus, StepStatus, EventType


def generate_uuid() -> str:
    return str(uuid.uuid4())


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Task(Base):
    __tablename__ = "tasks"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    goal = Column(Text, nullable=False)
    status = Column(
        SQLEnum(TaskStatus),
        nullable=False,
        default=TaskStatus.PENDING,
        index=True,
    )
    current_step = Column(Integer, default=0)
    steps_total = Column(Integer, default=0)
    plan_data = Column(JSON, nullable=True)
    final_response = Column(JSON, nullable=True)
    verification_result = Column(JSON, nullable=True)
    error_summary = Column(Text, nullable=True)
    requires_approval = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, index=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    # Relationships
    steps = relationship("TaskStep", back_populates="task", cascade="all, delete-orphan", order_by="TaskStep.step_order")
    events = relationship("TaskEvent", back_populates="task", cascade="all, delete-orphan", order_by="TaskEvent.timestamp")
    tool_calls = relationship("ToolCall", back_populates="task", cascade="all, delete-orphan")
    artifacts = relationship("Artifact", back_populates="task", cascade="all, delete-orphan")
    sources = relationship("Source", back_populates="task", cascade="all, delete-orphan")
    approvals = relationship("Approval", back_populates="task", cascade="all, delete-orphan")


class TaskStep(Base):
    __tablename__ = "task_steps"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    task_id = Column(String(36), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False, index=True)
    step_order = Column(Integer, nullable=False)
    description = Column(Text, nullable=False)
    tool_name = Column(String(100), nullable=True)
    input_params = Column(JSON, nullable=True)
    output_data = Column(JSON, nullable=True)
    status = Column(SQLEnum(StepStatus), nullable=False, default=StepStatus.PENDING, index=True)
    retry_count = Column(Integer, default=0)
    execution_time_seconds = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    # Relationships
    task = relationship("Task", back_populates="steps")


class TaskEvent(Base):
    __tablename__ = "task_events"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    task_id = Column(String(36), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False, index=True)
    event_type = Column(SQLEnum(EventType), nullable=False, index=True)
    summary = Column(String(255), nullable=False)
    payload = Column(JSON, nullable=True)
    step_id = Column(String(36), nullable=True)
    timestamp = Column(DateTime(timezone=True), default=utcnow, index=True)

    # Relationships
    task = relationship("Task", back_populates="events")


# Index for querying task timeline efficiently
Index("ix_task_events_task_timestamp", TaskEvent.task_id, TaskEvent.timestamp)
