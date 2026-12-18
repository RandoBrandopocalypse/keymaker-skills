#!/usr/bin/env python3
"""Validate Recall-stall session handoff snapshots for completeness and zero placeholders.
Zero external dependencies."""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

REQUIRED_HEADINGS = [
    "## Goal",
    "## Verified State",
    "## Artifacts",
    "## Open Blockers",
    "## Next Step",
]
PLACEHOLDER_RE = re.compile(r"\b(TBD|TODO|FIXME|PLACEHOLDER)\b", re.IGNORECASE)
DATE_RE = re.compile(r"\b20\d{2}-\d{2}-\d{2}\b")


def lint_text(text: str) -> dict:
    missing = [h for h in REQUIRED_HEADINGS if h not in text]
    placeholders = sorted(set(PLACEHOLDER_RE.findall(text)))
    has_date = bool(DATE_RE.search(text))
    ok = not missing and not placeholders and has_date
    return {
        "ok": ok,
        "has_date": has_date,
        "missing_headings": missing,
        "placeholders": placeholders,
    }


def self_test() -> int:
    good = (
        "# Handoff (2026-11-27 03:00 CT)\n"
        "## Goal\nShip clean kit.\n"
        "## Verified State\nTests passed.\n"
        "## Artifacts\n- scripts/test_kit.sh\n"
        "## Open Blockers\nNone.\n"
        "## Next Step\nTag release.\n"
    )
    r_good = lint_text(good)
    assert r_good["ok"] is True, r_good

    bad = "# Handoff\n## Goal\nTBD\n"
    r_bad = lint_text(bad)
    assert r_bad["ok"] is False and r_bad["placeholders"], r_bad
    print(json.dumps({"self_test": "PASS"}))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Lint a Recall-stall session handoff snapshot markdown file.")
    ap.add_argument("file", nargs="?", help="Path to handoff markdown file")
    ap.add_argument("--self-test", action="store_true", help="Run built-in self-test")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()
    if not args.file:
        ap.error("Provide a markdown file path or --self-test")

    p = pathlib.Path(args.file)
    if not p.exists():
        print(json.dumps({"ok": False, "error": f"File not found: {p}"}))
        return 2
    res = lint_text(p.read_text(encoding="utf-8", errors="ignore"))
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
