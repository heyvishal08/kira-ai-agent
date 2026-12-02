"""
Intent Analyzer for KIRA.
Categorizes user goals into actionable intent classes and extracts domain targets.
"""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from backend.app.llm.base import LLMProvider, LLMMessage
from backend.app.models.enums import ToolCategory


class IntentAnalysisResult(BaseModel):
    category: str = Field(..., description="simple, data_analysis, research, rag, sql, github, or multi_agent")
    primary_tool_category: ToolCategory
    requires_multi_step: bool
    requires_approval: bool = False
    detected_entities: List[str] = Field(default_factory=list)
    suggested_tools: List[str] = Field(default_factory=list)
    confidence: float = 1.0


class IntentAnalyzer:
    def __init__(self, llm_provider: LLMProvider):
        self.llm = llm_provider

    async def analyze(
        self,
        goal: str,
        context_docs: Optional[List[str]] = None,
    ) -> IntentAnalysisResult:
        goal_lower = goal.lower()

        # 0. Flagship Multi-Agent intent: cross-domain research + RAG resume/doc + skills analysis
        if ("resume" in goal_lower and "skill" in goal_lower) or ("skill-gap" in goal_lower) or ("compare" in goal_lower and "market" in goal_lower):
            return IntentAnalysisResult(
                category="multi_agent",
                primary_tool_category=ToolCategory.RESEARCH,
                requires_multi_step=True,
                suggested_tools=["web_search", "ragforge_retriever", "python_analysis", "report_generator"],
            )

        # 1. SQL / Database intent has high specificity
        if any(term in goal_lower for term in ["sql", "database", "query db", "select ", "from orders", "from customers"]):
            return IntentAnalysisResult(
                category="sql",
                primary_tool_category=ToolCategory.DATABASE,
                requires_multi_step=False,
                suggested_tools=["sql_tool"],
            )

        # 2. Document / RAG intent
        if any(term in goal_lower for term in [".pdf", ".docx", "annual report", "policy document", "ragforge", "uploaded document", "my documents", "knowledge base"]):
            return IntentAnalysisResult(
                category="rag",
                primary_tool_category=ToolCategory.RETRIEVAL,
                requires_multi_step=True,
                suggested_tools=["ragforge_retriever", "report_generator"],
            )

        # 3. Web research intent
        if any(term in goal_lower for term in ["search the web", "market research", "research", "jobs", "salary", "job market", "job trends", "web search", "trends"]):
            return IntentAnalysisResult(
                category="research",
                primary_tool_category=ToolCategory.RESEARCH,
                requires_multi_step=True,
                suggested_tools=["web_search", "report_generator"],
            )

        # 4. GitHub repository analysis
        if any(term in goal_lower for term in ["github", "repo", "repository", "technical debt", "codebase"]):
            return IntentAnalysisResult(
                category="github",
                primary_tool_category=ToolCategory.CODE,
                requires_multi_step=True,
                suggested_tools=["github_analyzer", "report_generator"],
            )

        # 5. Data / CSV / Numerical analysis
        if any(term in goal_lower for term in [".csv", "sales", "revenue", "dataset", "dataframe", "excel", "pandas"]):
            return IntentAnalysisResult(
                category="data_analysis",
                primary_tool_category=ToolCategory.DATA_ANALYSIS,
                requires_multi_step=True,
                suggested_tools=["file_analyzer", "python_analysis", "report_generator"],
            )

        # 6. Email drafting and dispatch
        if any(term in goal_lower for term in ["email", "mail", "send email", "send an email", "smtp", "send a message to"]):
            return IntentAnalysisResult(
                category="email",
                primary_tool_category=ToolCategory.EXTERNAL,
                requires_multi_step=True,
                suggested_tools=["email_tool", "report_generator"],
            )

        # 7. System / Terminal / OS command execution
        if any(term in goal_lower for term in ["system", "terminal", "powershell", "command", "run command", "shell", "create folder", "mkdir", "desktop"]):
            return IntentAnalysisResult(
                category="system",
                primary_tool_category=ToolCategory.FILE_SYSTEM,
                requires_multi_step=True,
                suggested_tools=["system_terminal", "report_generator"],
            )

        # Direct / simple general query fallback
        return IntentAnalysisResult(
            category="simple",
            primary_tool_category=ToolCategory.REPORT,
            requires_multi_step=False,
            suggested_tools=["report_generator"],
        )
