from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import aiosqlite


@dataclass
class StoredMessage:
    chat_id: int
    message_id: int
    from_user_id: int | None
    from_name: str
    chat_title: str
    content_type: str
    text: str | None
    caption: str | None
    file_id: str | None
    raw: dict[str, Any]
    created_at: str


class Database:
    def __init__(self, path: str) -> None:
        self.path = path
        self._conn: aiosqlite.Connection | None = None

    async def connect(self) -> None:
        self._conn = await aiosqlite.connect(self.path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.execute("PRAGMA journal_mode=WAL;")
        await self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS chat_subscriptions (
                owner_user_id INTEGER NOT NULL,
                chat_id INTEGER NOT NULL,
                chat_title TEXT NOT NULL,
                created_at TEXT NOT NULL,
                PRIMARY KEY (owner_user_id, chat_id)
            )
            """
        )
        await self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS business_connections (
                business_connection_id TEXT PRIMARY KEY,
                owner_user_id INTEGER NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        await self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS user_settings (
                user_id INTEGER PRIMARY KEY,
                language TEXT NOT NULL DEFAULT 'ru',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        await self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                chat_id INTEGER NOT NULL,
                message_id INTEGER NOT NULL,
                from_user_id INTEGER,
                from_name TEXT NOT NULL,
                chat_title TEXT NOT NULL,
                content_type TEXT NOT NULL,
                text TEXT,
                caption TEXT,
                file_id TEXT,
                raw_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                PRIMARY KEY (chat_id, message_id)
            )
            """
        )
        await self._conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_messages_chat_created
            ON messages(chat_id, created_at DESC)
            """
        )
        await self._conn.commit()

    async def close(self) -> None:
        if self._conn:
            await self._conn.close()
            self._conn = None

    @property
    def conn(self) -> aiosqlite.Connection:
        if not self._conn:
            raise RuntimeError("Database is not connected")
        return self._conn

    async def ensure_user(self, user_id: int, language: str = "ru") -> None:
        now = datetime.now(timezone.utc).isoformat()
        await self.conn.execute(
            """
            INSERT INTO user_settings (user_id, language, created_at, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO NOTHING
            """,
            (user_id, language, now, now),
        )
        await self.conn.commit()

    async def set_language(self, user_id: int, language: str) -> None:
        now = datetime.now(timezone.utc).isoformat()
        await self.conn.execute(
            """
            INSERT INTO user_settings (user_id, language, created_at, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET language=excluded.language, updated_at=excluded.updated_at
            """,
            (user_id, language, now, now),
        )
        await self.conn.commit()

    async def get_language(self, user_id: int) -> str:
        cur = await self.conn.execute("SELECT language FROM user_settings WHERE user_id=?", (user_id,))
        row = await cur.fetchone()
        return str(row["language"]) if row and row["language"] else "ru"

    async def add_subscription(self, owner_user_id: int, chat_id: int, chat_title: str) -> None:
        await self.conn.execute(
            """
            INSERT INTO chat_subscriptions (owner_user_id, chat_id, chat_title, created_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(owner_user_id, chat_id)
            DO UPDATE SET chat_title=excluded.chat_title
            """,
            (owner_user_id, chat_id, chat_title, datetime.now(timezone.utc).isoformat()),
        )
        await self.conn.commit()

    async def remove_subscription(self, owner_user_id: int, chat_id: int) -> bool:
        cur = await self.conn.execute(
            "DELETE FROM chat_subscriptions WHERE owner_user_id=? AND chat_id=?",
            (owner_user_id, chat_id),
        )
        await self.conn.commit()
        return cur.rowcount > 0

    async def list_subscriptions(self, owner_user_id: int) -> list[aiosqlite.Row]:
        cur = await self.conn.execute(
            """
            SELECT owner_user_id, chat_id, chat_title, created_at
            FROM chat_subscriptions
            WHERE owner_user_id=?
            ORDER BY created_at DESC
            """,
            (owner_user_id,),
        )
        return list(await cur.fetchall())

    async def get_subscription_owners(self, chat_id: int) -> list[int]:
        cur = await self.conn.execute(
            "SELECT owner_user_id FROM chat_subscriptions WHERE chat_id=?",
            (chat_id,),
        )
        rows = await cur.fetchall()
        return [int(r["owner_user_id"]) for r in rows]

    async def upsert_business_connection(self, business_connection_id: str, owner_user_id: int) -> None:
        await self.conn.execute(
            """
            INSERT INTO business_connections (business_connection_id, owner_user_id, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(business_connection_id)
            DO UPDATE SET owner_user_id=excluded.owner_user_id, updated_at=excluded.updated_at
            """,
            (business_connection_id, owner_user_id, datetime.now(timezone.utc).isoformat()),
        )
        await self.conn.commit()

    async def get_business_owner(self, business_connection_id: str) -> int | None:
        cur = await self.conn.execute(
            "SELECT owner_user_id FROM business_connections WHERE business_connection_id=?",
            (business_connection_id,),
        )
        row = await cur.fetchone()
        return int(row["owner_user_id"]) if row else None

    async def count_business_connections(self, owner_user_id: int) -> int:
        cur = await self.conn.execute(
            "SELECT COUNT(*) AS c FROM business_connections WHERE owner_user_id=?",
            (owner_user_id,),
        )
        row = await cur.fetchone()
        return int(row["c"]) if row else 0

    async def save_message(self, msg: StoredMessage) -> None:
        await self.conn.execute(
            """
            INSERT INTO messages (
                chat_id, message_id, from_user_id, from_name, chat_title,
                content_type, text, caption, file_id, raw_json, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(chat_id, message_id)
            DO UPDATE SET
                from_user_id=excluded.from_user_id,
                from_name=excluded.from_name,
                chat_title=excluded.chat_title,
                content_type=excluded.content_type,
                text=excluded.text,
                caption=excluded.caption,
                file_id=excluded.file_id,
                raw_json=excluded.raw_json,
                created_at=excluded.created_at
            """,
            (
                msg.chat_id,
                msg.message_id,
                msg.from_user_id,
                msg.from_name,
                msg.chat_title,
                msg.content_type,
                msg.text,
                msg.caption,
                msg.file_id,
                json.dumps(msg.raw, ensure_ascii=False),
                msg.created_at,
            ),
        )
        await self.conn.commit()

    async def get_message(self, chat_id: int, message_id: int) -> aiosqlite.Row | None:
        cur = await self.conn.execute(
            """
            SELECT * FROM messages
            WHERE chat_id=? AND message_id=?
            """,
            (chat_id, message_id),
        )
        return await cur.fetchone()

    async def delete_message_record(self, chat_id: int, message_id: int) -> None:
        await self.conn.execute(
            "DELETE FROM messages WHERE chat_id=? AND message_id=?",
            (chat_id, message_id),
        )
        await self.conn.commit()

    async def count_cached_messages(self) -> int:
        cur = await self.conn.execute("SELECT COUNT(*) AS c FROM messages")
        row = await cur.fetchone()
        return int(row["c"]) if row else 0
