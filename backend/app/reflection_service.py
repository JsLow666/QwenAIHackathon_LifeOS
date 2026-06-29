from app.config import Settings, get_settings
from app.database import list_memories, save_reflection
from app.qwen_client import QwenClient, get_qwen_client
from app.schemas import Reflection


def reflection_from_row(row) -> Reflection:
    """Convert a SQLite reflection row into the API response schema."""

    return Reflection(
        id=row["id"],
        content=row["content"],
        importance=row["importance"],
        created_at=row["created_at"],
        status=row["status"],
    )


def generate_and_store_reflections(
    *,
    settings: Settings | None = None,
    qwen_client: QwenClient | None = None,
) -> list[Reflection]:
    """Generate high-level reflections from active memories and save them."""

    active_settings = settings or get_settings()
    active_qwen_client = qwen_client or get_qwen_client()
    active_memory_rows = list_memories(active_settings, "active")
    memory_texts = [row["content"] for row in active_memory_rows]
    reflection_texts = active_qwen_client.generate_reflection(memory_texts)

    reflections: list[Reflection] = []
    for reflection_text in reflection_texts:
        content = reflection_text.strip()
        if not content:
            continue
        row = save_reflection(active_settings, content=content)
        reflections.append(reflection_from_row(row))

    return reflections
