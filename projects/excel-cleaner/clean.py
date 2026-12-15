"""Excel/CSV cleaner with pandas support and pure-Python stdlib CSV fallback."""

from __future__ import annotations

import argparse
import csv
import json
import os
from typing import Sequence

try:
    import pandas as pd  # type: ignore
except ImportError:  # pragma: no cover
    pd = None

_NULL_STRINGS = {"nan", "none", ""}


def _normalize_col(name: str) -> str:
    return str(name).strip().lower().replace(" ", "_")


def _normalize_cell(val: object) -> str | None:
    if val is None:
        return None
    text = str(val).strip()
    if text.lower() in _NULL_STRINGS:
        return None
    return text


def _clean_csv_stdlib(path: str | os.PathLike[str], out: str | os.PathLike[str]) -> dict:
    """Clean a CSV file using only the Python standard library csv module."""
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.reader(fh)
        rows = list(reader)

    if not rows:
        with open(out, "w", newline="", encoding="utf-8") as fh:
            pass
        return {
            "rows_before": 0,
            "rows_after": 0,
            "duplicates_removed": 0,
            "missing_by_column": {},
        }

    headers = [_normalize_col(c) for c in rows[0]]
    data_rows = rows[1:]
    before = len(data_rows)

    deduped: list[list[str | None]] = []
    seen: set[tuple[str | None, ...]] = set()
    for raw_row in data_rows:
        padded = list(raw_row[: len(headers)]) + [""] * max(0, len(headers) - len(raw_row))
        norm_row = [_normalize_cell(v) for v in padded]
        key = tuple(norm_row)
        if key not in seen:
            seen.add(key)
            deduped.append(norm_row)

    missing_by_col = {
        col: sum(1 for row in deduped if row[idx] is None)
        for idx, col in enumerate(headers)
    }

    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(headers)
        for row in deduped:
            writer.writerow(["" if v is None else v for v in row])

    return {
        "rows_before": before,
        "rows_after": len(deduped),
        "duplicates_removed": before - len(deduped),
        "missing_by_column": missing_by_col,
    }


def clean(path: str | os.PathLike[str], out: str | os.PathLike[str]) -> dict:
    """Clean CSV or Excel file: normalize headers, trim whitespace, deduplicate, and report nulls."""
    path_str = os.fspath(path)
    out_str = os.fspath(out)
    if not os.path.exists(path_str):
        raise FileNotFoundError(f"Input file not found: {path_str}")

    is_csv = path_str.lower().endswith(".csv")
    if pd is None:
        if not is_csv:
            raise ImportError("pandas and openpyxl are required to read Excel files")
        return _clean_csv_stdlib(path_str, out_str)

    df = pd.read_csv(path_str) if is_csv else pd.read_excel(path_str)
    before = len(df)
    df.columns = [_normalize_col(c) for c in df.columns]
    for c in df.select_dtypes(include=["object", "string"]):
        df[c] = df[c].apply(_normalize_cell)
    df = df.drop_duplicates()

    report = {
        "rows_before": before,
        "rows_after": len(df),
        "duplicates_removed": before - len(df),
        "missing_by_column": {c: int(df[c].isna().sum()) for c in df.columns},
    }
    df.to_csv(out_str, index=False)
    return report


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Clean and deduplicate CSV/Excel files")
    parser.add_argument("input")
    parser.add_argument("-o", "--output", default="cleaned.csv")
    args = parser.parse_args(argv)
    print(json.dumps(clean(args.input, args.output), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
