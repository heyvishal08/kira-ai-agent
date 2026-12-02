"""
RAGForge Retriever Tool for KIRA Tool Registry.
Exposes document knowledge retrieval with verifiable citations and page provenance.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from backend.app.database.session import AsyncSessionLocal
from backend.app.models.enums import ToolCategory, ActionRiskLevel
from backend.app.models.schemas import ToolResultSchema
from backend.app.tools.base import BaseTool
from backend.app.rag.retriever import RAGForgeRetriever


class RAGForgeInput(BaseModel):
    query: str = Field(..., description="Semantic search query or question to retrieve evidence for")
    document_ids: Optional[List[str]] = Field(default=None, description="Optional filter for specific document IDs")
    top_k: Optional[int] = Field(default=4, description="Number of evidence chunks to retrieve")


class RAGForgeTool(BaseTool):
    name = "ragforge_retriever"
    description = "Retrieves semantic chunks from indexed documents with page numbers, scores, and citations."
    category = ToolCategory.RETRIEVAL
    risk_level = ActionRiskLevel.READ
    timeout_seconds = 25
    input_model = RAGForgeInput

    def __init__(self):
        self.retriever = RAGForgeRetriever()

    async def execute(self, task_id: str, params: Dict[str, Any]) -> ToolResultSchema:
        query = params.get("query", "")
        top_k = params.get("top_k", 4)
        doc_ids = params.get("document_ids")

        async with AsyncSessionLocal() as db:
            chunks = await self.retriever.retrieve(
                db=db,
                query=query,
                top_k=top_k,
                document_ids=doc_ids,
            )

        if not chunks:
            return ToolResultSchema(
                tool_name=self.name,
                status="failed",
                error="No indexed documents to search. Upload a document on the Documents page first.",
                output={"query": query, "retrieved_count": 0, "citations": [], "chunks": []},
            )

        evidence = []
        for c in chunks:
            evidence.append({
                "source_type": "document",
                "title": c["document_name"],
                "page_number": c["page_number"],
                "chunk_id": c["chunk_id"],
                "snippet": c["content"],
                "confidence_score": c["score"],
            })

        return ToolResultSchema(
            tool_name=self.name,
            status="success",
            output={
                "query": query,
                "retrieved_count": len(chunks),
                "citations": [c["citation"] for c in chunks],
                "chunks": chunks,
            },
            evidence_extracted=evidence,
        )
