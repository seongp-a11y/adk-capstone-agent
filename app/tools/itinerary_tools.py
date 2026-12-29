from __future__ import annotations

from typing import Any

try:
    from pydantic import BaseModel, Field, ValidationError

    class BudgetRequestSchema(BaseModel):
        destination: str = Field(..., min_length=1, description="Synthetic destination city")
        days: int = Field(..., ge=1, le=30, description="Trip length in days")
        daily_cap_usd: float = Field(250.0, gt=0, le=5000.0, description="Daily budget ceiling in USD")

    class BudgetResponseSchema(BaseModel):
        status: str
        destination: str
        days: int
        estimated_total_usd: float
        within_policy: bool

    _PYDANTIC_AVAILABLE = True
except Exception:  # pragma: no cover - fallback when pydantic is absent
    _PYDANTIC_AVAILABLE = False


def estimate_trip_budget(
    destination: str,
    days: int,
    daily_cap_usd: float = 250.0,
) -> dict[str, Any]:
    """Estimate a synthetic trip budget and validate against a daily spending cap.

    Args:
        destination: Synthetic destination city name.
        days: Number of travel days (must be between 1 and 30).
        daily_cap_usd: Maximum allowed daily budget in USD.

    Returns:
        Structured budget breakdown or guided recovery instructions on invalid input.
    """
    if _PYDANTIC_AVAILABLE:
        try:
            req = BudgetRequestSchema(
                destination=destination,
                days=days,
                daily_cap_usd=daily_cap_usd,
            )
        except ValidationError as exc:
            return {
                "status": "error",
                "error_code": "SCHEMA_VALIDATION_FAILED",
                "details": exc.errors(),
                "recovery_hint": "Provide non-empty destination, days in [1, 30], and daily_cap_usd > 0.",
            }
        estimated_total = round(req.days * min(req.daily_cap_usd, 220.0), 2)
        resp = BudgetResponseSchema(
            status="ok",
            destination=req.destination,
            days=req.days,
            estimated_total_usd=estimated_total,
            within_policy=estimated_total <= req.days * req.daily_cap_usd,
        )
        return resp.model_dump()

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
