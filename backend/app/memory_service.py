from typing import Any
from uuid import uuid4

from app.config import Settings, get_settings
from app.database import (
    get_memories_by_chroma_ids,
    mark_memories_accessed,
    save_memory,
    strengthen_memory,
)
from app.qwen_client import QwenClient, get_qwen_client
from app.schemas import Memory, RetrievedMemory
from app.vector_store import add_memory_embedding, query_similar_memories


VALID_MEMORY_LAYERS = {"episodic", "semantic", "procedural"}
MINIMUM_IMPORTANCE_TO_STORE = 5
CHROMA_CANDIDATE_MULTIPLIER = 3
DEDUPLICATION_SIMILARITY_THRESHOLD = 0.88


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

        embedding = active_qwen_client.generate_embedding(normalized["content"])
        duplicate_row = _find_duplicate_memory(active_settings, embedding)
        if duplicate_row is not None:
            row = strengthen_memory(
                active_settings,
                memory_id=duplicate_row["id"],
                importance=normalized["importance"],
                confidence=normalized["confidence"],
            )
            stored_memories.append(memory_from_row(row))
            continue

        chroma_id = f"memory-{uuid4()}"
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


def _find_duplicate_memory(
    settings: Settings,
    embedding: list[float],
):
    """Return an active memory row when a new candidate is too similar to store."""

    matches = query_similar_memories(
        settings,
        query_embedding=embedding,
        limit=1,
    )
    if not matches:
        return None

    best_match = matches[0]
    if float(best_match["similarity"]) < DEDUPLICATION_SIMILARITY_THRESHOLD:
        return None

    rows_by_chroma_id = get_memories_by_chroma_ids(
        settings,
        [str(best_match["chroma_id"])],
    )
    return rows_by_chroma_id.get(str(best_match["chroma_id"]))


def retrieve_memories(
    query: str,
    *,
    limit: int | None = None,
    settings: Settings | None = None,
    qwen_client: QwenClient | None = None,
) -> list[RetrievedMemory]:
    """Retrieve, rerank, and mark active memories used for a query."""

    active_settings = settings or get_settings()
    active_qwen_client = qwen_client or get_qwen_client()
    memory_limit = limit or active_settings.memory_budget

    query_embedding = active_qwen_client.generate_embedding(query)
    candidate_limit = max(memory_limit * CHROMA_CANDIDATE_MULTIPLIER, memory_limit)
    vector_matches = query_similar_memories(
        active_settings,
        query_embedding=query_embedding,
        limit=candidate_limit,
    )

    chroma_ids = [str(match["chroma_id"]) for match in vector_matches]
    rows_by_chroma_id = get_memories_by_chroma_ids(active_settings, chroma_ids)

    ranked_memories: list[RetrievedMemory] = []
    for match in vector_matches:
        chroma_id = str(match["chroma_id"])
        row = rows_by_chroma_id.get(chroma_id)
        if row is None:
            continue

        vector_similarity = float(match["similarity"])
        final_score = _rank_memory(row, vector_similarity)
        ranked_memories.append(
            RetrievedMemory(
                memory=memory_from_row(row),
                vector_similarity=round(vector_similarity, 4),
                final_score=round(final_score, 4),
            )
        )

    ranked_memories.sort(key=lambda item: item.final_score, reverse=True)
    selected_memories = ranked_memories[:memory_limit]
    mark_memories_accessed(
        active_settings,
        [item.memory.id for item in selected_memories if item.memory.id is not None],
    )
    return selected_memories


def build_context(retrieved_memories: list[RetrievedMemory]) -> str:
    """Build the compact memory context injected into the Qwen prompt."""

    if not retrieved_memories:
        return ""

    lines = ["Relevant memories:"]
    for item in retrieved_memories:
        memory = item.memory
        lines.append(
            "- "
            f"[{memory.layer}/{memory.type}, importance {memory.importance}, "
            f"score {item.final_score}] {memory.content}"
        )
    return "\n".join(lines)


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


def _rank_memory(row, vector_similarity: float) -> float:
    """Calculate the MVP retrieval score for one candidate memory."""

    importance_score = int(row["importance"]) / 10
    recency_bonus = 1.0 if row["last_accessed"] else 0.5
    access_bonus = min(int(row["access_count"]) / 10, 1.0)
    return (
        0.60 * vector_similarity
        + 0.25 * importance_score
        + 0.10 * recency_bonus
        + 0.05 * access_bonus
    )
