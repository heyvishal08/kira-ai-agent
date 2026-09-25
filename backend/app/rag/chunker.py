"""
Recursive Chunker for RAGForge.
Divides document text into overlapping segments while preserving page and section provenance.
"""

from typing import List, Optional
from pydantic import BaseModel
from backend.app.rag.parser import ParsedSegment


class DocumentChunkData(BaseModel):
    chunk_index: int
    content: str
    page_number: Optional[int] = None
    section: Optional[str] = None
    char_count: int


class DocumentChunker:
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 80):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_segments(self, segments: List[ParsedSegment]) -> List[DocumentChunkData]:
        chunks: List[DocumentChunkData] = []
        chunk_idx = 0

        for seg in segments:
            text = seg.content.strip()
            if not text:
                continue

            if len(text) <= self.chunk_size:
                chunks.append(
                    DocumentChunkData(
                        chunk_index=chunk_idx,
                        content=text,
                        page_number=seg.page_number,
                        section=seg.section,
                        char_count=len(text),
                    )
                )
                chunk_idx += 1
            else:
                # Sliding window
                start = 0
                while start < len(text):
                    end = start + self.chunk_size
                    chunk_text = text[start:end].strip()
                    if chunk_text:
                        chunks.append(
                            DocumentChunkData(
                                chunk_index=chunk_idx,
                                content=chunk_text,
                                page_number=seg.page_number,
                                section=seg.section,
                                char_count=len(chunk_text),
                            )
                        )
                        chunk_idx += 1
                    start += self.chunk_size - self.chunk_overlap

        return chunks
