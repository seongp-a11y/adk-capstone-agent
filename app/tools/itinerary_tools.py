from __future__ import annotations

from typing import Any


def estimate_trip_budget(destination: str, days: int, daily_cap_usd: float = 250.0) -> dict[str, Any]:
    """Estimate a synthetic trip budget and validate against a daily spending cap.

    Args:
        destination: Synthetic destination city name.
        days: Number of travel days (must be >= 1).
        daily_cap_usd: Maximum allowed daily budget in USD.

    Returns:
        Structured budget breakdown or guided recovery instructions on invalid input.
    """
    if days < 1:
        return {
            "status": "error",
            "error_code": "INVALID_DAYS",
            "recovery_hint": "Retry with days >= 1 (e.g., days=3).",
        }

    estimated_total = round(days * min(daily_cap_usd, 220.0), 2)
    return {
        "status": "ok",
        "destination": destination,
        "days": days,
        "estimated_total_usd": estimated_total,
        "within_policy": estimated_total <= days * daily_cap_usd,
    }
