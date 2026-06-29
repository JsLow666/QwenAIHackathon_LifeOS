import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.agent_service import handle_chat
from app.config import get_settings
from app.database import initialize_database, list_memories, list_messages, save_message
from app.dashboard_service import get_dashboard_data
from app.decay_service import apply_memory_decay
from app.memory_service import extract_and_store_memories, memory_from_row, retrieve_memories
from app.reflection_service import generate_and_store_reflections
from app.schemas import (
    ChatRequest,
    ChatResponse,
    DashboardResponse,
    HealthResponse,
    Memory,
    MemoryExtractionRequest,
    MemoryExtractionResponse,
    MemoryRetrievalRequest,
    MemoryRetrievalResponse,
    MemoryDecayResponse,
    MemoriesResponse,
    Message,
    MessageCreate,
    MessagePairCreate,
    MessagePairResponse,
    ReflectionGenerationResponse,
    SchemaPreviewResponse,
)
from app.vector_store import initialize_vector_store
from fastapi.middleware.cors import CORSMiddleware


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

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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


@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    """Answer a user message using retrieved LifeOS memories."""

    return handle_chat(payload)


@app.get("/memories", response_model=MemoriesResponse)
def get_memories(status: str | None = None) -> MemoriesResponse:
    """Return stored memories, optionally filtered by status."""

    settings = get_settings()
    rows = list_memories(settings, status=status)
    return MemoriesResponse(memories=[memory_from_row(row) for row in rows])


@app.get("/dashboard", response_model=DashboardResponse)
def dashboard() -> DashboardResponse:
    """Return active, archived, reflected, and recently retrieved memory data."""

    return get_dashboard_data()


@app.post("/reflections/generate", response_model=ReflectionGenerationResponse)
def generate_reflections() -> ReflectionGenerationResponse:
    """Generate high-level reflection memories from active memories."""

    return ReflectionGenerationResponse(reflections=generate_and_store_reflections())


@app.post("/memories/decay", response_model=MemoryDecayResponse)
def decay_memories() -> MemoryDecayResponse:
    """Archive low-value or low-confidence memories."""

    return MemoryDecayResponse(archived_memories=apply_memory_decay())


def _message_from_row(row) -> Message:
    """Convert a SQLite message row into the API response schema."""

    return Message(
        id=row["id"],
        session_id=row["session_id"],
        role=row["role"],
        content=row["content"],
        created_at=row["created_at"],
    )


@app.post("/debug/messages", response_model=Message)
def create_debug_message(payload: MessageCreate) -> Message:
    """Store one message while the full chat endpoint is not built yet."""

    settings = get_settings()
    row = save_message(
        settings,
        session_id=payload.session_id,
        role=payload.role,
        content=payload.content,
    )
    return _message_from_row(row)


@app.post("/debug/message-pairs", response_model=MessagePairResponse)
def create_debug_message_pair(payload: MessagePairCreate) -> MessagePairResponse:
    """Store a user message and assistant reply for Step 8 verification."""

    settings = get_settings()
    user_row = save_message(
        settings,
        session_id=payload.session_id,
        role="user",
        content=payload.user_message,
    )
    assistant_row = save_message(
        settings,
        session_id=payload.session_id,
        role="assistant",
        content=payload.assistant_response,
    )
    return MessagePairResponse(
        user_message=_message_from_row(user_row),
        assistant_message=_message_from_row(assistant_row),
    )


@app.get("/debug/messages", response_model=list[Message])
def get_debug_messages(session_id: str | None = None) -> list[Message]:
    """List stored messages for Step 8 verification."""

    settings = get_settings()
    rows = list_messages(settings, session_id=session_id)
    return [_message_from_row(row) for row in rows]


@app.post("/debug/extract-memories", response_model=MemoryExtractionResponse)
def create_debug_memories(payload: MemoryExtractionRequest) -> MemoryExtractionResponse:
    """Extract and store long-term memories for Step 9 verification."""

    stored_memories = extract_and_store_memories(payload.message)
    return MemoryExtractionResponse(stored_memories=stored_memories)


@app.get("/debug/memories", response_model=list[Memory])
def get_debug_memories(status: str | None = None) -> list[Memory]:
    """List stored memories for Step 9 verification."""

    settings = get_settings()
    rows = list_memories(settings, status=status)
    return [memory_from_row(row) for row in rows]


@app.post("/debug/retrieve-memories", response_model=MemoryRetrievalResponse)
def retrieve_debug_memories(payload: MemoryRetrievalRequest) -> MemoryRetrievalResponse:
    """Retrieve ranked memories and update access tracking for Steps 12 to 14."""

    retrieved_memories = retrieve_memories(payload.query, limit=payload.limit)
    return MemoryRetrievalResponse(retrieved_memories=retrieved_memories)
