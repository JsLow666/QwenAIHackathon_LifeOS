import json
from functools import lru_cache
from typing import Any

from openai import OpenAI

from app.config import Settings, get_settings


class QwenClientError(RuntimeError):
    """Raised when the Qwen client cannot complete a model request."""


class QwenClient:
    """Small OpenAI-compatible client for Qwen Cloud model calls."""

    def __init__(self, settings: Settings) -> None:
        """Create a Qwen client from application settings."""

        if not settings.qwen_api_key:
            raise QwenClientError("QWEN_API_KEY is not configured.")

        self.settings = settings
        self.client = OpenAI(
            api_key=settings.qwen_api_key,
            base_url=settings.qwen_base_url,
        )

    def generate_response(self, user_message: str, context: str = "") -> str:
        """Generate the final assistant response for a user message."""

        messages = [
            {
                "role": "system",
                "content": (
                    "You are LifeOS, a helpful AI agent with persistent memory. "
                    "Use the provided memory context when it is relevant."
                ),
            }
        ]

        if context:
            messages.append(
                {
                    "role": "system",
                    "content": f"Memory context:\n{context}",
                }
            )

        messages.append({"role": "user", "content": user_message})

        response = self.client.chat.completions.create(
            model=self.settings.qwen_model,
            messages=messages,
        )
        return response.choices[0].message.content or ""

    def extract_memories(self, user_message: str) -> list[dict[str, Any]]:
        """Extract long-term memory candidates from a user message."""

        prompt = (
            "Extract only important long-term memories from the user message. "
            "Ignore trivial, temporary, or one-off details. Return only a JSON "
            "object with a memories array. Each memory must include content, "
            "layer, type, importance, and confidence. Layer must be episodic, "
            "semantic, or procedural. Importance must be 1 to 10. Confidence "
            "must be 0 to 1.\n\n"
            f"User message: {user_message}"
        )

        raw_text = self._generate_json_text(prompt)
        parsed = self._parse_json(raw_text)
        memories = parsed.get("memories") if isinstance(parsed, dict) else parsed
        if not isinstance(memories, list):
            return []
        return [item for item in memories if isinstance(item, dict)]

    def generate_reflection(self, memories: list[str]) -> list[str]:
        """Generate high-level reflection memories from active memories."""

        if not memories:
            return []

        memory_lines = "\n".join(f"- {memory}" for memory in memories)
        prompt = (
            "Create 1 to 3 concise high-level reflections from these memories. "
            "Return only a JSON object with a reflections array of strings. "
            "Do not include explanations.\n\n"
            f"Memories:\n{memory_lines}"
        )

        raw_text = self._generate_json_text(prompt)
        parsed = self._parse_json(raw_text)
        reflections = parsed.get("reflections") if isinstance(parsed, dict) else parsed
        if not isinstance(reflections, list):
            return []
        return [item for item in reflections if isinstance(item, str)]

    def generate_embedding(self, text: str) -> list[float]:
        """Create an embedding vector for memory storage or retrieval."""

        response = self.client.embeddings.create(
            model=self.settings.qwen_embedding_model,
            input=text,
        )
        return response.data[0].embedding

    def _generate_json_text(self, prompt: str) -> str:
        """Ask Qwen for JSON-only output and return the raw text content."""

        response = self.client.chat.completions.create(
            model=self.settings.qwen_model,
            messages=[
                {
                    "role": "system",
                    "content": "You return valid JSON only.",
                },
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
        )
        return response.choices[0].message.content or ""

    @staticmethod
    def _parse_json(raw_text: str) -> Any:
        """Parse Qwen JSON output with a clear error for invalid content."""

        try:
            return json.loads(raw_text)
        except json.JSONDecodeError as exc:
            raise QwenClientError("Qwen returned invalid JSON.") from exc


@lru_cache
def get_qwen_client() -> QwenClient:
    """Return a cached Qwen client for application services."""

    return QwenClient(get_settings())
