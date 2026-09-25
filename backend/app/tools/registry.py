"""
Central Tool Registry for KIRA.
Manages tool discovery, validation, timeout bounds, and safe execution harness.
"""

import asyncio
import logging
import time
from typing import Dict, List, Optional, Any

from backend.app.tools.base import BaseTool
from backend.app.models.enums import ActionRiskLevel
from backend.app.models.schemas import ToolResultSchema

logger = logging.getLogger("kira.tools.registry")


class ToolRegistry:
    _instance: Optional["ToolRegistry"] = None

    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}

    @classmethod
    def get_instance(cls) -> "ToolRegistry":
        if cls._instance is None:
            cls._instance = ToolRegistry()
        return cls._instance

    def register(self, tool: BaseTool) -> None:
        self._tools[tool.name] = tool
        logger.info(f"Registered tool: {tool.name} [{tool.category.value}]")

    def get(self, tool_name: str) -> Optional[BaseTool]:
        return self._tools.get(tool_name)

    def list_tools(self) -> List[BaseTool]:
        return list(self._tools.values())

    async def execute_tool(
        self,
        tool_name: str,
        task_id: str,
        params: Dict[str, Any],
    ) -> ToolResultSchema:
        """
        Executes a registered tool within sandboxed timeout bounds.
        """
        tool = self.get(tool_name)
        if not tool:
            return ToolResultSchema(
                tool_name=tool_name,
                status="failed",
                error=f"Tool '{tool_name}' is not registered in the KIRA Tool Registry.",
                execution_time_seconds=0.0,
            )

        # Destructive safety check
        if tool.risk_level == ActionRiskLevel.DESTRUCTIVE:
            return ToolResultSchema(
                tool_name=tool_name,
                status="failed",
                error="Action blocked: DESTRUCTIVE operations are blocked by system policy.",
                execution_time_seconds=0.0,
            )

        start_time = time.time()
        try:
            # 1. Input schema validation
            validated_input = tool.validate_input(params)

            # 2. Bounded execution with timeout
            result = await asyncio.wait_for(
                tool.execute(task_id, validated_input.model_dump()),
                timeout=float(tool.timeout_seconds),
            )
            result.execution_time_seconds = time.time() - start_time
            return result

        except asyncio.TimeoutError:
            duration = time.time() - start_time
            logger.error(f"Tool {tool_name} timed out after {tool.timeout_seconds}s.")
            return ToolResultSchema(
                tool_name=tool_name,
                status="failed",
                error=f"Execution timed out after {tool.timeout_seconds} seconds.",
                execution_time_seconds=duration,
            )
        except Exception as exc:
            duration = time.time() - start_time
            logger.error(f"Tool {tool_name} execution error: {exc}", exc_info=True)
            return ToolResultSchema(
                tool_name=tool_name,
                status="failed",
                error=str(exc),
                execution_time_seconds=duration,
            )


tool_registry = ToolRegistry.get_instance()
