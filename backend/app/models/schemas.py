"""
Pydantic v2 schemas for request validation, structured agent outputs, and API responses.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, ConfigDict
from backend.app.models.enums import (
    TaskStatus,
    StepStatus,
    EventType,
    ActionRiskLevel,
    ApprovalStatus,
    ToolCategory,
)


# ==============================================================================
# Base / Utility Schemas
# ==============================================================================

class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


# ==============================================================================
# Plan & Agent Structured Outputs
# ==============================================================================

class PlanStepSchema(BaseSchema):
    id: int = Field(..., description="1-indexed step identifier")
    description: str = Field(..., description="Actionable step summary")
    tool: str = Field(..., description="Name of the selected tool to execute")
    status: StepStatus = Field(default=StepStatus.PENDING)
    input_hint: Optional[Dict[str, Any]] = Field(default=None, description="Guidance parameters for the step")


class PlanSchema(BaseSchema):
    goal: str = Field(..., description="Interpreted user goal")
    complexity: str = Field(default="moderate", description="direct, moderate, or complex")
    is_direct: bool = Field(default=False, description="True if no tools needed and can answer immediately")
    steps: List[PlanStepSchema] = Field(default_factory=list, description="Ordered steps")
    rationale: str = Field(default="", description="High-level plan execution strategy")


class ToolResultSchema(BaseSchema):
    tool_name: str
    status: str = Field(..., description="success or failed")
    output: Any = Field(default=None)
    error: Optional[str] = Field(default=None)
    execution_time_seconds: float = 0.0
    evidence_extracted: Optional[List[Dict[str, Any]]] = None


class VerificationResultSchema(BaseSchema):
    status: str = Field(..., description="PASS, FAIL, or NEEDS_RETRY")
    score: float = Field(default=1.0, ge=0.0, le=1.0, description="Confidence / grounding score")
    reasons: List[str] = Field(default_factory=list, description="Concrete validation criteria checks")
    missing_sources: List[str] = Field(default_factory=list)
    suggested_action: Optional[str] = None


class SourceSchema(BaseSchema):
    id: Optional[str] = None
    claim: Optional[str] = None
    source_type: str = Field(..., description="document, web, database, python")
    title: str
    url: Optional[str] = None
    document_id: Optional[str] = None
    page_number: Optional[int] = None
    chunk_id: Optional[str] = None
    snippet: str
    confidence_score: float = 1.0


class ArtifactSchema(BaseSchema):
    id: Optional[str] = None
    title: str
    artifact_type: str = Field(..., description="report, chart, data, code")
    file_path: Optional[str] = None
    content: Optional[str] = None
    artifact_metadata: Optional[Dict[str, Any]] = None


class FinalResponseSchema(BaseSchema):
    answer: str = Field(..., description="Executive summary of the completed objective")
    key_findings: List[str] = Field(default_factory=list)
    evidence: List[SourceSchema] = Field(default_factory=list)
    artifacts: List[ArtifactSchema] = Field(default_factory=list)
    execution_summary: Dict[str, Any] = Field(default_factory=dict)
    insufficient_evidence: bool = Field(default=False)


# ==============================================================================
# Tasks API Schemas
# ==============================================================================

class TaskCreateRequest(BaseSchema):
    goal: str = Field(..., min_length=3, description="User task prompt or complex objective")
    preferred_tools: Optional[List[str]] = Field(default=None)
    require_approval: Optional[bool] = Field(default=False)
    context_document_ids: Optional[List[str]] = Field(default=None)


class TaskStepResponse(BaseSchema):
    id: str
    task_id: str
    step_order: int
    description: str
    tool_name: Optional[str] = None
    input_params: Optional[Dict[str, Any]] = None
    output_data: Optional[Dict[str, Any]] = None
    status: StepStatus
    retry_count: int = 0
    execution_time_seconds: float = 0.0
    created_at: datetime
    updated_at: datetime


class TaskEventResponse(BaseSchema):
    id: str
    task_id: str
    event_type: EventType
    summary: str
    payload: Optional[Dict[str, Any]] = None
    step_id: Optional[str] = None
    timestamp: datetime


class TaskResponse(BaseSchema):
    id: str
    goal: str
    status: TaskStatus
    current_step: int
    steps_total: int
    requires_approval: bool
    created_at: datetime
    updated_at: datetime


class TaskDetailResponse(TaskResponse):
    plan_data: Optional[Dict[str, Any]] = None
    final_response: Optional[Dict[str, Any]] = None
    verification_result: Optional[Dict[str, Any]] = None
    error_summary: Optional[str] = None
    steps: List[TaskStepResponse] = Field(default_factory=list)
    events: List[TaskEventResponse] = Field(default_factory=list)
    sources: List[SourceSchema] = Field(default_factory=list)
    artifacts: List[ArtifactSchema] = Field(default_factory=list)


# ==============================================================================
# Approvals API Schemas
# ==============================================================================

class ApprovalResponse(BaseSchema):
    id: str
    task_id: str
    action_type: str
    risk_level: ActionRiskLevel
    description: str
    tool_name: str
    payload: Optional[Dict[str, Any]] = None
    status: ApprovalStatus
    rejection_reason: Optional[str] = None
    created_at: datetime
    resolved_at: Optional[datetime] = None


class ApprovalDecisionRequest(BaseSchema):
    approved: bool
    rejection_reason: Optional[str] = None


# ==============================================================================
# Documents / RAG Schemas
# ==============================================================================

class DocumentChunkResponse(BaseSchema):
    id: str
    chunk_index: int
    content: str
    page_number: Optional[int] = None
    chunk_metadata: Optional[Dict[str, Any]] = None
    created_at: datetime


class DocumentResponse(BaseSchema):
    id: str
    filename: str
    original_filename: str
    mime_type: str
    file_size_bytes: int
    status: str
    chunk_count: int
    doc_metadata: Optional[Dict[str, Any]] = None
    created_at: datetime


# ==============================================================================
# Tool Schemas
# ==============================================================================

class ToolDefinitionResponse(BaseSchema):
    name: str
    description: str
    category: ToolCategory
    risk_level: ActionRiskLevel
    status: str = "Available"
    usage_count: int = 0
    last_used: Optional[str] = None
    input_schema: Dict[str, Any] = Field(default_factory=dict)
