"""
Deterministic Mock LLM Provider for offline testing, local demo execution, and CI benchmarks.
"""

from typing import Any, AsyncGenerator, Dict, List, Optional, Type, TypeVar
import json
from pydantic import BaseModel
from backend.app.llm.base import LLMProvider, LLMMessage, LLMResponse
from backend.app.models.schemas import PlanSchema, PlanStepSchema, VerificationResultSchema, FinalResponseSchema

T = TypeVar("T", bound=BaseModel)


class MockProvider(LLMProvider):
    """Provides structured, deterministic mock responses for test runs."""

    def __init__(self, model_name: str = "mock-llama-3.3-70b"):
        self.model_name = model_name

    async def generate(
        self,
        messages: List[LLMMessage],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> LLMResponse:
        user_prompt = messages[-1].content if messages else "No prompt"
        content = f"Mock synthesis response for: {user_prompt[:60]}... Evidence verified."
        return LLMResponse(
            content=content,
            model=model or self.model_name,
            finish_reason="stop",
            usage={"prompt_tokens": 50, "completion_tokens": 50, "total_tokens": 100},
        )

    async def structured_generate(
        self,
        messages: List[LLMMessage],
        response_model: Type[T],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
    ) -> T:
        user_prompt = ""
        for m in reversed(messages):
            if m.role == "user":
                user_prompt = m.content
                break

        clean_goal = user_prompt
        if "User Objective: " in user_prompt:
            clean_goal = user_prompt.split("User Objective: ")[1].split("\n")[0].strip()

        # Generate intelligent mock based on target Pydantic schema
        if response_model == PlanSchema:
            lower = user_prompt.lower()
            if "resume" in lower or "skill-gap" in lower or "multi_agent" in lower or ("compare" in lower and "market" in lower):
                plan = PlanSchema(
                    goal=clean_goal,
                    complexity="complex",
                    is_direct=False,
                    steps=[
                        PlanStepSchema(id=1, description="Research Indian AI job market skills & employer demand", tool="web_search"),
                        PlanStepSchema(id=2, description="Retrieve candidate resume technical competencies via RAGForge", tool="ragforge_retriever"),
                        PlanStepSchema(id=3, description="Compute skill coverage matrix & statistical gap via Python", tool="python_analysis"),
                        PlanStepSchema(id=4, description="Compile personalized career roadmap and skill-gap report", tool="report_generator"),
                    ],
                    rationale="Flagship multi-agent task orchestrating Research, RAG, Python compute, and Report generation.",
                )
            elif "csv" in lower or "sales" in lower or "revenue" in lower:
                plan = PlanSchema(
                    goal=clean_goal,
                    complexity="moderate",
                    is_direct=False,
                    steps=[
                        PlanStepSchema(id=1, description="Inspect uploaded dataset structure and columns", tool="file_analyzer"),
                        PlanStepSchema(id=2, description="Perform descriptive statistics and anomaly detection via Python", tool="python_analysis"),
                        PlanStepSchema(id=3, description="Compile revenue findings into structured executive report", tool="report_generator"),
                    ],
                    rationale="CSV analysis requires file inspection followed by Python compute and report compilation.",
                )
            elif "market" in lower or "skill" in lower or "research" in lower:
                plan = PlanSchema(
                    goal=clean_goal,
                    complexity="moderate",
                    is_direct=False,
                    steps=[
                        PlanStepSchema(id=1, description="Search web for job postings and industry hiring reports", tool="web_search"),
                        PlanStepSchema(id=2, description="Synthesize requested skills and analyze demand frequencies", tool="report_generator"),
                    ],
                    rationale="Market research decomposes into live search and structured report generation.",
                )
            elif "risk" in lower or "annual report" in lower or "document" in lower:
                plan = PlanSchema(
                    goal=clean_goal,
                    complexity="moderate",
                    is_direct=False,
                    steps=[
                        PlanStepSchema(id=1, description="Retrieve semantic evidence from indexed document chunks", tool="ragforge_retriever"),
                        PlanStepSchema(id=2, description="Compile cited risk findings into verifiable summary", tool="report_generator"),
                    ],
                    rationale="Document risk query maps to RAGForge semantic chunk search and report generation.",
                )
            elif "customer" in lower or "sql" in lower or "database" in lower:
                plan = PlanSchema(
                    goal=clean_goal,
                    complexity="direct",
                    is_direct=False,
                    steps=[
                        PlanStepSchema(id=1, description="Generate safe read-only SQL and execute against database", tool="sql_tool"),
                    ],
                    rationale="SQL queries execute directly via validated SQL tool.",
                )
            else:
                # Direct or generic 2-step plan
                plan = PlanSchema(
                    goal=clean_goal,
                    complexity="direct",
                    is_direct=False,
                    steps=[
                        PlanStepSchema(id=1, description="Process task query and synthesize findings", tool="report_generator"),
                    ],
                    rationale="General query handled directly with report generator.",
                )
            return plan  # type: ignore

        elif response_model == VerificationResultSchema:
            res = VerificationResultSchema(
                status="PASS",
                score=0.98,
                reasons=[
                    "Tool output execution succeeded with exit code 0.",
                    "Numerical calculations are consistent and cross-verified.",
                    "Source citations are preserved with explicit metadata.",
                ],
                missing_sources=[],
            )
            return res  # type: ignore

        elif response_model == FinalResponseSchema:
            res = FinalResponseSchema(
                answer=f"Execution completed successfully for objective: {user_prompt}",
                key_findings=[
                    "Primary data points were analyzed with 0 errors.",
                    "Evidence-backed observations confirm the primary hypothesis.",
                ],
                evidence=[],
                artifacts=[],
                execution_summary={"steps_completed": 3, "retries": 0, "verified": True},
            )
            return res  # type: ignore

        # Fallback to empty model instance
        return response_model.model_validate({})

    async def stream(
        self,
        messages: List[LLMMessage],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
    ) -> AsyncGenerator[str, None]:
        tokens = ["Plan.", " ", "Execute.", " ", "Verify.", " ", "Deliver."]
        for t in tokens:
            yield t
