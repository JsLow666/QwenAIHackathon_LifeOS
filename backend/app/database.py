import sqlite3
from pathlib import Path
from typing import Literal

from app.config import Settings


MessageRole = Literal["user", "assistant", "system"]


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
