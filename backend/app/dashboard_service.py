from app.config import Settings, get_settings
from app.database import count_memories_by_layer, list_memories, list_reflections
from app.memory_service import memory_from_row
from app.reflection_service import reflection_from_row
from app.schemas import DashboardResponse


def get_dashboard_data(settings: Settings | None = None) -> DashboardResponse:
    """Collect the memory data needed by the MVP dashboard."""

    active_settings = settings or get_settings()
    active_memories = [memory_from_row(row) for row in list_memories(active_settings, "active")]
    archived_memories = [
        memory_from_row(row) for row in list_memories(active_settings, "archived")
    ]
    reflections = [
        reflection_from_row(row) for row in list_reflections(active_settings, "active")
    ]

    return DashboardResponse(
        active_memories=active_memories,
        archived_memories=archived_memories,
        reflections=reflections,
        latest_retrieved_memories=[
            memory
            for memory in active_memories
            if memory.last_accessed is not None
        ],
        memory_count_by_layer=count_memories_by_layer(active_settings),
    )
