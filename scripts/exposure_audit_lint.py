#!/usr/bin/env python3
"""Validate permission-first self-exposure and data-broker opt-out trackers."""

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

VALID_CATEGORIES = {
    "DATA_BROKER",
    "SOCIAL_HANDLE",
    "SEARCH_RESULT",
    "BREACH_META",
    "CODE_REPO",
    "OTHER",
}
VALID_STATUSES = {
    "EXPOSED",
    "OPT_OUT_SUBMITTED",
    "VERIFIED_REMOVED",
    "KEEP_PUBLIC",
}
REQUIRED_COLS = ["surface", "category", "status", "evidence_date", "owner_approved"]

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
PHONE_RE = re.compile(r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_markdown_table(text: str) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    headers: list[str] | None = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line.startswith("|") or not line.endswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if all(re.fullmatch(r":?-+:?", c) for c in cells if c):
            continue
        lowered = [c.lower().replace(" ", "_") for c in cells]
        if headers is None and set(REQUIRED_COLS).issubset(set(lowered)):
            headers = lowered
            continue
        if headers is not None and len(cells) == len(headers):
            rows.append(dict(zip(headers, cells)))
    return rows


def audit_tracker(
    text: str,
    today: dt.date | None = None,
    recheck_days: int = 30,
) -> tuple[list[str], list[str], int]:
    errors: list[str] = []
    warnings: list[str] = []
    today = today or dt.date.today()

    rows = parse_markdown_table(text)
    if not rows:
        errors.append("No valid exposure tracker table found with required columns.")
        return errors, warnings, 0

    seen_surfaces: set[str] = set()
    for idx, row in enumerate(rows, start=1):
        joined = " ".join(row.values())
        if EMAIL_RE.search(joined):
            errors.append(f"Row {idx}: raw email detected; use a redacted slug.")
        if SSN_RE.search(joined):
            errors.append(f"Row {idx}: SSN-like pattern detected; never store raw IDs.")
        if PHONE_RE.search(joined):
            errors.append(f"Row {idx}: raw phone number detected; use a redacted slug.")

        surface = row["surface"].strip("` ")
        if not surface:
            errors.append(f"Row {idx}: empty surface identifier.")
        elif surface.lower() in seen_surfaces:
            errors.append(f"Row {idx}: duplicate surface '{surface}'.")
        else:
            seen_surfaces.add(surface.lower())

        cat = row["category"].upper()
        if cat not in VALID_CATEGORIES:
            errors.append(f"Row {idx}: invalid category '{row['category']}'.")

        status = row["status"].upper()
        if status not in VALID_STATUSES:
            errors.append(f"Row {idx}: invalid status '{row['status']}'.")

        approved = row["owner_approved"].lower()
        if approved not in {"yes", "no"}:
            errors.append(f"Row {idx}: owner_approved must be 'yes' or 'no'.")
        if status == "OPT_OUT_SUBMITTED" and approved != "yes":
            errors.append(
                f"Row {idx}: OPT_OUT_SUBMITTED requires owner_approved=yes."
            )

        ev_date = row["evidence_date"]
        if not ISO_DATE_RE.match(ev_date):
            errors.append(f"Row {idx}: evidence_date '{ev_date}' must be YYYY-MM-DD.")
        else:
            parsed = dt.date.fromisoformat(ev_date)
            if status == "OPT_OUT_SUBMITTED" and (today - parsed).days > recheck_days:
                warnings.append(
                    f"Row {idx} ({surface}): OPT_OUT_SUBMITTED is {(today - parsed).days}d old; re-verify removal."
                )

    return errors, warnings, len(rows)


def run_self_test() -> int:
    ref_day = dt.date(2026, 11, 27)
    clean_md = """
| surface | category | status | evidence_date | owner_approved |
| --- | --- | --- | --- | --- |
| broker:people-search-a | DATA_BROKER | OPT_OUT_SUBMITTED | 2026-11-20 | yes |
| handle:legacy-forum-1 | SOCIAL_HANDLE | EXPOSED | 2026-11-26 | no |
"""
    errs, warns, count = audit_tracker(clean_md, today=ref_day)
    assert count == 2 and not errs and not warns, (errs, warns)

    fake_addr = "person" + chr(64) + "domain.invalid"
    pii_md = f"""
| surface | category | status | evidence_date | owner_approved |
| --- | --- | --- | --- | --- |
| {fake_addr} | DATA_BROKER | EXPOSED | 2026-11-26 | no |
"""
    errs, _, _ = audit_tracker(pii_md, today=ref_day)
    assert any("raw email" in e for e in errs), errs

    unapproved_md = """
| surface | category | status | evidence_date | owner_approved |
| --- | --- | --- | --- | --- |
| broker:people-search-b | DATA_BROKER | OPT_OUT_SUBMITTED | 2026-11-26 | no |
"""
    errs, _, _ = audit_tracker(unapproved_md, today=ref_day)
    assert any("owner_approved=yes" in e for e in errs), errs

    stale_md = """
| surface | category | status | evidence_date | owner_approved |
| --- | --- | --- | --- | --- |
| broker:people-search-c | DATA_BROKER | OPT_OUT_SUBMITTED | 2026-10-01 | yes |
"""
    errs, warns, _ = audit_tracker(stale_md, today=ref_day, recheck_days=30)
    assert not errs and len(warns) == 1, (errs, warns)

    print("SELF-TEST PASS (4/4)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Lint a permission-first self-exposure / data-broker opt-out tracker."
    )
    parser.add_argument("path", nargs="?", help="Markdown tracker file to lint")
    parser.add_argument(
        "--recheck-days",
        type=int,
        default=30,
        help="Warn when OPT_OUT_SUBMITTED exceeds this many days (default: 30)",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat stale re-check warnings as errors",
    )
    parser.add_argument(
        "--self-test", action="store_true", help="Run built-in self-test"
    )
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()
    if not args.path:
        parser.error("Provide a Markdown tracker path or --self-test.")

    text = Path(args.path).read_text(encoding="utf-8")
    errors, warnings, count = audit_tracker(text, recheck_days=args.recheck_days)
    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"ERROR: {e}")
    if errors or (args.strict and warnings):
        return 1
    print(f"EXPOSURE AUDIT OK ({count} rows, {len(warnings)} warnings)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
