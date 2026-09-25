"""
ToolCall and Approval SQLAlchemy entities.
"""

from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    Text,
    Float,
    DateTime,
    ForeignKey,
    JSON,
    Enum as SQLEnum,
    Index,
)
from sqlalchemy.orm import relationship
from backend.app.database.session import Base
from backend.app.models.enums import ToolCategory, ActionRiskLevel, ApprovalStatus
from backend.app.models.task import generate_uuid, utcnow


class ToolCall(Base):
    __tablename__ = "tool_calls"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    task_id = Column(String(36), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False, index=True)
    step_id = Column(String(36), nullable=True, index=True)
    tool_name = Column(String(100), nullable=False, index=True)
    category = Column(SQLEnum(ToolCategory), nullable=False)
    risk_level = Column(SQLEnum(ActionRiskLevel), nullable=False)
    input_payload = Column(JSON, nullable=True)
    output_payload = Column(JSON, nullable=True)
    status = Column(String(50), default="pending", index=True)  # pending, success, failed
    execution_time_seconds = Column(Float, default=0.0)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    # Relationships
    task = relationship("Task", back_populates="tool_calls")


class Approval(Base):
    __tablename__ = "approvals"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    task_id = Column(String(36), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False, index=True)
    action_type = Column(String(100), nullable=False)
    risk_level = Column(SQLEnum(ActionRiskLevel), nullable=False)
    description = Column(Text, nullable=False)
    tool_name = Column(String(100), nullable=False)
    payload = Column(JSON, nullable=True)
    status = Column(SQLEnum(ApprovalStatus), default=ApprovalStatus.PENDING, index=True)
    rejection_reason = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    task = relationship("Task", back_populates="approvals")


Index("ix_tool_calls_task_created", ToolCall.task_id, ToolCall.created_at)
Index("ix_approvals_task_status", Approval.task_id, Approval.status)
