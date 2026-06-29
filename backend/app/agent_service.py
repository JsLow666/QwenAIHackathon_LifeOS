from app.config import Settings, get_settings
from app.database import list_reflections, save_message
from app.memory_service import build_context, extract_and_store_memories, retrieve_memories
from app.qwen_client import QwenClient, get_qwen_client
from app.schemas import ChatRequest, ChatResponse


def handle_chat(
    payload: ChatRequest,
    *,
    settings: Settings | None = None,
    qwen_client: QwenClient | None = None,
) -> ChatResponse:
    """Run the MVP chat flow with retrieval, response generation, and memory writeback."""

    active_settings = settings or get_settings()
    active_qwen_client = qwen_client or get_qwen_client()

    save_message(
        active_settings,
        session_id=payload.session_id,
        role="user",
        content=payload.message,
    )

    retrieved_items = retrieve_memories(
        payload.message,
        settings=active_settings,
        qwen_client=active_qwen_client,
    )
    memory_context = build_context(retrieved_items)
    reflection_context = _build_reflection_context(active_settings)
    if reflection_context:
        memory_context = "\n\n".join(part for part in [memory_context, reflection_context] if part)

    response_text = active_qwen_client.generate_response(
        payload.message,
        context=memory_context,
    )

    save_message(
        active_settings,
        session_id=payload.session_id,
        role="assistant",
        content=response_text,
    )

    new_memories = extract_and_store_memories(
        payload.message,
        settings=active_settings,
        qwen_client=active_qwen_client,
    )

    return ChatResponse(
        response=response_text,
        retrieved_memories=[item.memory for item in retrieved_items],
        new_memories=new_memories,
    )


def _build_reflection_context(settings: Settings) -> str:
    """Build a compact context block from active reflection memories."""

    rows = list_reflections(settings, "active")
    if not rows:
        return ""

    lines = ["High-level reflections:"]
    for row in rows:
        lines.append(f"- [importance {row['importance']}] {row['content']}")
    return "\n".join(lines)
