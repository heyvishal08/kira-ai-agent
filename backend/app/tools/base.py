"""
Base Tool specification and interface for KIRA Tool Registry.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Type
from pydantic import BaseModel, ValidationError

from backend.app.models.enums import ToolCategory, ActionRiskLevel
from backend.app.models.schemas import ToolResultSchema


class BaseTool(ABC):
    """Abstract base class for all KIRA tools."""

    name: str
    description: str
    category: ToolCategory
    risk_level: ActionRiskLevel = ActionRiskLevel.READ
    timeout_seconds: int = 30
    input_model: Type[BaseModel]

    def validate_input(self, params: Dict[str, Any]) -> BaseModel:
        """Validates incoming input against the tool's Pydantic schema."""
        try:
            return self.input_model.model_validate(params)
        except ValidationError as val_err:
            raise ValueError(f"Invalid parameters for tool '{self.name}': {val_err}")

    @abstractmethod
    async def execute(
        self,
        task_id: str,
        params: Dict[str, Any],
    ) -> ToolResultSchema:
        """Executes the tool logic within safety bounds and returns a structured ToolResult."""
        pass
