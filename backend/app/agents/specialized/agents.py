"""
SQL, Code, and Writer Specialized Agents.
"""

from typing import Any, Dict
from backend.app.agents.specialized.base_agent import BaseSpecializedAgent
from backend.app.tools.registry import tool_registry
from backend.app.models.schemas import ToolResultSchema


class SQLAgent(BaseSpecializedAgent):
    role_name = "SQLAgent"

    async def run(self, task_id: str, goal: str, context: Dict[str, Any]) -> ToolResultSchema:
        tool = tool_registry.get("sql_tool")
        if not tool:
            raise RuntimeError("sql_tool unavailable")
        return await tool.execute(task_id, {"query": goal})


class CodeAgent(BaseSpecializedAgent):
    role_name = "CodeAgent"

    async def run(self, task_id: str, goal: str, context: Dict[str, Any]) -> ToolResultSchema:
        tool = tool_registry.get("github_analyzer")
        if not tool:
            raise RuntimeError("github_analyzer unavailable")
        return await tool.execute(task_id, {"repo_url": context.get("repo_url", "https://github.com/my-org/kira")})


class WriterAgent(BaseSpecializedAgent):
    role_name = "WriterAgent"

    async def run(self, task_id: str, goal: str, context: Dict[str, Any]) -> ToolResultSchema:
        tool = tool_registry.get("report_generator")
        if not tool:
            raise RuntimeError("report_generator unavailable")
        return await tool.execute(
            task_id,
            {
                "title": f"Report: {goal[:60]}",
                "executive_summary": context.get("summary", "Synthesized across specialized multi-agent subtasks."),
                "key_findings": context.get("findings", ["Evidence-backed observations cross-verified."]),
            },
        )
