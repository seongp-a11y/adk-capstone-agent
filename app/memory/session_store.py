from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SessionMemory:
    session_id: str
    turns: list[str] = field(default_factory=list)
    summary: str = ""

    def append_turn(self, role: str, content: str) -> None:
        self.turns.append(f"{role}: {content}")
        if len(self.turns) > 6:
            self.compact_history()

    def compact_history(self) -> None:
        older = self.turns[:-3]
        self.turns = self.turns[-3:]
        joined = " | ".join(older)
        self.summary = f"{self.summary} // {joined}".strip(" /")
