#!/usr/bin/env python3
"""Validate a show-your-work Markdown decision log table.

Zero-dependency CLI for the Counsel stall (SM-COUNSEL).
Checks that every decision row has the 6 required columns:
  time | phase | what was done | why | evidence | result
with pointer-length evidence (never a paragraph or placeholder) and a valid
result status (kept, discarded, blocked, needs the user).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REQUIRED_HEADERS = ("time", "phase", "what was done", "why", "evidence", "result")
VALID_RESULTS = {"kept", "discarded", "blocked", "needs the user"}
PLACEHOLDER_RE = re.compile(r"^(tbd|todo|n/a|none|\?+|-+)$", re.IGNORECASE)
MAX_EVIDENCE_CHARS = 160


def _split_row(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]


def _is_separator(cells: list[str]) -> bool:
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", c) for c in cells)


def lint_decision_log(text: str) -> dict[str, Any]:
    lines = text.splitlines()
    findings: list[dict[str, Any]] = []
    rows_checked = 0
    attention_rows: list[int] = []

    header_idx: int | None = None
    col_map: dict[str, int] = {}

    for idx, line in enumerate(lines, start=1):
        if "|" not in line:
            continue
        cells = [c.lower() for c in _split_row(line)]
        if all(h in cells for h in REQUIRED_HEADERS):
            header_idx = idx
            col_map = {h: cells.index(h) for h in REQUIRED_HEADERS}
            break

    if header_idx is None:
        return {
            "ok": False,
            "rows_checked": 0,
            "attention_rows": [],
            "findings": [{
                "line": 1,
                "code": "MISSING_TABLE_HEADER",
                "message": "Missing required 6-column header: time | phase | what was done | why | evidence | result.",
            }],
        }

    for idx in range(header_idx + 1, len(lines) + 1):
        line = lines[idx - 1].strip()
        if not line or "|" not in line:
            if rows_checked > 0:
                break
            continue
        cells = _split_row(line)
        if _is_separator(cells):
            continue
        if len(cells) < len(REQUIRED_HEADERS):
            findings.append({
                "line": idx,
                "code": "MALFORMED_ROW",
                "message": f"Expected at least {len(REQUIRED_HEADERS)} columns, got {len(cells)}.",
            })
            continue

        rows_checked += 1
        row = {h: cells[col_map[h]] for h in REQUIRED_HEADERS}

        for field in ("time", "phase", "what was done", "why"):
            if not row[field] or PLACEHOLDER_RE.match(row[field]):
                findings.append({
                    "line": idx,
                    "code": "MISSING_FIELD",
                    "message": f"Column '{field}' is empty or placeholder.",
                })

        ev = row["evidence"]
        if not ev or PLACEHOLDER_RE.match(ev):
            findings.append({
                "line": idx,
                "code": "MISSING_EVIDENCE",
                "message": "Column 'evidence' must be a concrete pointer (link, file path, or ID).",
            })
        elif len(ev) > MAX_EVIDENCE_CHARS:
            findings.append({
                "line": idx,
                "code": "EVIDENCE_TOO_LONG",
                "message": f"Evidence should be a pointer (<= {MAX_EVIDENCE_CHARS} chars), got {len(ev)}.",
            })

        res = row["result"].lower()
        if res not in VALID_RESULTS:
            findings.append({
                "line": idx,
                "code": "INVALID_RESULT",
                "message": f"Invalid result {row['result']!r}; expected one of {sorted(VALID_RESULTS)}.",
            })
        elif res in {"blocked", "needs the user"}:
            attention_rows.append(idx)

    if rows_checked == 0:
        findings.append({
            "line": header_idx,
            "code": "EMPTY_LOG",
            "message": "Decision log table header found, but zero decision rows logged.",
        })

    return {
        "ok": len(findings) == 0,
        "rows_checked": rows_checked,
        "attention_rows": attention_rows,
        "findings": findings,
    }


def run_self_test() -> int:
    good = """# Run Decision Log
| time | phase | what was done | why | evidence | result |
|---|---|---|---|---|---|
| 04:40 CT | build | Added scorecard CLI | Needed zero-dep validator | scripts/solo_operator_scorecard.py | kept |
| 04:45 CT | review | Held public push | Waiting on morning sign-off | MORNING-APPROVE-PACK.md#AP-01 | needs the user |
"""
    r_good = lint_decision_log(good)
    assert r_good["ok"], f"Expected valid log to pass, got {r_good}"
    assert r_good["rows_checked"] == 2 and len(r_good["attention_rows"]) == 1, r_good

    bad = """| time | phase | what was done | why | evidence | result |
|---|---|---|---|---|---|
| 04:50 CT | audit | Checked repo | TBD | N/A | maybe |
"""
    r_bad = lint_decision_log(bad)
    codes = {f["code"] for f in r_bad["findings"]}
    assert not r_bad["ok"], "Expected invalid log to fail"
    assert {"MISSING_FIELD", "MISSING_EVIDENCE", "INVALID_RESULT"} <= codes, codes

    r_missing = lint_decision_log("# No table here\nJust prose.\n")
    assert not r_missing["ok"] and r_missing["findings"][0]["code"] == "MISSING_TABLE_HEADER"

    print("SELF-TEST PASS (3/3 cases verified)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate a show-your-work Markdown decision log table."
    )
    parser.add_argument("path", nargs="?", help="Path to Markdown decision log file.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in self-tests.")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()
    if not args.path:
        parser.error("Provide a Markdown file path or --self-test.")

    text = Path(args.path).read_text(encoding="utf-8")
    result = lint_decision_log(text)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        status = "PASS" if result["ok"] else "FAIL"
        print(
            f"{status}: rows={result['rows_checked']} "
            f"attention_rows={len(result['attention_rows'])} "
            f"findings={len(result['findings'])}"
        )
        for f in result["findings"]:
            print(f"- L{f['line']} [{f['code']}] {f['message']}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
