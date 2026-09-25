"""
Data Analyst Agent: Specialized for numerical compute, pandas aggregations, and charts.
"""

from typing import Any, Dict
from backend.app.agents.specialized.base_agent import BaseSpecializedAgent
from backend.app.tools.registry import tool_registry
from backend.app.models.schemas import ToolResultSchema


class DataAnalystAgent(BaseSpecializedAgent):
    role_name = "DataAnalystAgent"

    async def run(
        self,
        task_id: str,
        goal: str,
        context: Dict[str, Any],
    ) -> ToolResultSchema:
        tool = tool_registry.get("python_analysis")
        if not tool:
            raise RuntimeError("python_analysis tool unavailable")
        return await tool.execute(task_id, {"file_path": context.get("file_path", ""), "analysis_type": "comprehensive"})
