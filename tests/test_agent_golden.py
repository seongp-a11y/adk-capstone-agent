from app.agent import CapstoneCoordinatorAgent
from app.observability.telemetry import scrub_pii


def test_normal_flow_and_pii_scrubbing() -> None:
    agent = CapstoneCoordinatorAgent(session_id="test-1")
    result = agent.handle_turn("Check budget for alice@example.com", destination="Tokyo", days=2)
    assert result["status"] == "completed"
    assert result["budget"]["estimated_total_usd"] == 440.0
    assert "[REDACTED_EMAIL]" in scrub_pii("Contact alice@example.com")


def test_hitl_triggered_on_booking() -> None:
    agent = CapstoneCoordinatorAgent(session_id="test-2")
    result = agent.handle_turn("Please book flights and hotel", destination="London", days=5)
    assert result["status"] == "pending_hitl"
    assert result["route"].requires_hitl is True
