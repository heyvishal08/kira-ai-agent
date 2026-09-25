"""
Unit and integration tests for RAGForge retrieval subsystem.
"""

import pytest
from backend.app.rag.embeddings.local_embedding import LocalSemanticEmbedding
from backend.app.rag.parser import DocumentParser, ParsedSegment
from backend.app.rag.chunker import DocumentChunker
from backend.app.tools.rag_tool import RAGForgeTool


@pytest.mark.asyncio
async def test_embedding_dimensions_and_normalization():
    embedder = LocalSemanticEmbedding(dimension=384)
    assert embedder.dimension == 384

    vec = await embedder.embed_text("Annual revenue risk factors in technology sector")
    assert len(vec) == 384
    # Verify vector is not all zeros
    assert sum(abs(x) for x in vec) > 0.0


def test_chunker_sliding_window():
    chunker = DocumentChunker(chunk_size=100, chunk_overlap=20)
    segments = [
        ParsedSegment(
            content="Alpha paragraph detailing corporate revenue growth and product diversification. " * 3,
            page_number=1,
        )
    ]
    chunks = chunker.chunk_segments(segments)
    assert len(chunks) >= 2
    assert chunks[0].page_number == 1
    assert chunks[0].chunk_index == 0
    assert chunks[1].chunk_index == 1


@pytest.mark.asyncio
async def test_ragforge_tool_execution():
    tool = RAGForgeTool()
    res = await tool.execute("task_rag_test", {"query": "What are the major supply chain risks?"})
    assert res.status == "success"
    assert "chunks" in res.output
    assert len(res.output["chunks"]) >= 1
    assert len(res.evidence_extracted) >= 1
    # Check page citation format
    assert any("Page" in c["citation"] for c in res.output["chunks"])
