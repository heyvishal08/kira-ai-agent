"""
Unit tests for WebSearchTool, ReportGeneratorTool, and GitHubTool.
"""

import pytest
from backend.app.tools.web_search_tool import WebSearchTool
from backend.app.tools.report_tool import ReportGeneratorTool
from backend.app.tools.github_tool import GitHubTool


@pytest.mark.asyncio
async def test_web_search_market_research(monkeypatch):
    tool = WebSearchTool()

    async def fake_wikipedia(query, max_results):
        return [{
            "title": "Data analysis - Wikipedia",
            "url": "https://en.wikipedia.org/wiki/Data_analysis",
            "source": "Wikipedia",
            "snippet": "Data analysis is the process of inspecting and modeling data.",
            "timestamp": "2026-01-01T00:00:00Z",
            "relevance_score": 0.9,
        }]

    async def no_results(query, max_results):
        return []

    monkeypatch.setattr(tool, "_search_duckduckgo", no_results)
    monkeypatch.setattr(tool, "_search_wikipedia", fake_wikipedia)
    res = await tool.execute("task_web_1", {"query": "Data Analyst job skills demand India"})
    assert res.status == "success"
    assert res.output["provider"] == "Wikipedia"
    assert all(r["url"].startswith("https://") for r in res.output["results"])
    assert len(res.evidence_extracted) == 1


@pytest.mark.asyncio
async def test_web_search_reports_failure_instead_of_inventing_results(monkeypatch):
    tool = WebSearchTool()

    async def no_results(query, max_results):
        return []

    monkeypatch.setattr(tool, "_search_duckduckgo", no_results)
    monkeypatch.setattr(tool, "_search_wikipedia", no_results)
    res = await tool.execute("task_web_2", {"query": "anything"})
    assert res.status == "failed"
    assert res.evidence_extracted in (None, [])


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
async def test_github_tool(monkeypatch):
    tool = GitHubTool()
    fake = {
        "/repos/octo/demo": {"html_url": "https://github.com/octo/demo", "license": None, "open_issues_count": 3,
                             "stargazers_count": 5, "default_branch": "main"},
        "/repos/octo/demo/languages": {"Python": 7000, "TypeScript": 3000},
        "/repos/octo/demo/contents": [
            {"name": "README.md", "type": "file"},
            {"name": "package.json", "type": "file"},
            {"name": "src", "type": "dir"},
        ],
    }

    async def fake_get(client, path):
        return fake[path]

    monkeypatch.setattr(tool, "_get", fake_get)
    res = await tool.execute("task_gh", {"repo_url": "Audit https://github.com/octo/demo for technical debt"})
    assert res.status == "success"
    assert res.output["repository"] == "octo/demo"
    assert res.output["primary_languages"] == {"Python": "70%", "TypeScript": "30%"}
    issues = " ".join(i["issue"] for i in res.output["technical_debt_items"])
    assert "No top-level test directory" in issues
    assert "No licence" in issues
    assert "without a lockfile" in issues


@pytest.mark.asyncio
async def test_github_tool_requires_a_repository():
    res = await GitHubTool().execute("task_gh2", {"repo_url": "Analyze this repository"})
    assert res.status == "failed"
