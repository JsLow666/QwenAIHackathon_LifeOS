from typing import Literal

from pydantic import BaseModel, Field


MemoryLayer = Literal["episodic", "semantic", "procedural"]
MemoryStatus = Literal["active", "archived"]
MessageRole = Literal["user", "assistant", "system"]


class HealthResponse(BaseModel):
    """Response returned by the health check endpoint."""

    status: str


class ChatRequest(BaseModel):
    """Request body for sending a message to the LifeOS agent."""

    message: str = Field(..., min_length=1)
    session_id: str = Field(default="default")


class MessageCreate(BaseModel):
    """Request body for storing a message during backend verification."""

    session_id: str = Field(default="default")
    role: MessageRole
    content: str = Field(..., min_length=1)


class Message(BaseModel):
    """Stored chat message returned by the API."""

    id: int
    session_id: str
    role: MessageRole
    content: str
    created_at: str


class MessagePairCreate(BaseModel):
    """Request body for storing a user message and assistant reply together."""

    session_id: str = Field(default="default")
    user_message: str = Field(..., min_length=1)
    assistant_response: str = Field(default="Message stored for Step 8 verification.")


class MessagePairResponse(BaseModel):
    """Response returned after storing a user and assistant message pair."""

    user_message: Message
    assistant_message: Message


class Memory(BaseModel):
    """Structured memory record returned by the API."""

    id: int | None = None
    content: str
    layer: MemoryLayer
    type: str
    importance: int = Field(..., ge=1, le=10)
    confidence: float = Field(..., ge=0, le=1)
    created_at: str | None = None
    last_accessed: str | None = None
    access_count: int = Field(default=0, ge=0)
    status: MemoryStatus = "active"
    chroma_id: str | None = None


class MemoryExtractionRequest(BaseModel):
    """Request body for extracting memories from a user message."""

    message: str = Field(..., min_length=1)


class MemoryExtractionResponse(BaseModel):
    """Memories accepted and stored after extraction."""

    stored_memories: list[Memory] = Field(default_factory=list)


class MemoryRetrievalRequest(BaseModel):
    """Request body for retrieving memories related to a query."""

    query: str = Field(..., min_length=1)
    limit: int | None = Field(default=None, ge=1, le=20)


class RetrievedMemory(BaseModel):
    """A retrieved memory with ranking details for debugging."""

    memory: Memory
    vector_similarity: float
    final_score: float


class MemoryRetrievalResponse(BaseModel):
    """Ranked memories retrieved for a query."""

    retrieved_memories: list[RetrievedMemory] = Field(default_factory=list)


class ReflectionGenerationResponse(BaseModel):
    """Reflections generated and stored from active memories."""

    reflections: list["Reflection"] = Field(default_factory=list)


class MemoryDecayResponse(BaseModel):
    """Memories archived by a manual decay run."""

    archived_memories: list[Memory] = Field(default_factory=list)


class Reflection(BaseModel):
    """High-level insight generated from active memories."""

    id: int | None = None
    content: str
    importance: int = Field(..., ge=1, le=10)
    created_at: str | None = None
    status: MemoryStatus = "active"


class ChatResponse(BaseModel):
    """Response body returned after the agent answers a chat message."""

    response: str
    retrieved_memories: list[Memory] = Field(default_factory=list)
    new_memories: list[Memory] = Field(default_factory=list)


class MemoriesResponse(BaseModel):
    """Stored memories returned by the memories endpoint."""

    memories: list[Memory] = Field(default_factory=list)


class DashboardResponse(BaseModel):
    """Aggregated memory data used by the MVP dashboard."""

    active_memories: list[Memory] = Field(default_factory=list)
    archived_memories: list[Memory] = Field(default_factory=list)
    reflections: list[Reflection] = Field(default_factory=list)
    latest_retrieved_memories: list[Memory] = Field(default_factory=list)
    memory_count_by_layer: dict[MemoryLayer, int] = Field(default_factory=dict)


class SchemaPreviewResponse(BaseModel):
    """Temporary preview response that exposes MVP models in OpenAPI docs."""

    chat_request: ChatRequest
    chat_response: ChatResponse
    dashboard_response: DashboardResponse
