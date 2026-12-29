from __future__ import annotations

import json
import logging
import re
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Iterator

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"\b(?:\+?\d{1,3}[-.\s]?)?(?:\d{2,4}[-.\s]?){2,4}\d{2,4}\b")

try:
    from opentelemetry import trace as _otel_trace  # type: ignore

    _TRACER = _otel_trace.get_tracer("adk-capstone-agent")
except Exception:  # pragma: no cover - optional dependency fallback
    _TRACER = None


def scrub_pii(text: str) -> str:
    masked = _EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    return _PHONE_RE.sub("[REDACTED_PHONE]", masked)


@contextmanager
def trace_span(name: str, attributes: dict[str, Any] | None = None) -> Iterator[dict[str, Any]]:
    span_attrs = {k: scrub_pii(str(v)) for k, v in (attributes or {}).items()}
    if _TRACER is not None:
        with _TRACER.start_as_current_span(name) as span:
            for k, v in span_attrs.items():
                span.set_attribute(k, v)
            yield span_attrs
            return
    yield span_attrs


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
        safe_meta = {k: (scrub_pii(v) if isinstance(v, str) else v) for k, v in (metadata or {}).items()}
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event": event,
            "intent": scrub_pii(intent),
            "outcome": scrub_pii(outcome),
            "metadata": safe_meta,
        }
        self._logger.info(json.dumps(payload, ensure_ascii=False))
