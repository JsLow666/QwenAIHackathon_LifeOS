from pathlib import Path

import chromadb
from chromadb.api import ClientAPI
from chromadb.api.models.Collection import Collection

from app.config import Settings


MEMORY_COLLECTION_NAME = "lifeos_memories"


def get_chroma_path(settings: Settings) -> Path:
    """Return the configured Chroma storage path as a Path object."""

    return Path(settings.chroma_path)


def get_chroma_client(settings: Settings) -> ClientAPI:
    """Create a persistent Chroma client for local vector storage."""

    chroma_path = get_chroma_path(settings)
    chroma_path.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(chroma_path))


def get_memory_collection(settings: Settings) -> Collection:
    """Return the Chroma collection used for LifeOS memory embeddings."""

    client = get_chroma_client(settings)
    return client.get_or_create_collection(name=MEMORY_COLLECTION_NAME)


def initialize_vector_store(settings: Settings) -> None:
    """Create the Chroma storage directory and memory collection."""

    get_memory_collection(settings)


def add_memory_embedding(
    settings: Settings,
    *,
    chroma_id: str,
    content: str,
    embedding: list[float],
    metadata: dict[str, str | int | float],
) -> None:
    """Store one memory embedding in the LifeOS Chroma collection."""

    collection = get_memory_collection(settings)
    collection.add(
        ids=[chroma_id],
        documents=[content],
        embeddings=[embedding],
        metadatas=[metadata],
    )


def query_similar_memories(
    settings: Settings,
    *,
    query_embedding: list[float],
    limit: int,
) -> list[dict[str, float | str]]:
    """Return active memory IDs from Chroma ordered by vector distance."""

    collection = get_memory_collection(settings)
    result = collection.query(
        query_embeddings=[query_embedding],
        n_results=limit,
        where={"status": "active"},
        include=["distances"],
    )

    ids = result.get("ids", [[]])[0]
    distances = result.get("distances", [[]])[0]
    matches: list[dict[str, float | str]] = []
    for chroma_id, distance in zip(ids, distances, strict=False):
        matches.append(
            {
                "chroma_id": chroma_id,
                "distance": float(distance),
                "similarity": _distance_to_similarity(float(distance)),
            }
        )
    return matches


def update_memory_status(
    settings: Settings,
    *,
    chroma_ids: list[str],
    status: str,
) -> None:
    """Update Chroma metadata status for memories that changed lifecycle state."""

    if not chroma_ids:
        return

    collection = get_memory_collection(settings)
    for chroma_id in chroma_ids:
        existing = collection.get(ids=[chroma_id], include=["metadatas"])
        metadata = existing.get("metadatas", [])
        if not metadata:
            continue

        updated_metadata = dict(metadata[0] or {})
        updated_metadata["status"] = status
        collection.update(ids=[chroma_id], metadatas=[updated_metadata])


def _distance_to_similarity(distance: float) -> float:
    """Convert a Chroma distance value into a 0 to 1 similarity score."""

    return 1 / (1 + max(distance, 0.0))
