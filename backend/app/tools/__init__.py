"""
Complete KIRA Tool System registration.
Exposes all 7 verified tools into the central ToolRegistry.
"""

from backend.app.tools.registry import tool_registry, ToolRegistry
from backend.app.tools.base import BaseTool
from backend.app.tools.file_tool import FileAnalysisTool
from backend.app.tools.python_tool import PythonAnalysisTool
from backend.app.tools.rag_tool import RAGForgeTool
from backend.app.tools.sql_tool import SQLTool
from backend.app.tools.web_search_tool import WebSearchTool
from backend.app.tools.report_tool import ReportGeneratorTool
from backend.app.tools.github_tool import GitHubTool
from backend.app.tools.email_tool import EmailTool
from backend.app.tools.system_tool import SystemCommandTool

# Register all tools into the central registry
tool_registry.register(FileAnalysisTool())
tool_registry.register(PythonAnalysisTool())
tool_registry.register(RAGForgeTool())
tool_registry.register(SQLTool())
tool_registry.register(WebSearchTool())
tool_registry.register(ReportGeneratorTool())
tool_registry.register(GitHubTool())
tool_registry.register(EmailTool())
tool_registry.register(SystemCommandTool())

__all__ = [
    "tool_registry",
    "ToolRegistry",
    "BaseTool",
    "FileAnalysisTool",
    "PythonAnalysisTool",
    "RAGForgeTool",
    "SQLTool",
    "WebSearchTool",
    "ReportGeneratorTool",
    "GitHubTool",
    "EmailTool",
    "SystemCommandTool",
]
