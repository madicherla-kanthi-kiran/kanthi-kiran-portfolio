"""Study planner: split topics across days with validation and revision slots."""

from __future__ import annotations

import argparse
import json
from typing import Sequence


def plan(topics: Sequence[str], days: int) -> dict[str, list[str]]:
    """Distribute study topics evenly across days, appending a revision slot to each day."""
    if isinstance(days, bool) or not isinstance(days, int) or days < 1:
        raise ValueError("days must be an integer >= 1")
    if isinstance(topics, (str, bytes)):
        raise TypeError("topics must be a sequence of topic strings")

    cleaned_topics = [str(t).strip() for t in topics if str(t).strip()]
    schedule: dict[str, list[str]] = {f"Day {i + 1}": [] for i in range(days)}
    for i, topic in enumerate(cleaned_topics):
        schedule[f"Day {i % days + 1}"].append(topic)
    for day in schedule:
        schedule[day].append("Revision + practice questions")
    return schedule


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Study schedule planner")
    parser.add_argument("topics", nargs="*")
    parser.add_argument("--days", type=int, default=7)
    args = parser.parse_args(argv)
    print(json.dumps(plan(args.topics, args.days), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
