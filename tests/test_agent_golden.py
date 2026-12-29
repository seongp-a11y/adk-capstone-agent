import asyncio

from app.agent import CapstoneCoordinatorAgent, CoordinatorAgent
from app.memory.session_store import SQLiteSessionBackend
from app.observability.telemetry import scrub_pii
from tests.eval_golden import run_golden_eval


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


def test_sqlite_persistence_and_async_memory() -> None:
    backend = SQLiteSessionBackend(":memory:")
    agent = CoordinatorAgent(session_id="persist-1", backend=backend)
    res = asyncio.run(agent.handle_turn_and_consolidate("Plan 2 day trip", destination="Osaka", days=2))
    assert res["status"] == "completed"
    assert "[async_note]" in agent.memory.summary
    loaded = backend.load_snapshot("persist-1")
    assert loaded is not None


def test_schema_validation_recovery_hint() -> None:
    agent = CoordinatorAgent(session_id="bad-input")
    res = agent.handle_turn("Check trip", destination="", days=0)
    assert res["budget"]["status"] == "error"
    assert "recovery_hint" in res["budget"]


def test_golden_dataset_harness() -> None:
    passed, total = run_golden_eval()
    assert passed == total and total == 3
