"""Personal expense tracker with context-managed UTF-8 storage and input validation."""

from __future__ import annotations

import argparse
import json
import math
import os
from collections import defaultdict
from typing import Sequence

DB = os.path.join(os.path.dirname(__file__), "expenses.json")


def _resolve_db(db_path: str | os.PathLike[str] | None) -> str:
    return os.fspath(db_path) if db_path is not None else DB


def load(db_path: str | os.PathLike[str] | None = None) -> list[dict]:
    """Load persisted expense entries from JSON storage."""
    path = _resolve_db(db_path)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, list):
        raise ValueError("Expense storage must contain a JSON list")
    return data


def save(data: list[dict], db_path: str | os.PathLike[str] | None = None) -> None:
    """Persist expense entries to UTF-8 JSON storage."""
    path = _resolve_db(db_path)
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)


def add(
    amount: float,
    category: str,
    note: str = "",
    db_path: str | os.PathLike[str] | None = None,
) -> list[dict]:
    """Validate and append a new expense entry."""
    if isinstance(amount, bool) or not isinstance(amount, (int, float)) or not math.isfinite(amount) or amount <= 0:
        raise ValueError("amount must be a finite positive number")
    if not isinstance(category, str) or not category.strip():
        raise ValueError("category must be a non-empty string")
    if not isinstance(note, str):
        raise TypeError("note must be a string")

    data = load(db_path=db_path)
    data.append({"amount": float(amount), "category": category.strip(), "note": note.strip()})
    save(data, db_path=db_path)
    return data


def summary(
    data: list[dict] | None = None,
    db_path: str | os.PathLike[str] | None = None,
) -> dict:
    """Compute total spend, per-category totals, and entry count."""
    entries = load(db_path=db_path) if data is None else data
    by_cat: defaultdict[str, float] = defaultdict(float)
    for entry in entries:
        by_cat[entry["category"]] += float(entry["amount"])
    return {
        "total": round(sum(by_cat.values()), 2),
        "by_category": {k: round(v, 2) for k, v in by_cat.items()},
        "entries": len(entries),
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Personal expense tracker")
    parser.add_argument("--db", default=None, help="Optional JSON database path")
    sub = parser.add_subparsers(dest="cmd")
    add_p = sub.add_parser("add")
    add_p.add_argument("amount", type=float)
    add_p.add_argument("category")
    add_p.add_argument("--note", default="")
    sub.add_parser("summary")
    args = parser.parse_args(argv)

    if args.cmd == "add":
        result = summary(add(args.amount, args.category, note=args.note, db_path=args.db))
    else:
        result = summary(db_path=args.db)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
