from app.config import Settings, get_settings
from app.database import archive_decayed_memories
from app.memory_service import memory_from_row
from app.schemas import Memory
from app.vector_store import update_memory_status


def apply_memory_decay(settings: Settings | None = None) -> list[Memory]:
    """Archive low-value or low-confidence memories for the MVP forgetting flow."""

    active_settings = settings or get_settings()
    archived_rows = archive_decayed_memories(active_settings)
    chroma_ids = [
        row["chroma_id"]
        for row in archived_rows
        if row["chroma_id"]
    ]
    update_memory_status(active_settings, chroma_ids=chroma_ids, status="archived")
    return [memory_from_row(row).model_copy(update={"status": "archived"}) for row in archived_rows]
