"""
Health check and system telemetry endpoint.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from backend.app.core.config import settings
from backend.app.database.session import get_db

router = APIRouter(tags=["System"])


@router.get("/health")
async def get_health(db: AsyncSession = Depends(get_db)):
    """
    Returns system status, active database connectivity, LLM provider readiness,
    and storage health.
    """
    db_status = "connected"
    try:
        await db.execute(text("SELECT 1"))
    except Exception as exc:
        db_status = f"unhealthy: {str(exc)}"

    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "app": settings.APP_NAME,
        "name": settings.APP_FULL_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
        "database": {
            "status": db_status,
            "dialect": "postgresql" if settings.is_postgres else "sqlite",
        },
        "llm": {
            "provider": settings.DEFAULT_LLM_PROVIDER,
            "model": settings.GROQ_DEFAULT_MODEL,
            "fast_model": settings.GROQ_FAST_MODEL,
            "configured": bool(settings.GROQ_API_KEY and len(settings.GROQ_API_KEY.strip()) > 5),
        },
        "storage": {
            "uploads_ready": settings.uploads_dir.exists(),
            "artifacts_ready": settings.artifacts_dir.exists(),
        },
    }
