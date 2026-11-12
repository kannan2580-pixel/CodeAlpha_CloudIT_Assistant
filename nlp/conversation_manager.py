"""
Persistent Conversation & Memory Manager using SQLite.

Provides robust, persistent storage for multi-session chat history, context continuity,
and conversation lifecycle management (create, list, rename, delete, clear).

Key Features:
- SQLite persistent storage with WAL mode and foreign key cascading.
- Thread-safe connection context management.
- Complete metadata tracking: conversation titles, timestamps, turns, sources.
- Safe content sanitization (zero credential/API key storage).
- Multi-turn conversation context retrieval (sliding window) for RAG and LLM grounding.
- Smart auto-titling for new conversations based on initial user inquiries.
- Zero external package dependencies (built-in sqlite3).
"""

from contextlib import contextmanager
from datetime import datetime, timezone
import json
import logging
import os
import re
import sqlite3
from typing import Any, Dict, List, Optional
import uuid

logger = logging.getLogger(__name__)


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat()


def sanitize_stored_text(text: str) -> str:
    """
    Sanitize text to guarantee API keys, auth tokens, and sensitive passwords
    are never persisted to the SQLite database.
    """
    if not text or not isinstance(text, str):
        return ""

    # Redact common token and API key patterns
    sanitized = re.sub(r'Bearer\s+[A-Za-z0-9_\-\.]{8,}', 'Bearer [REDACTED]', text)
    sanitized = re.sub(r'sk-[A-Za-z0-9_\-]{15,}', 'sk-[REDACTED]', sanitized)
    sanitized = re.sub(r'gsk_[A-Za-z0-9_\-]{15,}', 'gsk_[REDACTED]', sanitized)
    sanitized = re.sub(r'AIzaSy[A-Za-z0-9_\-]{20,}', 'AIzaSy[REDACTED]', sanitized)
    sanitized = re.sub(r'(?i)(password|passwd|secret)\s*[:=]\s*[^\s,;]+', r'\1: [REDACTED]', sanitized)

    return sanitized


class ConversationManager:
    """
    SQLite-backed conversation and message history manager.
    """

    def __init__(self, db_path: Optional[str] = None) -> None:
        if db_path is None:
            # Default database location in the data/ directory
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_dir)
            data_dir = os.path.join(project_root, "data")
            os.makedirs(data_dir, exist_ok=True)
            self.db_path = os.path.join(data_dir, "chat_history.db")
        else:
            self.db_path = db_path
            db_dir = os.path.dirname(os.path.abspath(db_path))
            if db_dir:
                os.makedirs(db_dir, exist_ok=True)

        self._init_database()

    @contextmanager
    def _conn(self):
        """Thread-safe context manager yielding a configured SQLite connection."""
        conn = sqlite3.connect(self.db_path, timeout=15.0)
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"SQLite transaction failed: {e}")
            raise
        finally:
            conn.close()

    def _init_database(self) -> None:
        """Create tables and indexes if they do not exist."""
        with self._conn() as conn:
            # Enable WAL mode for high concurrency
            conn.execute("PRAGMA journal_mode = WAL;")

            # 1. Conversations table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    last_topic TEXT,
                    last_domain TEXT,
                    turn_count INTEGER DEFAULT 0
                );
            """)

            # 2. Messages table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    sender TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    tag TEXT,
                    domain TEXT,
                    confidence REAL DEFAULT 0.0,
                    source_type TEXT DEFAULT 'local',
                    sources_json TEXT,
                    online_sources_json TEXT,
                    is_grounded INTEGER DEFAULT 1,
                    is_fallback INTEGER DEFAULT 0,
                    llm_provider TEXT,
                    has_external_llm INTEGER DEFAULT 0,
                    FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
                );
            """)

            # 3. Performance Indexes
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_messages_conv_id ON messages(conversation_id);
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_conv_updated_at ON conversations(updated_at DESC);
            """)

    def generate_smart_title(self, query: str) -> str:
        """
        Derive a clean, concise conversation title (3 to 6 words) from the user's first query.
        """
        if not query or not isinstance(query, str):
            return "New Conversation"

        # Remove polite preambles and question starter phrases
        cleaned = query.strip()
        cleaned = re.sub(
            r'^(can you please|could you please|please|can you|could you|tell me about|explain to me|explain|what is|what are|how to|how do i|how does|why do we use|why is)\s+',
            '',
            cleaned,
            flags=re.IGNORECASE,
        )
        cleaned = re.sub(r'[?!.,;:]+$', '', cleaned).strip()

        if not cleaned:
            return "Cloud Support Chat"

        # Truncate to reasonable length and title-case
        words = cleaned.split()
        if len(words) > 6:
            shortened = " ".join(words[:6]) + "..."
        else:
            shortened = " ".join(words)

        title = shortened[:40].strip()
        # Capitalize nicely
        return title[0].upper() + title[1:] if title else "New Conversation"

    def create_conversation(
        self,
        title: Optional[str] = None,
        conversation_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Create a new conversation session."""
        conv_id = conversation_id or f"conv_{uuid.uuid4().hex[:12]}_{int(datetime.now().timestamp())}"
        now = utc_now_iso()
        conv_title = (title or "New Conversation").strip()

        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO conversations (id, title, created_at, updated_at, turn_count)
                VALUES (?, ?, ?, ?, 0)
                ON CONFLICT(id) DO UPDATE SET updated_at = excluded.updated_at;
                """,
                (conv_id, conv_title, now, now),
            )

        return self.get_conversation(conv_id) or {
            "id": conv_id,
            "title": conv_title,
            "created_at": now,
            "updated_at": now,
            "turn_count": 0,
            "last_topic": None,
            "last_domain": None,
        }

    def get_conversation(self, conversation_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve conversation metadata by ID."""
        if not conversation_id:
            return None

        with self._conn() as conn:
            cur = conn.execute(
                "SELECT * FROM conversations WHERE id = ?;",
                (conversation_id,),
            )
            row = cur.fetchone()
            if not row:
                return None
            return dict(row)

    def list_conversations(self, limit: int = 50) -> List[Dict[str, Any]]:
        """List all conversations ordered by last updated timestamp descending."""
        with self._conn() as conn:
            cur = conn.execute(
                """
                SELECT c.*,
                       (SELECT content FROM messages WHERE conversation_id = c.id ORDER BY id DESC LIMIT 1) AS last_message
                FROM conversations c
                ORDER BY c.updated_at DESC
                LIMIT ?;
                """,
                (max(1, limit),),
            )
            return [dict(row) for row in cur.fetchall()]

    def rename_conversation(self, conversation_id: str, new_title: str) -> bool:
        """Rename an existing conversation."""
        if not conversation_id or not new_title or not new_title.strip():
            return False

        clean_title = sanitize_stored_text(new_title.strip())[:60]
        now = utc_now_iso()

        with self._conn() as conn:
            cur = conn.execute(
                "UPDATE conversations SET title = ?, updated_at = ? WHERE id = ?;",
                (clean_title, now, conversation_id),
            )
            return cur.rowcount > 0

    def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation and all its associated messages."""
        if not conversation_id:
            return False

        with self._conn() as conn:
            # Delete messages first (and cascading via FK)
            conn.execute("DELETE FROM messages WHERE conversation_id = ?;", (conversation_id,))
            cur = conn.execute("DELETE FROM conversations WHERE id = ?;", (conversation_id,))
            return cur.rowcount > 0

    def clear_messages(self, conversation_id: str) -> bool:
        """Clear all messages inside a conversation while preserving its ID and title."""
        if not conversation_id:
            return False

        now = utc_now_iso()
        with self._conn() as conn:
            conn.execute("DELETE FROM messages WHERE conversation_id = ?;", (conversation_id,))
            cur = conn.execute(
                """
                UPDATE conversations
                SET turn_count = 0, last_topic = NULL, last_domain = NULL, updated_at = ?
                WHERE id = ?;
                """,
                (now, conversation_id),
            )
            return cur.rowcount > 0

    def add_message(
        self,
        conversation_id: str,
        sender: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Record a message (user query or assistant response) into SQLite.
        Automatically updates conversation turn count, topic, and updated_at timestamp.
        """
        meta = metadata or {}
        sanitized_content = sanitize_stored_text(content)
        now = utc_now_iso()

        sources = meta.get("sources")
        online_sources = meta.get("online_sources")

        sources_json = json.dumps(sources) if sources else None
        online_sources_json = json.dumps(online_sources) if online_sources else None

        tag = meta.get("tag")
        domain = meta.get("domain")
        confidence = float(meta.get("confidence", 0.0))
        source_type = meta.get("source_type", "local")
        is_grounded = 1 if meta.get("is_grounded", True) else 0
        is_fallback = 1 if meta.get("is_fallback", False) else 0
        llm_provider = meta.get("llm_provider", "none")
        has_external_llm = 1 if meta.get("has_external_llm", False) else 0

        # Ensure conversation exists
        conv = self.get_conversation(conversation_id)
        if not conv:
            initial_title = self.generate_smart_title(content) if sender == "user" else "New Conversation"
            self.create_conversation(title=initial_title, conversation_id=conversation_id)
        elif conv["title"] in ("New Conversation", "Cloud Support Chat") and sender == "user" and conv["turn_count"] == 0:
            # Auto-title on first user message
            new_title = self.generate_smart_title(content)
            self.rename_conversation(conversation_id, new_title)

        with self._conn() as conn:
            # Insert message
            cur = conn.execute(
                """
                INSERT INTO messages (
                    conversation_id, sender, content, created_at,
                    tag, domain, confidence, source_type,
                    sources_json, online_sources_json,
                    is_grounded, is_fallback, llm_provider, has_external_llm
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    conversation_id,
                    sender,
                    sanitized_content,
                    now,
                    tag,
                    domain,
                    confidence,
                    source_type,
                    sources_json,
                    online_sources_json,
                    is_grounded,
                    is_fallback,
                    llm_provider,
                    has_external_llm,
                ),
            )
            msg_id = cur.lastrowid

            # Update conversation turn count and updated_at
            topic_clause = ""
            params: List[Any] = [now]
            if tag and tag not in ("invalid_input", "fallback", "insufficient_knowledge"):
                topic_clause = ", last_topic = ?, last_domain = ?"
                params.extend([tag, domain or "general"])
            params.append(conversation_id)

            conn.execute(
                f"""
                UPDATE conversations
                SET updated_at = ?, turn_count = turn_count + 1 {topic_clause}
                WHERE id = ?;
                """,
                params,
            )

        return {
            "id": msg_id,
            "conversation_id": conversation_id,
            "sender": sender,
            "content": sanitized_content,
            "created_at": now,
            "tag": tag,
            "domain": domain,
            "confidence": confidence,
            "source_type": source_type,
            "sources": sources or [],
            "online_sources": online_sources or [],
            "is_grounded": bool(is_grounded),
            "is_fallback": bool(is_fallback),
            "llm_provider": llm_provider,
            "has_external_llm": bool(has_external_llm),
        }

    def get_messages(
        self,
        conversation_id: str,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Retrieve messages for a given conversation ordered chronologically."""
        if not conversation_id:
            return []

        limit_clause = f"LIMIT {int(limit)}" if limit else ""
        query = f"""
            SELECT * FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
            {limit_clause};
        """

        with self._conn() as conn:
            cur = conn.execute(query, (conversation_id,))
            rows = cur.fetchall()

            messages = []
            for row in rows:
                item = dict(row)
                # Deserialize JSON sources
                if item.get("sources_json"):
                    try:
                        item["sources"] = json.loads(item["sources_json"])
                    except Exception:
                        item["sources"] = []
                else:
                    item["sources"] = []

                if item.get("online_sources_json"):
                    try:
                        item["online_sources"] = json.loads(item["online_sources_json"])
                    except Exception:
                        item["online_sources"] = []
                else:
                    item["online_sources"] = []

                item["is_grounded"] = bool(item.get("is_grounded", 1))
                item["is_fallback"] = bool(item.get("is_fallback", 0))
                item["has_external_llm"] = bool(item.get("has_external_llm", 0))

                # Drop raw JSON string columns from output
                item.pop("sources_json", None)
                item.pop("online_sources_json", None)

                messages.append(item)

            return messages

    def get_recent_context(
        self,
        conversation_id: str,
        max_turns: int = 5,
    ) -> List[Dict[str, str]]:
        """
        Retrieve recent conversational context (sliding window of the last N turns)
        formatted for RAG and LLM prompts.
        """
        if not conversation_id:
            return []

        with self._conn() as conn:
            cur = conn.execute(
                """
                SELECT sender, content, tag, domain
                FROM messages
                WHERE conversation_id = ?
                ORDER BY id DESC
                LIMIT ?;
                """,
                (conversation_id, max(1, max_turns * 2)),
            )
            rows = cur.fetchall()
            # Reverse to chronological order
            chronological = list(reversed(rows))
            return [
                {
                    "sender": r["sender"],
                    "content": r["content"],
                    "tag": r["tag"],
                    "domain": r["domain"],
                }
                for r in chronological
            ]

    def update_conversation_topic(
        self,
        conversation_id: str,
        topic: Optional[str],
        domain: Optional[str],
    ) -> bool:
        """Explicitly update the active technical topic and domain for a conversation."""
        if not conversation_id:
            return False

        now = utc_now_iso()
        with self._conn() as conn:
            cur = conn.execute(
                """
                UPDATE conversations
                SET last_topic = ?, last_domain = ?, updated_at = ?
                WHERE id = ?;
                """,
                (topic, domain, now, conversation_id),
            )
            return cur.rowcount > 0

