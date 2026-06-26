import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import get_settings
from app.database import initialize_database
from app.schemas import (
    ChatRequest,
    ChatResponse,
    DashboardResponse,
    HealthResponse,
    SchemaPreviewResponse,
)
from app.vector_store import initialize_vector_store


# Use Uvicorn's configured logger so startup diagnostics appear in the same
# terminal output as the server lifecycle messages.
logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run startup and shutdown hooks for the FastAPI application."""

    settings = get_settings()
    # Log only non-secret configuration so Step 3 can be verified safely.
    logger.info("LifeOS configuration loaded: %s", settings.public_summary())
    initialize_database(settings)
    logger.info("LifeOS SQLite database initialized at %s", settings.database_path)
    initialize_vector_store(settings)
    logger.info("LifeOS Chroma vector store initialized at %s", settings.chroma_path)
    yield


app = FastAPI(
    title="LifeOS API",
    description="MVP backend for the LifeOS memory agent.",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """Return a simple liveness response for local verification."""

    return HealthResponse(status="ok")


@app.get("/schema-preview", response_model=SchemaPreviewResponse)
def schema_preview() -> SchemaPreviewResponse:
    """Expose MVP schemas in FastAPI docs before feature endpoints exist."""

    return SchemaPreviewResponse(
        chat_request=ChatRequest(message="Hello LifeOS"),
        chat_response=ChatResponse(response="LifeOS schema preview response."),
        dashboard_response=DashboardResponse(),
    )
