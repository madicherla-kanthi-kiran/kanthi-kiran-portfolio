"""Job application tracker CLI with UTF-8 JSON storage and status validation."""

from __future__ import annotations

import argparse
import json
import os
from typing import Sequence

DB = os.path.join(os.path.dirname(__file__), "applications.json")
VALID_STATUSES = {"applied", "screening", "interview", "offer", "rejected"}


def _resolve_db(db_path: str | os.PathLike[str] | None) -> str:
    return os.fspath(db_path) if db_path is not None else DB


def load(db_path: str | os.PathLike[str] | None = None) -> list[dict]:
    """Load job application records from JSON storage."""
    path = _resolve_db(db_path)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, list):
        raise ValueError("Applications storage must contain a JSON list")
    return data


def save(data: list[dict], db_path: str | os.PathLike[str] | None = None) -> None:
    """Persist job application records to UTF-8 JSON storage."""
    path = _resolve_db(db_path)
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)


def add(
    company: str,
    role: str,
    status: str = "applied",
    db_path: str | os.PathLike[str] | None = None,
) -> list[dict]:
    """Validate and record a job application."""
    if not isinstance(company, str) or not company.strip():
        raise ValueError("company must be a non-empty string")
    if not isinstance(role, str) or not role.strip():
        raise ValueError("role must be a non-empty string")
    if not isinstance(status, str) or status.strip().lower() not in VALID_STATUSES:
        raise ValueError(f"status must be one of {sorted(VALID_STATUSES)}")

    data = load(db_path=db_path)
    data.append(
        {
            "company": company.strip(),
            "role": role.strip(),
            "status": status.strip().lower(),
        }
    )
    save(data, db_path=db_path)
    return data


def stats(
    data: list[dict] | None = None,
    db_path: str | os.PathLike[str] | None = None,
) -> dict:
    """Compute application counts by status."""
    entries = load(db_path=db_path) if data is None else data
    out: dict[str, int] = {}
    for item in entries:
        st = item["status"]
        out[st] = out.get(st, 0) + 1
    return {"total": len(entries), "by_status": out}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Job application tracker")
    parser.add_argument("--db", default=None, help="Optional JSON database path")
    sub = parser.add_subparsers(dest="cmd")
    add_p = sub.add_parser("add")
    add_p.add_argument("company")
    add_p.add_argument("role")
    add_p.add_argument("--status", default="applied")
    sub.add_parser("stats")
    args = parser.parse_args(argv)

    if args.cmd == "add":
        result = stats(add(args.company, args.role, status=args.status, db_path=args.db))
    else:
        result = stats(db_path=args.db)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
