#!/usr/bin/env python3
"""Validate public CSV/JSON datasets for schema, freshness, completeness, and duplicates.

Zero external dependencies. Exit 0 on PASS, 1 on FAIL. Run --self-test to verify.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import sys
import tempfile
from pathlib import Path
from typing import Any


def load_rows(path: Path) -> tuple[list[str], list[dict[str, Any]]]:
    suffix = path.suffix.lower()
    if suffix == ".json":
        raw = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(raw, dict) and "records" in raw and isinstance(raw["records"], list):
            rows = raw["records"]
        elif isinstance(raw, list):
            rows = raw
        else:
            raise ValueError("JSON dataset must be a list of objects or {'records': [...]}")
        fields: list[str] = []
        for r in rows:
            if isinstance(r, dict):
                for k in r.keys():
                    if k not in fields:
                        fields.append(str(k))
        return fields, [r for r in rows if isinstance(r, dict)]
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fields = list(reader.fieldnames or [])
        rows = [dict(r) for r in reader]
        return fields, rows


def parse_iso_date(val: Any) -> dt.date | None:
    if val is None:
        return None
    s = str(val).strip()
    if len(s) < 10:
        return None
    try:
        return dt.date.fromisoformat(s[:10])
    except ValueError:
        return None


def validate_dataset(
    path: Path,
    required_fields: list[str] | None = None,
    min_rows: int = 1,
    date_field: str | None = None,
    max_age_days: int | None = None,
    unique_field: str | None = None,
    today: dt.date | None = None,
) -> dict[str, Any]:
    fields, rows = load_rows(path)
    issues: list[str] = []
    req = [f for f in (required_fields or []) if f]
    missing_fields = [f for f in req if f not in fields]
    if missing_fields:
        issues.append(f"Missing required fields: {', '.join(missing_fields)}")
    if len(rows) < min_rows:
        issues.append(f"Row count {len(rows)} is below minimum {min_rows}")

    null_rates: dict[str, float] = {}
    for col in fields:
        blanks = sum(1 for r in rows if r.get(col) in (None, "", "null", "NULL"))
        null_rates[col] = round((blanks / len(rows)) * 100.0, 1) if rows else 0.0

    duplicate_count = 0
    if unique_field:
        if unique_field not in fields:
            issues.append(f"Unique field '{unique_field}' not found")
        else:
            seen: set[str] = set()
            for r in rows:
                v = str(r.get(unique_field, "")).strip()
                if v in seen:
                    duplicate_count += 1
                seen.add(v)
            if duplicate_count > 0:
                issues.append(f"Found {duplicate_count} duplicate values in '{unique_field}'")

    latest_date: dt.date | None = None
    age_days: int | None = None
    if date_field:
        if date_field not in fields:
            issues.append(f"Date field '{date_field}' not found")
        else:
            parsed = [d for d in (parse_iso_date(r.get(date_field)) for r in rows) if d is not None]
            if not parsed:
                issues.append(f"No valid ISO dates found in '{date_field}'")
            else:
                latest_date = max(parsed)
                ref_today = today or dt.date.today()
                age_days = (ref_today - latest_date).days
                if max_age_days is not None and age_days > max_age_days:
                    issues.append(f"Dataset is stale: latest {latest_date.isoformat()} is {age_days}d old (max {max_age_days}d)")

    return {
        "file": str(path),
        "status": "PASS" if not issues else "FAIL",
        "rows": len(rows),
        "columns": len(fields),
        "fields": fields,
        "latest_date": latest_date.isoformat() if latest_date else None,
        "age_days": age_days,
        "duplicates": duplicate_count,
        "null_rates_pct": null_rates,
        "issues": issues,
    }


def render_markdown(rep: dict[str, Any]) -> str:
    lines = [
        f"# Public Dataset Verification: `{rep['status']}`",
        f"- **File:** `{rep['file']}`",
        f"- **Rows / Columns:** {rep['rows']} rows, {rep['columns']} columns",
    ]
    if rep["latest_date"]:
        lines.append(f"- **Freshness:** latest `{rep['latest_date']}` ({rep['age_days']}d old)")
    if rep["issues"]:
        lines.append("\n## Issues")
        for i in rep["issues"]:
            lines.append(f"- {i}")
    else:
        lines.append("- **Issues:** None")
    return "\n".join(lines) + "\n"


def run_self_test() -> int:
    ref = dt.date(2026, 11, 27)
    with tempfile.TemporaryDirectory() as tmp:
        p_ok = Path(tmp) / "ok.csv"
        p_ok.write_text("id,updated_at,value\n1,2026-11-26,42\n2,2026-11-27,99\n", encoding="utf-8")
        r_ok = validate_dataset(
            p_ok,
            required_fields=["id", "updated_at", "value"],
            min_rows=2,
            date_field="updated_at",
            max_age_days=7,
            unique_field="id",
            today=ref,
        )
        assert r_ok["status"] == "PASS" and r_ok["age_days"] == 0, r_ok

        p_bad = Path(tmp) / "bad.json"
        p_bad.write_text(
            json.dumps([
                {"id": "a", "updated_at": "2026-01-01"},
                {"id": "a", "updated_at": "2026-01-02"},
            ]),
            encoding="utf-8",
        )
        r_bad = validate_dataset(
            p_bad,
            required_fields=["id", "value"],
            min_rows=2,
            date_field="updated_at",
            max_age_days=30,
            unique_field="id",
            today=ref,
        )
        assert r_bad["status"] == "FAIL" and len(r_bad["issues"]) == 3, r_bad
    print(json.dumps({"self_test": "PASS", "cases": 2}))
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Validate public CSV/JSON datasets for schema and freshness.")
    p.add_argument("file", nargs="?", type=Path, help="Path to CSV or JSON dataset")
    p.add_argument("--required-fields", default="", help="Comma-separated required column/key names")
    p.add_argument("--min-rows", type=int, default=1)
    p.add_argument("--date-field", help="Column/key containing ISO dates (YYYY-MM-DD)")
    p.add_argument("--max-age-days", type=int, help="Fail if latest date is older than N days")
    p.add_argument("--unique-field", help="Column/key that must have unique values")
    p.add_argument("--format", choices=["markdown", "json"], default="markdown")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return run_self_test()
    if not args.file:
        p.error("Provide a dataset file path or --self-test")

    req = [x.strip() for x in args.required_fields.split(",") if x.strip()]
    rep = validate_dataset(
        args.file,
        required_fields=req,
        min_rows=args.min_rows,
        date_field=args.date_field,
        max_age_days=args.max_age_days,
        unique_field=args.unique_field,
    )
    if args.format == "json":
        print(json.dumps(rep, indent=2))
    else:
        print(render_markdown(rep))
    return 0 if rep["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
