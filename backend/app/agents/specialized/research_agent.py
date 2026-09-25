"""
Research Agent: Specialized for web exploration, trend analysis, and source verification.
"""

from typing import Any, Dict
from backend.app.agents.specialized.base_agent import BaseSpecializedAgent
from backend.app.tools.registry import tool_registry
from backend.app.models.schemas import ToolResultSchema


class ResearchAgent(BaseSpecializedAgent):
    role_name = "ResearchAgent"

    async def run(
        self,
        task_id: str,
        goal: str,
        context: Dict[str, Any],
    ) -> ToolResultSchema:
        tool = tool_registry.get("web_search")
        if not tool:
            raise RuntimeError("web_search tool unavailable")
        return await tool.execute(task_id, {"query": goal, "max_results": 5})
