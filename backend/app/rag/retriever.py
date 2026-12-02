"""
Retriever and indexing engine for RAGForge.
Computes semantic similarity, ranks evidence chunks, and produces traceable citations.
"""

import math
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from backend.app.models.document import Document, DocumentChunk
from backend.app.rag.embeddings.factory import get_embedding_provider
from backend.app.rag.parser import DocumentParser
from backend.app.rag.chunker import DocumentChunker


def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    if not v1 or not v2 or len(v1) != len(v2):
        return 0.0
    dot = sum(a * b for a, b in zip(v1, v2))
    return max(0.0, min(1.0, dot))


class RAGForgeRetriever:
    def __init__(self):
        self.embedding_provider = get_embedding_provider()
        self.parser = DocumentParser()
        self.chunker = DocumentChunker()

    async def index_document(self, db: AsyncSession, document_id: str) -> int:
        """Parses, chunks, embeds, and indexes an uploaded document in the database."""
        stmt = select(Document).where(Document.id == document_id)
        result = await db.execute(stmt)
        doc = result.scalar_one_or_none()
        if not doc:
            raise ValueError(f"Document {document_id} not found")

        doc.status = "processing"
        await db.commit()

        # Parse & Chunk
        segments = self.parser.parse(doc.file_path)
        chunks_data = self.chunker.chunk_segments(segments)

        # Generate Embeddings
        texts = [c.content for c in chunks_data]
        embeddings = await self.embedding_provider.embed_batch(texts)

        # Persist chunks
        for c_data, emb in zip(chunks_data, embeddings):
            chunk = DocumentChunk(
                document_id=doc.id,
                chunk_index=c_data.chunk_index,
                content=c_data.content,
                page_number=c_data.page_number,
                embedding=emb,
                chunk_metadata={"section": c_data.section, "char_count": c_data.char_count},
            )
            db.add(chunk)

        doc.chunk_count = len(chunks_data)
        doc.status = "indexed"
        await db.commit()
        return len(chunks_data)

    async def retrieve(
        self,
        db: AsyncSession,
        query: str,
        top_k: int = 4,
        document_ids: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Retrieves top-k most relevant evidence chunks for a given query string.
        """
        query_vec = await self.embedding_provider.embed_text(query)

        # Query all chunks from DB
        stmt = select(DocumentChunk).join(Document).options(selectinload(DocumentChunk.document))
        if document_ids:
            stmt = stmt.where(DocumentChunk.document_id.in_(document_ids))

        result = await db.execute(stmt)
        all_chunks = result.scalars().all()

        if not all_chunks:
            return []

        # Compute similarity
        scored_chunks = []
        for chunk in all_chunks:
            if chunk.embedding:
                score = cosine_similarity(query_vec, chunk.embedding)
                doc_name = chunk.document.original_filename if chunk.document else "document"
                page = chunk.page_number or 1
                scored_chunks.append({
                    "document_name": doc_name,
                    "page_number": page,
                    "chunk_id": chunk.id,
                    "score": round(score, 4),
                    "citation": f"[{doc_name} — Page {page}]",
                    "content": chunk.content,
                })

        # Sort desc by score
        scored_chunks.sort(key=lambda x: x["score"], reverse=True)
        return scored_chunks[:top_k]
