from __future__ import annotations

import argparse
import json

from app.agent import CoordinatorAgent


def main() -> None:
    parser = argparse.ArgumentParser(description="ADK Capstone Agent CLI")
    parser.add_argument("prompt", help="User request for the coordinator agent")
    parser.add_argument("--destination", default="Seoul", help="Target destination")
    parser.add_argument("--days", type=int, default=2, help="Trip length in days")
    parser.add_argument("--session-id", default="cli-session", help="Session identifier")
    args = parser.parse_args()

    agent = CoordinatorAgent(session_id=args.session_id)
    result = agent.handle_turn(
        user_message=args.prompt,
        destination=args.destination,
        days=args.days,
    )
    print(json.dumps({"status": result["status"], "response": result["response"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
