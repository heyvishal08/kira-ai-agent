"""
Unit and integration tests for KIRA Tool Registry, PythonAnalysisTool, and FileAnalysisTool.
"""

import pytest
import os
from pathlib import Path
from backend.app.tools.registry import tool_registry
from backend.app.tools.file_tool import FileAnalysisTool
from backend.app.tools.python_tool import PythonAnalysisTool


@pytest.mark.asyncio
async def test_tool_registry_registration():
    tools = tool_registry.list_tools()
    tool_names = [t.name for t in tools]
    assert "file_analyzer" in tool_names
    assert "python_analysis" in tool_names

    tool = tool_registry.get("python_analysis")
    assert tool is not None
    assert tool.name == "python_analysis"


@pytest.mark.asyncio
async def test_python_tool_descriptive_analysis():
    tool = PythonAnalysisTool()
    res = await tool.execute("test_task_1", {})
    assert res.status == "success"
    assert "descriptive_stats" in res.output
    assert "revenue" in res.output["descriptive_stats"]
    assert res.output["descriptive_stats"]["revenue"]["sum"] > 0
    assert len(res.evidence_extracted) >= 1
    assert any("revenue drop in Region A" in e["snippet"] for e in res.evidence_extracted)


@pytest.mark.asyncio
async def test_python_tool_security_sandbox():
    tool = PythonAnalysisTool()

    # Attempt forbidden os execution
    malicious_code = "import os\nos.system('echo hacked')"
    res = await tool.execute("test_task_sec", {"code": malicious_code})
    assert res.status == "failed"
    assert "Security violation" in res.error

    # Attempt forbidden subprocess
    malicious_sub = "import subprocess\nsubprocess.run(['ls'])"
    res_sub = await tool.execute("test_task_sec2", {"code": malicious_sub})
    assert res_sub.status == "failed"
    assert "Security violation" in res_sub.error


@pytest.mark.asyncio
async def test_file_analysis_tool():
    tool = FileAnalysisTool()
    res = await tool.execute("test_task_file", {"file_path": "sales_q3.csv"})
    assert res.status == "success"
    assert "columns" in res.output
    assert len(res.evidence_extracted) >= 1
