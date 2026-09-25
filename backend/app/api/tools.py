"""
Tools REST API router returning tool registry definitions, permissions, and availability.
"""

from typing import List
from fastapi import APIRouter
from backend.app.models.enums import ToolCategory, ActionRiskLevel
from backend.app.models.schemas import ToolDefinitionResponse

router = APIRouter(prefix="/tools", tags=["Tools"])

INITIAL_TOOLS = [
    ToolDefinitionResponse(
        name="web_search",
        description="Search the web for up-to-date information, scrape relevant pages, and return cited snippets.",
        category=ToolCategory.RESEARCH,
        risk_level=ActionRiskLevel.READ,
        status="Available",
        usage_count=0,
        input_schema={"query": "string", "max_results": "integer"},
    ),
    ToolDefinitionResponse(
        name="python_analysis",
        description="Run isolated Python code for descriptive statistics, data aggregations, anomaly detection, and charts.",
        category=ToolCategory.DATA_ANALYSIS,
        risk_level=ActionRiskLevel.ANALYZE,
        status="Available",
        usage_count=0,
        input_schema={"code": "string", "file_path": "optional string"},
    ),
    ToolDefinitionResponse(
        name="sql_tool",
        description="Translate natural language to safe read-only SQL, validate schema bounds, and execute against databases.",
        category=ToolCategory.DATABASE,
        risk_level=ActionRiskLevel.READ,
        status="Available",
        usage_count=0,
        input_schema={"query": "string", "database_uri": "optional string"},
    ),
    ToolDefinitionResponse(
        name="ragforge_retriever",
        description="Retrieve semantic chunks from uploaded knowledge documents with page numbers and relevance scores.",
        category=ToolCategory.RETRIEVAL,
        risk_level=ActionRiskLevel.READ,
        status="Available",
        usage_count=0,
        input_schema={"query": "string", "document_ids": "optional array"},
    ),
    ToolDefinitionResponse(
        name="file_analyzer",
        description="Inspect uploaded files, determine structure, validate formats, and dispatch to specialized analysis pipelines.",
        category=ToolCategory.FILE_SYSTEM,
        risk_level=ActionRiskLevel.READ,
        status="Available",
        usage_count=0,
        input_schema={"file_id": "string"},
    ),
    ToolDefinitionResponse(
        name="github_analyzer",
        description="Inspect public repositories, list file structures, detect dependencies, and analyze technical debt.",
        category=ToolCategory.CODE,
        risk_level=ActionRiskLevel.READ,
        status="Available",
        usage_count=0,
        input_schema={"repo_url": "string"},
    ),
    ToolDefinitionResponse(
        name="report_generator",
        description="Compile structured findings, charts, sources, and executive summaries into Markdown, HTML, or PDF formats.",
        category=ToolCategory.REPORT,
        risk_level=ActionRiskLevel.GENERATE,
        status="Available",
        usage_count=0,
        input_schema={"format": "string", "sections": "array"},
    ),
    ToolDefinitionResponse(
        name="email_tool",
        description="Draft, format, and dispatch emails to recipients via SMTP or safe sandbox staging with preview artifacts.",
        category=ToolCategory.EXTERNAL,
        risk_level=ActionRiskLevel.EXTERNAL_ACTION,
        status="Available",
        usage_count=0,
        input_schema={"to_email": "string", "subject": "string", "body": "string", "cc": "optional array"},
    ),
    ToolDefinitionResponse(
        name="system_terminal",
        description="Execute local OS PowerShell / shell commands, create folders, inspect file systems, and automate system tasks.",
        category=ToolCategory.FILE_SYSTEM,
        risk_level=ActionRiskLevel.WRITE,
        status="Available",
        usage_count=0,
        input_schema={"command": "string", "working_dir": "optional string", "shell": "optional string"},
    ),
]


@router.get("", response_model=List[ToolDefinitionResponse])
async def list_tools():
    """Returns all registered tools in KIRA, including permission requirements and categories."""
    return INITIAL_TOOLS
