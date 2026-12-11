import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

DEFAULT_DB_PATH = Path("data/chatbot.db")
VALID_ROLES = {"user", "assistant"}


def _utc_now_iso() -> str:
    """Return current UTC timestamp in ISO 8601 format with Z suffix."""
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


@contextmanager
def _get_connection(db_path: Path | str = DEFAULT_DB_PATH) -> Iterator[sqlite3.Connection]:
    """Open a SQLite connection with foreign keys enabled and safe commit/rollback."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path | str = DEFAULT_DB_PATH) -> None:
    """Initialize SQLite database and create tables if they do not exist."""
    with _get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                model TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
            );
            """
        )
        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_messages_conversation_id
            ON messages (conversation_id, created_at, id);
            """
        )


def create_conversation(
    title: str = "New Chat",
    db_path: Path | str = DEFAULT_DB_PATH,
) -> int:
    """Create a new conversation and return its ID."""
    clean_title = title.strip() if title and title.strip() else "New Chat"
    created_at = _utc_now_iso()

    with _get_connection(db_path) as conn:
        cursor = conn.execute(
            "INSERT INTO conversations (title, created_at) VALUES (?, ?);",
            (clean_title, created_at),
        )
        return int(cursor.lastrowid)


def save_message(
    conversation_id: int,
    role: str,
    content: str,
    model: str | None = None,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> int:
    """Save a single message to a conversation and return its ID."""
    if role not in VALID_ROLES:
        raise ValueError(f"Invalid role '{role}'. Must be one of: {sorted(VALID_ROLES)}")

    created_at = _utc_now_iso()

    with _get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO messages (conversation_id, role, content, model, created_at)
            VALUES (?, ?, ?, ?, ?);
            """,
            (conversation_id, role, content, model, created_at),
        )
        return int(cursor.lastrowid)


def save_message_pair(
    conversation_id: int,
    user_content: str,
    assistant_content: str,
    model: str | None = None,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> tuple[int, int]:
    """Atomically save a user message and its assistant reply in one transaction."""
    user_ts = _utc_now_iso()
    assistant_ts = _utc_now_iso()

    with _get_connection(db_path) as conn:
        user_cur = conn.execute(
            """
            INSERT INTO messages (conversation_id, role, content, model, created_at)
            VALUES (?, 'user', ?, NULL, ?);
            """,
            (conversation_id, user_content, user_ts),
        )
        assistant_cur = conn.execute(
            """
            INSERT INTO messages (conversation_id, role, content, model, created_at)
            VALUES (?, 'assistant', ?, ?, ?);
            """,
            (conversation_id, assistant_content, model, assistant_ts),
        )
        return int(user_cur.lastrowid), int(assistant_cur.lastrowid)


def get_messages(
    conversation_id: int,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> list[dict]:
    """Return all messages for a conversation ordered oldest to newest."""
    with _get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT id, conversation_id, role, content, model, created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY created_at ASC, id ASC;
            """,
            (conversation_id,),
        ).fetchall()
        return [dict(row) for row in rows]


def get_conversations(db_path: Path | str = DEFAULT_DB_PATH) -> list[dict]:
    """Return all conversations ordered newest to oldest."""
    with _get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT id, title, created_at
            FROM conversations
            ORDER BY created_at DESC, id DESC;
            """
        ).fetchall()
        return [dict(row) for row in rows]


def get_conversation(
    conversation_id: int,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> dict | None:
    """Return a single conversation by ID, or None if not found."""
    with _get_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT id, title, created_at
            FROM conversations
            WHERE id = ?;
            """,
            (conversation_id,),
        ).fetchone()
        return dict(row) if row is not None else None


def delete_conversation(
    conversation_id: int,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> bool:
    """Delete a conversation and its cascaded messages. Return True if deleted."""
    with _get_connection(db_path) as conn:
        cursor = conn.execute(
            "DELETE FROM conversations WHERE id = ?;",
            (conversation_id,),
        )
        return cursor.rowcount > 0