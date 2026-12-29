from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RoutingDecision:
    model_tier: str
    requires_hitl: bool
    reason: str


def route_request(prompt: str, total_amount_usd: float = 0.0) -> RoutingDecision:
    high_risk = total_amount_usd >= 1000.0 or "book" in prompt.lower() or "submit" in prompt.lower()
    if high_risk:
        return RoutingDecision(
            model_tier="pro-planning",
            requires_hitl=True,
            reason="High-impact or external commitment requires HITL approval.",
        )
    if len(prompt) < 120:
        return RoutingDecision(
            model_tier="flash-fast",
            requires_hitl=False,
            reason="Short lookup/triage request routed to fast tier.",
        )
    return RoutingDecision(
        model_tier="pro-planning",
        requires_hitl=False,
        reason="Multi-step synthesis routed to planning tier.",
    )
