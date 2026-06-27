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
