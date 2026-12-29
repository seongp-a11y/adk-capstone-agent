from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timezone
from typing import Any

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"\b(?:\+?\d{1,3}[-.\s]?)?(?:\d{2,4}[-.\s]?){2,4}\d{2,4}\b")


def scrub_pii(text: str) -> str:
    masked = _EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    return _PHONE_RE.sub("[REDACTED_PHONE]", masked)


class JsonLogger:
    def __init__(self, name: str = "capstone_agent") -> None:
        self._logger = logging.getLogger(name)
        if not self._logger.handlers:
            handler = logging.StreamHandler()
            self._logger.addHandler(handler)
        self._logger.setLevel(logging.INFO)

    def log_event(
        self,
        event: str,
        intent: str,
        outcome: str,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event": event,
            "intent": scrub_pii(intent),
            "outcome": scrub_pii(outcome),
            "metadata": metadata or {},
        }
        self._logger.info(json.dumps(payload, ensure_ascii=False))
