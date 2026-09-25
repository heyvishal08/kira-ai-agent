"""
Evaluation scenarios and run benchmark models.
"""

from sqlalchemy import (
    Column,
    String,
    Text,
    Float,
    Integer,
    Boolean,
    DateTime,
    ForeignKey,
    JSON,
    Index,
)
from sqlalchemy.orm import relationship
from backend.app.database.session import Base
from backend.app.models.task import generate_uuid, utcnow


class EvaluationScenario(Base):
    __tablename__ = "evaluation_scenarios"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(255), nullable=False, unique=True)
    category = Column(String(100), nullable=False, index=True)
    goal_prompt = Column(Text, nullable=False)
    expected_tools = Column(JSON, nullable=True)
    ground_truth_criteria = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    # Relationships
    runs = relationship("EvaluationRun", back_populates="scenario", cascade="all, delete-orphan", order_by="EvaluationRun.executed_at.desc()")


class EvaluationRun(Base):
    __tablename__ = "evaluation_runs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    scenario_id = Column(String(36), ForeignKey("evaluation_scenarios.id", ondelete="CASCADE"), nullable=False, index=True)
    task_id = Column(String(36), nullable=True, index=True)
    status = Column(String(50), default="pending", index=True)  # passed, failed, running
    duration_seconds = Column(Float, default=0.0)
    step_count = Column(Integer, default=0)
    tool_call_count = Column(Integer, default=0)
    retry_count = Column(Integer, default=0)
    verification_passed = Column(Boolean, default=False)
    source_grounding_score = Column(Float, default=0.0)
    metrics_payload = Column(JSON, nullable=True)
    error_details = Column(Text, nullable=True)
    executed_at = Column(DateTime(timezone=True), default=utcnow, index=True)

    # Relationships
    scenario = relationship("EvaluationScenario", back_populates="runs")


Index("ix_evaluation_runs_scenario_executed", EvaluationRun.scenario_id, EvaluationRun.executed_at)
