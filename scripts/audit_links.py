"""Audit links in this repository.

Checks, without any network access:
- relative Markdown links point at files that exist;
- every github.com link uses the current account name;
- no README carries a wall of badges.

Exits non-zero and prints one line per problem when a check fails.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GITHUB_USER = "madicherla-kanthi-kiran"
SKIP_DIRS = {"__pycache__", ".pytest_cache", ".git"}
TEXT_SUFFIXES = {".md", ".html", ".py", ".yml", ".yaml", ".txt", ".xml", ".json"}

MD_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
GITHUB_LINK = re.compile(r"github\.com/([A-Za-z0-9_.-]+)")
BADGE = re.compile(r"img\.shields\.io/badge/")


def iter_text_files() -> list[Path]:
    return [
        path
        for path in sorted(ROOT.rglob("*"))
        if path.is_file()
        and path.suffix in TEXT_SUFFIXES
        and not SKIP_DIRS.intersection(path.parts)
    ]


def main() -> int:
    problems: list[str] = []
    for path in iter_text_files():
        text = path.read_text(encoding="utf-8", errors="ignore")
        rel = path.relative_to(ROOT)

        for user in GITHUB_LINK.findall(text):
            if user != GITHUB_USER:
                problems.append(f"{rel}: github.com link for '{user}', expected '{GITHUB_USER}'")

        if path.name == "README.md" and len(BADGE.findall(text)) > 6:
            problems.append(f"{rel}: more than six badges")

        if path.suffix == ".md":
            for target in MD_LINK.findall(text):
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                local = target.split("#", 1)[0]
                if local and not (path.parent / local).exists():
                    problems.append(f"{rel}: broken local link '{target}'")

    if problems:
        print("\n".join(problems))
        return 1
    print("Link audit passed: local links resolve, GitHub links current, no badge walls.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
