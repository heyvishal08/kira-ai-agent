"""
Documents REST API router for document uploads, listing, and deletion.
"""

import shutil
from pathlib import Path
from typing import List
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from sqlalchemy.orm import selectinload

from backend.app.core.config import settings
from backend.app.database.session import get_db
from backend.app.models.document import Document
from backend.app.models.schemas import DocumentResponse

router = APIRouter(prefix="/documents", tags=["Documents"])

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".csv", ".json"}


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """
    Uploads a document for analysis or RAG indexing.
    Supports PDF, DOCX, TXT, Markdown, CSV, and JSON up to 25MB.
    """
    original_filename = file.filename or "unknown"
    ext = Path(original_filename).suffix.lower()

    if ext not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format '{ext}'. Allowed: {', '.join(SUPPORTED_EXTENSIONS)}",
        )

    # Validate file size
    file_bytes = await file.read()
    if len(file_bytes) > settings.UPLOAD_MAX_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {settings.UPLOAD_MAX_BYTES / (1024 * 1024):.1f}MB",
        )

    # Save to disk
    safe_filename = f"{Path(original_filename).stem}_{len(file_bytes)}{ext}"
    target_path = settings.uploads_dir / safe_filename
    with open(target_path, "wb") as f:
        f.write(file_bytes)

    # Register in database
    doc = Document(
        filename=safe_filename,
        original_filename=original_filename,
        mime_type=file.content_type or "application/octet-stream",
        file_size_bytes=len(file_bytes),
        file_path=str(target_path),
        status="uploaded",
        chunk_count=0,
        doc_metadata={"extension": ext, "size_kb": round(len(file_bytes) / 1024, 2)},
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    return doc


@router.get("", response_model=List[DocumentResponse])
async def list_documents(
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """Lists all uploaded and indexed documents."""
    stmt = select(Document).order_by(desc(Document.created_at)).limit(limit).offset(offset)
    result = await db.execute(stmt)
    return list(result.scalars().all())


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Retrieves document metadata by ID."""
    stmt = select(Document).where(Document.id == document_id)
    result = await db.execute(stmt)
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Deletes a document from database and file storage."""
    stmt = select(Document).where(Document.id == document_id)
    result = await db.execute(stmt)
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # Remove physical file if present
    try:
        p = Path(doc.file_path)
        if p.exists():
            p.unlink()
    except Exception:
        pass

    await db.delete(doc)
    await db.commit()
    return None
