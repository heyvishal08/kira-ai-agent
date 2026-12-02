"""
KIRA FastAPI Application Entrypoint.
Orchestrates API routers, database lifecycle, security middlewares, and real-time streams.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

from backend.app.core.config import settings
from backend.app.database.session import init_db
from backend.app.api.health import router as health_router

# Setup logger
logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("kira.api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle event handler: initializes database tables and warmups."""
    logger.info("Starting KIRA Engine...")
    logger.info(f"Environment: {settings.APP_ENV} | Database: {'PostgreSQL' if settings.is_postgres else 'SQLite'}")
    try:
        await init_db()
        logger.info("Database schema initialized successfully.")
    except Exception as exc:
        logger.error(f"Database initialization error: {exc}", exc_info=True)
    try:
        from backend.app.services.sample_data import seed_sample_documents

        await seed_sample_documents()
    except Exception as exc:
        logger.warning(f"Sample data seeding skipped: {exc}")
    yield
    logger.info("Shutting down KIRA Engine.")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description="Evidence-First Autonomous AI Task Agent — API Gateway",
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error processing {request.method} {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "message": "An unexpected error occurred during execution.",
            "detail": str(exc) if settings.DEBUG else None,
        },
    )


# Mount Routers
from backend.app.api.tasks import router as tasks_router
from backend.app.api.documents import router as documents_router
from backend.app.api.tools import router as tools_router
from backend.app.api.evaluations import router as evaluations_router
from backend.app.api.stream import router as stream_router

app.include_router(health_router, prefix="/api")
app.include_router(tasks_router, prefix="/api")
app.include_router(stream_router, prefix="/api")
app.include_router(documents_router, prefix="/api")
app.include_router(tools_router, prefix="/api")
app.include_router(evaluations_router, prefix="/api")


@app.get("/")
async def root():
    return {
        "app": settings.APP_NAME,
        "tagline": "Plan. Execute. Verify. Deliver.",
        "version": settings.APP_VERSION,
        "docs": "/api/docs",
        "health": "/api/health",
    }
