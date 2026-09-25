"""
RAG Agent: Specialized for institutional knowledge and document chunk retrieval.
"""

from typing import Any, Dict
from backend.app.agents.specialized.base_agent import BaseSpecializedAgent
from backend.app.tools.registry import tool_registry
from backend.app.models.schemas import ToolResultSchema


class RAGAgent(BaseSpecializedAgent):
    role_name = "RAGAgent"

    async def run(
        self,
        task_id: str,
        goal: str,
        context: Dict[str, Any],
    ) -> ToolResultSchema:
        tool = tool_registry.get("ragforge_retriever")
        if not tool:
            raise RuntimeError("ragforge_retriever tool unavailable")
        return await tool.execute(task_id, {"query": goal, "top_k": 4})
