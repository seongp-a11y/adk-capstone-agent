from __future__ import annotations

import asyncio
from typing import Any

from app.memory.session_store import PersistentSessionBackend, SessionMemory
from app.observability.telemetry import JsonLogger, trace_span
from app.prompts import SYSTEM_INSTRUCTION
from app.routing import RoutingDecision, route_request
from app.tools.itinerary_tools import estimate_trip_budget


class BudgetSubAgent:
    def run(self, destination: str, days: int, daily_cap_usd: float = 250.0) -> dict[str, Any]:
        with trace_span("subagent.budget", {"destination": destination, "days": days}):
            return estimate_trip_budget(
                destination=destination,
                days=days,
                daily_cap_usd=daily_cap_usd,
            )


class PolicySubAgent:
    def route(self, prompt: str, total_amount_usd: float) -> RoutingDecision:
        with trace_span("subagent.policy", {"amount_usd": total_amount_usd}):
            return route_request(prompt=prompt, total_amount_usd=total_amount_usd)


class CoordinatorAgent:
    """Multi-agent coordinator delegating budget, policy/HITL, memory, and telemetry."""

    def __init__(
        self,
        session_id: str = "demo-session",
        backend: PersistentSessionBackend | None = None,
    ) -> None:
        self.system_instruction = SYSTEM_INSTRUCTION
        self.memory = SessionMemory(session_id=session_id, backend=backend)
        self.logger = JsonLogger()
        self.budget_agent = BudgetSubAgent()
        self.policy_agent = PolicySubAgent()

    def handle_turn(
        self,
        user_message: str,
        destination: str = "Seoul",
        days: int = 2,
        daily_cap_usd: float = 250.0,
    ) -> dict[str, Any]:
        with trace_span("coordinator.handle_turn", {"session_id": self.memory.session_id}):
            budget = self.budget_agent.run(destination, days, daily_cap_usd)
            total = float(budget.get("estimated_total_usd", 0.0))
            decision = self.policy_agent.route(user_message, total_amount_usd=total)

            self.memory.append_turn("user", user_message)

            if decision.model_tier == "blocked":
                response = decision.reason
                status = "blocked"
            elif decision.requires_hitl:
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

    async def handle_turn_and_consolidate(
        self,
        user_message: str,
        destination: str = "Seoul",
        days: int = 2,
    ) -> dict[str, Any]:
        result = self.handle_turn(user_message=user_message, destination=destination, days=days)
        await self.memory.consolidate_memory_async(f"{destination}:{result['status']}")
        return result


# Backward-compatible alias for existing callers/tests
CapstoneCoordinatorAgent = CoordinatorAgent
