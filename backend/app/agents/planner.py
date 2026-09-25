"""
Planner Engine for KIRA.
Generates structured execution plans, balancing direct responses with multi-step decomposition.
"""

import logging
from typing import List, Optional
from backend.app.core.config import settings
from backend.app.llm.base import LLMProvider, LLMMessage
from backend.app.agents.prompts.planner.prompts import PLANNER_SYSTEM_PROMPT
from backend.app.agents.intent_analyzer import IntentAnalysisResult
from backend.app.models.schemas import PlanSchema, PlanStepSchema

logger = logging.getLogger("kira.agents.planner")


class PlannerEngine:
    def __init__(self, llm_provider: LLMProvider):
        self.llm = llm_provider

    async def create_plan(
        self,
        goal: str,
        intent: IntentAnalysisResult,
        preferred_tools: Optional[List[str]] = None,
    ) -> PlanSchema:
        """
        Synthesizes a structured PlanSchema using LLM structured output.
        """
        # If simple direct question, return direct 1-step plan immediately
        if not intent.requires_multi_step and intent.category == "simple":
            return PlanSchema(
                goal=goal,
                complexity="direct",
                is_direct=True,
                steps=[
                    PlanStepSchema(
                        id=1,
                        description="Directly synthesize answer to objective",
                        tool="report_generator",
                    )
                ],
                rationale="Direct query requires no external tool execution overhead.",
            )

        messages = [
            LLMMessage(role="system", content=PLANNER_SYSTEM_PROMPT),
            LLMMessage(
                role="user",
                content=(
                    f"User Objective: {goal}\n"
                    f"Detected Category: {intent.category}\n"
                    f"Recommended Initial Tools: {', '.join(preferred_tools or intent.suggested_tools)}\n\n"
                    f"Decompose this into a minimal, sufficient, ordered execution plan."
                ),
            ),
        ]

        try:
            plan = await self.llm.structured_generate(messages, PlanSchema)
        except Exception as exc:
            logger.warning(f"LLM plan generation failed: {exc}. Using deterministic fallback plan.")
            # Deterministic fallback based on intent
            steps = []
            for idx, tool in enumerate(preferred_tools or intent.suggested_tools, start=1):
                steps.append(
                    PlanStepSchema(
                        id=idx,
                        description=f"Execute {tool} step for {intent.category}",
                        tool=tool,
                    )
                )
            plan = PlanSchema(
                goal=goal,
                complexity=intent.category,
                is_direct=False,
                steps=steps,
                rationale="Fallback deterministic plan generated due to LLM structured output error.",
            )

        # Enforce safety limits
        if len(plan.steps) > settings.MAX_AGENT_STEPS:
            plan.steps = plan.steps[: settings.MAX_AGENT_STEPS]

        # Ensure 1-indexed sequential step IDs
        for i, step in enumerate(plan.steps, start=1):
            step.id = i

        return plan
