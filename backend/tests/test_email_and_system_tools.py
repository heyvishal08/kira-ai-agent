"""
Unit tests for EmailTool and SystemCommandTool.
Verifies input schema validation, sandbox execution, safety guards, and registry integration.
"""

import pytest
from backend.app.tools.registry import tool_registry
from backend.app.tools.email_tool import EmailTool
from backend.app.tools.system_tool import SystemCommandTool


@pytest.mark.asyncio
async def test_email_tool_registered():
    """Verify email_tool is registered in the central registry."""
    tool = tool_registry.get("email_tool")
    assert tool is not None
    assert isinstance(tool, EmailTool)
    assert tool.category.value == "EXTERNAL"


@pytest.mark.asyncio
async def test_email_tool_sandbox_execution():
    """Verify email tool stages an email and creates an artifact in sandbox mode."""
    tool = EmailTool()
    params = {
        "to_email": "ceo@acme-corp.com",
        "subject": "Q3 Automated Revenue Intelligence",
        "body": "Here is the verified executive briefing regarding Q3 revenue drops in Region A.",
        "send_mode": "sandbox_preview",
    }
    result = await tool.execute("test-task-101", params)

    assert result.status == "success"
    assert result.output["recipient"] == "ceo@acme-corp.com"
    assert result.output["subject"] == "Q3 Automated Revenue Intelligence"
    assert "preview_artifact" in result.output
    assert result.output["status"] == "staged_sandbox"
    assert len(result.evidence_extracted) >= 1
    assert result.evidence_extracted[0]["source_type"] == "email"


@pytest.mark.asyncio
async def test_email_tool_invalid_email_validation():
    """Verify invalid email address triggers validation error."""
    tool = EmailTool()
    with pytest.raises(ValueError, match="Invalid email address format"):
        tool.validate_input({
            "to_email": "not-an-email",
            "subject": "Test",
            "body": "Test body",
        })


@pytest.mark.asyncio
async def test_system_tool_registered():
    """Verify system_terminal is registered in the central registry."""
    tool = tool_registry.get("system_terminal")
    assert tool is not None
    assert isinstance(tool, SystemCommandTool)
    assert tool.category.value == "FILE_SYSTEM"


@pytest.mark.asyncio
async def test_system_tool_safe_execution():
    """Verify safe PowerShell/shell command executes and returns stdout."""
    tool = SystemCommandTool()
    params = {
        "command": "Write-Output 'KIRA System Operator Active'",
        "shell": "powershell",
    }
    result = await tool.execute("test-task-102", params)

    assert result.status == "success"
    assert "KIRA System Operator Active" in result.output["stdout"]
    assert result.output["exit_code"] == 0
    assert len(result.evidence_extracted) >= 1


@pytest.mark.asyncio
async def test_system_tool_destructive_command_blocked():
    """Verify destructive system commands are strictly blocked by safety policy."""
    tool = SystemCommandTool()
    blocked_commands = [
        "rmdir /s /q C:\\",
        "del /f /s /q C:\\windows\\system32",
        "format d:",
        "diskpart",
    ]

    for cmd in blocked_commands:
        result = await tool.execute("test-task-103", {"command": cmd})
        assert result.status == "failed"
        assert "blocked by safety policy" in result.error.lower()
