import sqlite3
from pathlib import Path
from typing import Literal

from app.config import Settings


MessageRole = Literal["user", "assistant", "system"]
MemoryLayer = Literal["episodic", "semantic", "procedural"]


def get_database_path(settings: Settings) -> Path:
    """Return the configured SQLite database path as a Path object."""

    return Path(settings.database_path)


def get_connection(settings: Settings) -> sqlite3.Connection:
    """Create a SQLite connection for the configured database file."""

    database_path = get_database_path(settings)
    database_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database(settings: Settings) -> None:
    """Create the MVP SQLite tables when they do not already exist."""

    with get_connection(settings) as connection:
        # Chat history for cross-session recall and debugging.
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        # Structured memory metadata. The vector itself lives in Chroma and is
        # linked through chroma_id.
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                layer TEXT NOT NULL,
                type TEXT NOT NULL,
                importance INTEGER NOT NULL,
                confidence REAL NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                last_accessed TEXT,
                access_count INTEGER NOT NULL DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'active',
                chroma_id TEXT
            )
            """
        )

        # Higher-level insights generated from active memories.
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS reflections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                importance INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                status TEXT NOT NULL DEFAULT 'active'
            )
            """
        )

        connection.commit()


def save_message(
    settings: Settings,
    *,
    session_id: str,
    role: MessageRole,
    content: str,
) -> sqlite3.Row:
    """Store a chat message and return the created database row."""

    with get_connection(settings) as connection:
        cursor = connection.execute(
            """
            INSERT INTO messages (session_id, role, content)
            VALUES (?, ?, ?)
            """,
            (session_id, role, content),
        )
        connection.commit()

        row = connection.execute(
            """
            SELECT id, session_id, role, content, created_at
            FROM messages
            WHERE id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()

    if row is None:
        raise RuntimeError("Message was not saved.")

    return row


def list_messages(settings: Settings, session_id: str | None = None) -> list[sqlite3.Row]:
    """Return stored messages, optionally filtered by session ID."""

    with get_connection(settings) as connection:
        if session_id:
            return connection.execute(
                """
                SELECT id, session_id, role, content, created_at
                FROM messages
                WHERE session_id = ?
                ORDER BY id ASC
                """,
                (session_id,),
            ).fetchall()

        return connection.execute(
            """
            SELECT id, session_id, role, content, created_at
            FROM messages
            ORDER BY id ASC
            """
        ).fetchall()


def save_memory(
    settings: Settings,
    *,
    content: str,
    layer: MemoryLayer,
    memory_type: str,
    importance: int,
    confidence: float,
    chroma_id: str | None = None,
) -> sqlite3.Row:
    """Store an accepted long-term memory and return the created row."""

    with get_connection(settings) as connection:
        cursor = connection.execute(
            """
            INSERT INTO memories (
                content,
                layer,
                type,
                importance,
                confidence,
                chroma_id
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (content, layer, memory_type, importance, confidence, chroma_id),
        )
        connection.commit()

        row = connection.execute(
            """
            SELECT
                id,
                content,
                layer,
                type,
                importance,
                confidence,
                created_at,
                last_accessed,
                access_count,
                status,
                chroma_id
            FROM memories
            WHERE id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()

    if row is None:
        raise RuntimeError("Memory was not saved.")

    return row


def list_memories(settings: Settings, status: str | None = None) -> list[sqlite3.Row]:
    """Return stored memories, optionally filtered by active or archived status."""

    with get_connection(settings) as connection:
        if status:
            return connection.execute(
                """
                SELECT
                    id,
                    content,
                    layer,
                    type,
                    importance,
                    confidence,
                    created_at,
                    last_accessed,
                    access_count,
                    status,
                    chroma_id
                FROM memories
                WHERE status = ?
                ORDER BY id ASC
                """,
                (status,),
            ).fetchall()

        return connection.execute(
            """
            SELECT
                id,
                content,
                layer,
                type,
                importance,
                confidence,
                created_at,
                last_accessed,
                access_count,
                status,
                chroma_id
            FROM memories
            ORDER BY id ASC
            """
        ).fetchall()


def get_memories_by_chroma_ids(
    settings: Settings,
    chroma_ids: list[str],
) -> dict[str, sqlite3.Row]:
    """Return active memory rows keyed by their Chroma IDs."""

    if not chroma_ids:
        return {}

    placeholders = ",".join("?" for _ in chroma_ids)
    with get_connection(settings) as connection:
        rows = connection.execute(
            f"""
            SELECT
                id,
                content,
                layer,
                type,
                importance,
                confidence,
                created_at,
                last_accessed,
                access_count,
                status,
                chroma_id
            FROM memories
            WHERE status = 'active'
            AND chroma_id IN ({placeholders})
            """,
            chroma_ids,
        ).fetchall()

    return {row["chroma_id"]: row for row in rows}


def mark_memories_accessed(settings: Settings, memory_ids: list[int]) -> None:
    """Increment access count and update last accessed time for used memories."""

    if not memory_ids:
        return

    placeholders = ",".join("?" for _ in memory_ids)
    with get_connection(settings) as connection:
        connection.execute(
            f"""
            UPDATE memories
            SET
                access_count = access_count + 1,
                last_accessed = CURRENT_TIMESTAMP
            WHERE id IN ({placeholders})
            """,
            memory_ids,
        )
        connection.commit()


def strengthen_memory(
    settings: Settings,
    *,
    memory_id: int,
    importance: int,
    confidence: float,
) -> sqlite3.Row:
    """Strengthen an existing memory instead of storing a near-duplicate."""

    with get_connection(settings) as connection:
        connection.execute(
            """
            UPDATE memories
            SET
                importance = MAX(importance, ?),
                confidence = MAX(confidence, ?),
                access_count = access_count + 1,
                last_accessed = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (importance, confidence, memory_id),
        )
        connection.commit()

        row = connection.execute(
            """
            SELECT
                id,
                content,
                layer,
                type,
                importance,
                confidence,
                created_at,
                last_accessed,
                access_count,
                status,
                chroma_id
            FROM memories
            WHERE id = ?
            """,
            (memory_id,),
        ).fetchone()

    if row is None:
        raise RuntimeError("Memory was not strengthened.")

    return row


def save_reflection(
    settings: Settings,
    *,
    content: str,
    importance: int = 8,
) -> sqlite3.Row:
    """Store a generated reflection and return the created row."""

    with get_connection(settings) as connection:
        cursor = connection.execute(
            """
            INSERT INTO reflections (content, importance)
            VALUES (?, ?)
            """,
            (content, importance),
        )
        connection.commit()

        row = connection.execute(
            """
            SELECT id, content, importance, created_at, status
            FROM reflections
            WHERE id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()

    if row is None:
        raise RuntimeError("Reflection was not saved.")

    return row


def list_reflections(settings: Settings, status: str | None = None) -> list[sqlite3.Row]:
    """Return stored reflections, optionally filtered by status."""

    with get_connection(settings) as connection:
        if status:
            return connection.execute(
                """
                SELECT id, content, importance, created_at, status
                FROM reflections
                WHERE status = ?
                ORDER BY id ASC
                """,
                (status,),
            ).fetchall()

        return connection.execute(
            """
            SELECT id, content, importance, created_at, status
            FROM reflections
            ORDER BY id ASC
            """
        ).fetchall()


def archive_decayed_memories(settings: Settings) -> list[sqlite3.Row]:
    """Archive active memories that meet the MVP forgetting rules."""

    with get_connection(settings) as connection:
        rows = connection.execute(
            """
            SELECT
                id,
                content,
                layer,
                type,
                importance,
                confidence,
                created_at,
                last_accessed,
                access_count,
                status,
                chroma_id
            FROM memories
            WHERE status = 'active'
            AND (
                (importance <= 4 AND access_count = 0)
                OR confidence < 0.5
            )
            ORDER BY id ASC
            """
        ).fetchall()

        memory_ids = [row["id"] for row in rows]
        if memory_ids:
            placeholders = ",".join("?" for _ in memory_ids)
            connection.execute(
                f"""
                UPDATE memories
                SET status = 'archived'
                WHERE id IN ({placeholders})
                """,
                memory_ids,
            )
            connection.commit()

    return rows


def count_memories_by_layer(settings: Settings) -> dict[str, int]:
    """Return active memory counts grouped by cognitive memory layer."""

    with get_connection(settings) as connection:
        rows = connection.execute(
            """
            SELECT layer, COUNT(*) AS count
            FROM memories
            WHERE status = 'active'
            GROUP BY layer
            """
        ).fetchall()

    return {row["layer"]: row["count"] for row in rows}
