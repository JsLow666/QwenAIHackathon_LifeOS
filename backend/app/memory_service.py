from typing import Any
from uuid import uuid4

from app.config import Settings, get_settings
from app.database import save_memory
from app.qwen_client import QwenClient, get_qwen_client
from app.schemas import Memory
from app.vector_store import add_memory_embedding


VALID_MEMORY_LAYERS = {"episodic", "semantic", "procedural"}
MINIMUM_IMPORTANCE_TO_STORE = 5


def memory_from_row(row) -> Memory:
    """Convert a SQLite memory row into the API response schema."""

    return Memory(
        id=row["id"],
        content=row["content"],
        layer=row["layer"],
        type=row["type"],
        importance=row["importance"],
        confidence=row["confidence"],
        created_at=row["created_at"],
        last_accessed=row["last_accessed"],
        access_count=row["access_count"],
        status=row["status"],
        chroma_id=row["chroma_id"],
    )


def extract_and_store_memories(
    user_message: str,
    *,
    settings: Settings | None = None,
    qwen_client: QwenClient | None = None,
) -> list[Memory]:
    """Extract memory candidates with Qwen and store useful long-term memories."""

    active_settings = settings or get_settings()
    active_qwen_client = qwen_client or get_qwen_client()
    candidates = active_qwen_client.extract_memories(user_message)

    stored_memories: list[Memory] = []
    for candidate in candidates:
        normalized = _normalize_memory_candidate(candidate)
        if normalized is None:
            continue

        chroma_id = f"memory-{uuid4()}"
        embedding = active_qwen_client.generate_embedding(normalized["content"])
        add_memory_embedding(
            active_settings,
            chroma_id=chroma_id,
            content=normalized["content"],
            embedding=embedding,
            metadata={
                "layer": normalized["layer"],
                "type": normalized["type"],
                "importance": normalized["importance"],
                "confidence": normalized["confidence"],
                "status": "active",
            },
        )

        row = save_memory(
            active_settings,
            content=normalized["content"],
            layer=normalized["layer"],
            memory_type=normalized["type"],
            importance=normalized["importance"],
            confidence=normalized["confidence"],
            chroma_id=chroma_id,
        )
        stored_memories.append(memory_from_row(row))

    return stored_memories


def _normalize_memory_candidate(candidate: dict[str, Any]) -> dict[str, Any] | None:
    """Validate and normalize one extracted memory candidate."""

    content = str(candidate.get("content", "")).strip()
    layer = str(candidate.get("layer", "")).strip().lower()
    memory_type = str(candidate.get("type", "fact")).strip().lower() or "fact"

    if not content or layer not in VALID_MEMORY_LAYERS:
        return None

    try:
        importance = int(candidate.get("importance", 0))
        confidence = float(candidate.get("confidence", 0))
    except (TypeError, ValueError):
        return None

    importance = max(1, min(10, importance))
    confidence = max(0.0, min(1.0, confidence))

    if importance < MINIMUM_IMPORTANCE_TO_STORE:
        return None

    return {
        "content": content,
        "layer": layer,
        "type": memory_type,
        "importance": importance,
        "confidence": confidence,
    }
