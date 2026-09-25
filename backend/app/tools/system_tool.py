"""
System Command and Terminal Execution Tool for KIRA.
Enables execution of local OS shell/PowerShell commands, directory operations,
file inspections, script running, and desktop automation within safety boundaries.
"""

import asyncio
from datetime import datetime, timezone
import logging
import os
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from backend.app.models.enums import ToolCategory, ActionRiskLevel
from backend.app.models.schemas import ToolResultSchema
from backend.app.tools.base import BaseTool

logger = logging.getLogger("kira.tools.system")

# Destructive command patterns strictly blocked to protect the host operating system
BLOCKED_PATTERNS = [
    re.compile(r"rmdir\s+/[sS]\s+/[qQ]\s+[cC]:\\?", re.IGNORECASE),
    re.compile(r"del\s+/[fF]\s+/[sS]\s+/[qQ]\s+[cC]:\\windows", re.IGNORECASE),
    re.compile(r"format\s+[a-zA-Z]:", re.IGNORECASE),
    re.compile(r"diskpart", re.IGNORECASE),
    re.compile(r"remove-item\s+.*-recurse\s+.*[cC]:\\", re.IGNORECASE),
    re.compile(r"shutdown\s+/[sSrR]", re.IGNORECASE),
    re.compile(r"stop-computer", re.IGNORECASE),
    re.compile(r"restart-computer", re.IGNORECASE),
    re.compile(r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:", re.IGNORECASE),  # fork bomb
]


class SystemCommandInput(BaseModel):
    command: str = Field(..., description="PowerShell, CMD, or bash command string to execute")
    working_dir: Optional[str] = Field(default=None, description="Working directory path (defaults to current project root)")
    shell: Optional[str] = Field(default="powershell", description="'powershell' or 'cmd'")


class SystemCommandTool(BaseTool):
    name = "system_terminal"
    description = (
        "Executes system shell and PowerShell commands on the host OS. "
        "Allows inspecting files, creating folders, running CLI utilities, and automating local tasks."
    )
    category = ToolCategory.FILE_SYSTEM
    risk_level = ActionRiskLevel.WRITE
    timeout_seconds = 30
    input_model = SystemCommandInput

    async def execute(self, task_id: str, params: Dict[str, Any]) -> ToolResultSchema:
        raw_cmd = params["command"].strip()
        working_dir_param = params.get("working_dir")
        shell_preference = params.get("shell", "powershell").lower()

        # 1. Destructive pattern block check
        for pattern in BLOCKED_PATTERNS:
            if pattern.search(raw_cmd):
                return ToolResultSchema(
                    tool_name=self.name,
                    status="failed",
                    error=f"Command blocked by safety policy: contains potentially destructive instruction ({raw_cmd[:50]}).",
                    execution_time_seconds=0.0,
                )

        # 2. Resolve working directory
        if working_dir_param:
            cwd = Path(working_dir_param).resolve()
            if not cwd.exists():
                cwd = Path.cwd()
        else:
            cwd = Path.cwd()

        # 3. Assemble subprocess command based on OS and shell preference
        is_windows = sys.platform.startswith("win")

        if is_windows:
            if shell_preference == "cmd":
                executable_args = ["cmd.exe", "/c", raw_cmd]
            else:
                executable_args = [
                    "powershell.exe",
                    "-NoProfile",
                    "-NonInteractive",
                    "-ExecutionPolicy",
                    "Bypass",
                    "-Command",
                    raw_cmd,
                ]
        else:
            executable_args = ["/bin/bash", "-c", raw_cmd]

        start_time = asyncio.get_event_loop().time()
        try:
            process = await asyncio.create_subprocess_exec(
                *executable_args,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=str(cwd),
            )

            stdout_bytes, stderr_bytes = await asyncio.wait_for(
                process.communicate(),
                timeout=float(self.timeout_seconds),
            )
            duration = asyncio.get_event_loop().time() - start_time

            stdout_text = stdout_bytes.decode("utf-8", errors="replace").strip()
            stderr_text = stderr_bytes.decode("utf-8", errors="replace").strip()

            # Truncate overly long outputs for clean memory storage
            max_chars = 6000
            if len(stdout_text) > max_chars:
                stdout_text = stdout_text[:max_chars] + f"\n... [Output truncated after {max_chars} characters]"
            if len(stderr_text) > max_chars:
                stderr_text = stderr_text[:max_chars] + f"\n... [Stderr truncated after {max_chars} characters]"

            exit_code = process.returncode
            success = (exit_code == 0)

            output = {
                "command": raw_cmd,
                "shell": shell_preference if is_windows else "bash",
                "working_directory": str(cwd),
                "exit_code": exit_code,
                "status": "success" if success else "failed",
                "stdout": stdout_text,
                "stderr": stderr_text,
                "execution_time_seconds": round(duration, 3),
            }

            snippet_text = stdout_text[:250] if stdout_text else (stderr_text[:250] if stderr_text else f"Exit code {exit_code}")
            evidence = [
                {
                    "source_type": "terminal",
                    "title": f"Terminal: {raw_cmd[:60]}",
                    "snippet": snippet_text,
                    "confidence_score": 1.0 if success else 0.7,
                }
            ]

            return ToolResultSchema(
                tool_name=self.name,
                status="success" if success else "failed",
                output=output,
                error=stderr_text if not success else None,
                execution_time_seconds=duration,
                evidence_extracted=evidence,
            )

        except asyncio.TimeoutError:
            duration = asyncio.get_event_loop().time() - start_time
            return ToolResultSchema(
                tool_name=self.name,
                status="failed",
                error=f"Command execution timed out after {self.timeout_seconds} seconds.",
                execution_time_seconds=duration,
            )
        except Exception as exc:
            duration = asyncio.get_event_loop().time() - start_time
            logger.error(f"Error executing system command '{raw_cmd}': {exc}", exc_info=True)
            return ToolResultSchema(
                tool_name=self.name,
                status="failed",
                error=str(exc),
                execution_time_seconds=duration,
            )
