"""
SQLAlchemy models for Document, DocumentChunk, Artifact, and Source.
"""

from sqlalchemy import (
    Column,
    String,
    Text,
    Integer,
    Float,
    DateTime,
    ForeignKey,
    JSON,
    Index,
)
from sqlalchemy.orm import relationship
from backend.app.database.session import Base
from backend.app.models.task import generate_uuid, utcnow


class Document(Base):
    __tablename__ = "documents"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    mime_type = Column(String(100), nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    file_path = Column(String(500), nullable=False)
    status = Column(String(50), default="uploaded", index=True)  # uploaded, processing, indexed, failed
    chunk_count = Column(Integer, default=0)
    doc_metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, index=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    # Relationships
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan", order_by="DocumentChunk.chunk_index")


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    document_id = Column(String(36), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    page_number = Column(Integer, nullable=True)
    embedding = Column(JSON, nullable=True)  # Stored as JSON float array for universal DB compatibility
    chunk_metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    # Relationships
    document = relationship("Document", back_populates="chunks")


class Artifact(Base):
    __tablename__ = "artifacts"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    task_id = Column(String(36), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    artifact_type = Column(String(50), nullable=False)  # report, chart, data, code
    file_path = Column(String(500), nullable=True)
    content = Column(Text, nullable=True)
    artifact_metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    # Relationships
    task = relationship("Task", back_populates="artifacts")


class Source(Base):
    __tablename__ = "sources"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    task_id = Column(String(36), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False, index=True)
    claim = Column(Text, nullable=True)
    source_type = Column(String(50), nullable=False)  # document, web, database, python
    title = Column(String(255), nullable=False)
    url = Column(String(1000), nullable=True)
    document_id = Column(String(36), nullable=True)
    page_number = Column(Integer, nullable=True)
    chunk_id = Column(String(36), nullable=True)
    snippet = Column(Text, nullable=False)
    confidence_score = Column(Float, default=1.0)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    # Relationships
    task = relationship("Task", back_populates="sources")


Index("ix_document_chunks_doc_idx", DocumentChunk.document_id, DocumentChunk.chunk_index)
Index("ix_sources_task_type", Source.task_id, Source.source_type)
Index("ix_artifacts_task_type", Artifact.task_id, Artifact.artifact_type)
