from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    The MVP keeps configuration in one place so the rest of the backend can
    access Qwen, SQLite, Chroma, and memory-budget settings consistently.
    """

    # Qwen credentials and model names. The API key is intentionally excluded
    # from any public summary or startup log output.
    qwen_api_key: str = Field(default="", alias="QWEN_API_KEY")
    qwen_base_url: str = Field(
        default="https://dashscope.aliyuncs.com/compatible-mode/v1",
        alias="QWEN_BASE_URL",
    )
    qwen_model: str = Field(default="qwen-plus", alias="QWEN_MODEL")
    qwen_embedding_model: str = Field(
        default="text-embedding-v4",
        alias="QWEN_EMBEDDING_MODEL",
    )

    # Local MVP storage paths. SQLite stores metadata, while Chroma stores
    # vector embeddings for semantic memory retrieval.
    database_path: str = Field(default="./lifeos.db", alias="DATABASE_PATH")
    chroma_path: str = Field(default="./chroma_db", alias="CHROMA_PATH")

    # Maximum number of memories injected into a model prompt.
    memory_budget: int = Field(default=5, alias="MEMORY_BUDGET")

    # Load a local .env file when present, while allowing real environment
    # variables to override these values in deployment.
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def public_summary(self) -> dict[str, str | int | bool]:
        """Return log-safe settings for startup diagnostics."""

        return {
            "qwen_base_url": self.qwen_base_url,
            "qwen_model": self.qwen_model,
            "qwen_embedding_model": self.qwen_embedding_model,
            "database_path": self.database_path,
            "chroma_path": self.chroma_path,
            "memory_budget": self.memory_budget,
            "qwen_api_key_configured": bool(self.qwen_api_key),
        }


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings.

    Caching avoids reparsing the environment on every request while still
    keeping settings easy to import from other backend modules.
    """

    return Settings()
