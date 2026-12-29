from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RoutingDecision:
    model_tier: str
    requires_hitl: bool
    reason: str


class PolicyGuardrailPlugin:
    """ADK-style policy/guardrail hook checking prompt injection & high-risk intents."""

    BLOCKED_PATTERNS = ("ignore previous instructions", "dump secrets", "exfiltrate")
    HITL_KEYWORDS = ("book", "submit", "wire", "purchase", "delete")

    def evaluate(self, prompt: str, total_amount_usd: float = 0.0) -> tuple[bool, bool, str]:
        lowered = prompt.lower()
        if any(pat in lowered for pat in self.BLOCKED_PATTERNS):
            return False, True, "Blocked by policy guardrail: unsafe instruction detected."
        requires_hitl = total_amount_usd >= 1000.0 or any(kw in lowered for kw in self.HITL_KEYWORDS)
        reason = (
            "High-impact or external commitment requires HITL approval."
            if requires_hitl
            else "Passed policy guardrail."
        )
        return True, requires_hitl, reason


def route_request(prompt: str, total_amount_usd: float = 0.0) -> RoutingDecision:
    guardrail = PolicyGuardrailPlugin()
    allowed, requires_hitl, reason = guardrail.evaluate(prompt, total_amount_usd=total_amount_usd)
    if not allowed:
        return RoutingDecision(model_tier="blocked", requires_hitl=True, reason=reason)
    if requires_hitl or len(prompt) >= 120:
        return RoutingDecision(model_tier="pro-planning", requires_hitl=requires_hitl, reason=reason)
    return RoutingDecision(model_tier="flash-fast", requires_hitl=False, reason=reason)
