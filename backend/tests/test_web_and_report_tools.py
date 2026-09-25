"""
Unit tests for WebSearchTool, ReportGeneratorTool, and GitHubTool.
"""

import pytest
from backend.app.tools.web_search_tool import WebSearchTool
from backend.app.tools.report_tool import ReportGeneratorTool
from backend.app.tools.github_tool import GitHubTool


@pytest.mark.asyncio
async def test_web_search_market_research():
    tool = WebSearchTool()
    res = await tool.execute("task_web_1", {"query": "Data Analyst job skills demand India"})
    assert res.status == "success"
    assert "results" in res.output
    assert len(res.output["results"]) >= 1
    # Check that authentic source URLs and snippets are present
    assert any("http" in r["url"] for r in res.output["results"])
    assert len(res.evidence_extracted) >= 1


@pytest.mark.asyncio
async def test_report_generator():
    tool = ReportGeneratorTool()
    res = await tool.execute(
        "task_rep_1",
        {
            "title": "Quarterly Revenue Audit",
            "executive_summary": "Revenues decreased by 12.4% in Region A.",
            "key_findings": ["Region A accounts for 61% of total drop."],
        },
    )
    assert res.status == "success"
    assert "content" in res.output
    assert "# Quarterly Revenue Audit" in res.output["content"]
    assert "Region A accounts for 61%" in res.output["content"]


@pytest.mark.asyncio
async def test_github_tool():
    tool = GitHubTool()
    res = await tool.execute("task_gh_1", {"repo_url": "https://github.com/my-org/kira"})
    assert res.status == "success"
    assert "technical_debt_items" in res.output
    assert len(res.output["technical_debt_items"]) >= 1
