from __future__ import annotations

import json
from pathlib import Path

from app.agent import CoordinatorAgent


def run_golden_eval(dataset_path: Path | None = None) -> tuple[int, int]:
    path = dataset_path or Path(__file__).with_name("golden_dataset.jsonl")
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    agent = CoordinatorAgent(session_id="golden-eval")
    passed = 0
    for idx, case in enumerate(cases):
        res = agent.handle_turn(
            user_message=case["prompt"],
            destination=case["destination"],
            days=int(case["days"]),
        )
        if res["status"] == case["expected_status"]:
            passed += 1
        else:
            raise AssertionError(f"Case {idx} failed: got {res['status']}, expected {case['expected_status']}")
    return passed, len(cases)


if __name__ == "__main__":
    passed, total = run_golden_eval()
    print(f"Golden eval passed: {passed}/{total}")
