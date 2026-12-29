from __future__ import annotations

from typing import Any

from app.memory.session_store import SessionMemory
from app.observability.telemetry import JsonLogger
from app.routing import route_request
from app.tools.itinerary_tools import estimate_trip_budget


class CapstoneCoordinatorAgent:
    """Synthetic coordinator showcasing routing, HITL gating, tools, memory, and logging."""

    def __init__(self, session_id: str = "demo-session") -> None:
        self.memory = SessionMemory(session_id=session_id)
        self.logger = JsonLogger()

    def handle_turn(self, user_message: str, destination: str = "Seoul", days: int = 2) -> dict[str, Any]:
        budget = estimate_trip_budget(destination=destination, days=days)
        total = float(budget.get("estimated_total_usd", 0.0))
        decision = route_request(user_message, total_amount_usd=total)

        self.memory.append_turn("user", user_message)

        if decision.requires_hitl:
            response = f"Approval required before proceeding ({decision.reason})"
            status = "pending_hitl"
        else:
            response = f"Prepared {days}-day synthetic plan for {destination} (est. ${total})."
            status = "completed"

        self.memory.append_turn("assistant", response)
        self.logger.log_event(
            event="agent_turn",
            intent=user_message,
            outcome=f"{status}:{response}",
            metadata={"model_tier": decision.model_tier, "session_id": self.memory.session_id},
        )
        return {
            "status": status,
            "route": decision,
            "budget": budget,
            "response": response,
        }
