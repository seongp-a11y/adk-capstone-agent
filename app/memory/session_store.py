from __future__ import annotations

import asyncio
import json
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol


class PersistentSessionBackend(Protocol):
    def save_snapshot(self, session_id: str, summary: str, turns: list[str]) -> None: ...
    def load_snapshot(self, session_id: str) -> tuple[str, list[str]] | None: ...


class SQLiteSessionBackend:
    """Persistent session store backed by SQLite (synthetic/local dev)."""

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self._conn = sqlite3.connect(str(db_path), check_same_thread=False)
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                summary TEXT NOT NULL,
                turns_json TEXT NOT NULL
            )
            """
        )
        self._conn.commit()

    def save_snapshot(self, session_id: str, summary: str, turns: list[str]) -> None:
        self._conn.execute(
            """
            INSERT INTO sessions (session_id, summary, turns_json)
            VALUES (?, ?, ?)
            ON CONFLICT(session_id) DO UPDATE SET
                summary = excluded.summary,
                turns_json = excluded.turns_json
            """,
            (session_id, summary, json.dumps(turns, ensure_ascii=False)),
        )
        self._conn.commit()

    def load_snapshot(self, session_id: str) -> tuple[str, list[str]] | None:
        row = self._conn.execute(
            "SELECT summary, turns_json FROM sessions WHERE session_id = ?",
            (session_id,),
        ).fetchone()
        if not row:
            return None
        return str(row[0]), list(json.loads(str(row[1])))


@dataclass
class SessionMemory:
    session_id: str
    backend: PersistentSessionBackend | None = None
    turns: list[str] = field(default_factory=list)
    summary: str = ""

    def __post_init__(self) -> None:
        if self.backend is not None:
            loaded = self.backend.load_snapshot(self.session_id)
            if loaded is not None:
                self.summary, self.turns = loaded

    def append_turn(self, role: str, content: str) -> None:
        self.turns.append(f"{role}: {content}")
        if len(self.turns) > 6:
            self.compact_history()
        if self.backend is not None:
            self.backend.save_snapshot(self.session_id, self.summary, self.turns)

    def compact_history(self) -> None:
        older = self.turns[:-3]
        self.turns = self.turns[-3:]
        joined = " | ".join(older)
        self.summary = f"{self.summary} // {joined}".strip(" /")

    async def consolidate_memory_async(self, note: str) -> str:
        """Asynchronous memory consolidation hook (e.g., Memory Bank sync)."""
        await asyncio.sleep(0)
        self.summary = f"{self.summary} // [async_note] {note}".strip(" /")
        if self.backend is not None:
            self.backend.save_snapshot(self.session_id, self.summary, self.turns)
        return self.summary
