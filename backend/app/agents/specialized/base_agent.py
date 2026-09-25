"""
Base Specialized Agent abstraction for KIRA multi-agent delegation.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List
from backend.app.llm.base import LLMProvider
from backend.app.models.schemas import ToolResultSchema


class BaseSpecializedAgent(ABC):
    role_name: str

    def __init__(self, llm_provider: LLMProvider):
        self.llm = llm_provider

    @abstractmethod
    async def run(
        self,
        task_id: str,
        goal: str,
        context: Dict[str, Any],
    ) -> ToolResultSchema:
        pass
