#!/usr/bin/env python3
"""Zero-dependency meeting action-item & commitment-table linter (SM-OPS).

Validates Markdown commitment tables against follow-through standards:
- Required columns: Owner, Action, Due (YYYY-MM-DD), Status (OPEN|DONE|BLOCKED|CANCELED)
- Flags vague deadlines (ASAP, TBD, soon, later, N/A), missing owners, invalid statuses,
  overdue OPEN commitments (relative to --today), and duplicate (Owner, Action) pairs.
"""

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

VALID_STATUSES = {"OPEN", "DONE", "BLOCKED", "CANCELED"}
VAGUE_DUE = {"asap", "tbd", "soon", "later", "n/a", "none", "?", ""}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_markdown_tables(text: str) -> list[dict]:
    rows: list[dict] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("|") and line.endswith("|") and i + 1 < len(lines):
            sep = lines[i + 1].strip()
            if sep.startswith("|") and set(sep.replace("|", "").replace("-", "").replace(":", "").strip()) == set():
                headers = [h.strip().lower() for h in line.strip("|").split("|")]
                i += 2
                while i < len(lines) and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                    cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                    if len(cells) == len(headers):
                        row = dict(zip(headers, cells))
                        row["_line"] = i + 1
                        rows.append(row)
                    i += 1
                continue
        i += 1
    return rows


def lint_commitments(text: str, today: dt.date) -> dict:
    rows = parse_markdown_tables(text)
    issues: list[dict] = []
    seen: set[tuple[str, str]] = set()

    if not rows:
        issues.append({"line": 1, "code": "NO_TABLE", "detail": "No Markdown commitment table found."})
        return {"ok": False, "rows_checked": 0, "issues": issues}

    required = {"owner", "action", "due", "status"}
    missing_cols = sorted(required - set(rows[0].keys()))
    if missing_cols:
        issues.append({
            "line": rows[0]["_line"],
            "code": "MISSING_COLUMNS",
            "detail": f"Missing required columns: {', '.join(missing_cols)}",
        })
        return {"ok": False, "rows_checked": len(rows), "issues": issues}

    for row in rows:
        line_no = row["_line"]
        owner = row.get("owner", "").strip()
        action = row.get("action", "").strip()
        due = row.get("due", "").strip()
        status = row.get("status", "").strip().upper()

        if not owner or owner.lower() in {"tbd", "unassigned", "none", "?"}:
            issues.append({"line": line_no, "code": "MISSING_OWNER", "detail": f"Action '{action}' has no concrete owner."})
        if not action:
            issues.append({"line": line_no, "code": "EMPTY_ACTION", "detail": "Commitment action is blank."})

        key = (owner.lower(), re.sub(r"\s+", " ", action.lower()))
        if owner and action:
            if key in seen:
                issues.append({"line": line_no, "code": "DUPLICATE_COMMITMENT", "detail": f"Duplicate commitment for {owner}: '{action}'."})
            seen.add(key)

        if status not in VALID_STATUSES:
            issues.append({"line": line_no, "code": "INVALID_STATUS", "detail": f"Status '{status}' must be one of {sorted(VALID_STATUSES)}."})

        if due.lower() in VAGUE_DUE or not DATE_RE.match(due):
            issues.append({"line": line_no, "code": "INVALID_DUE", "detail": f"Due '{due}' must be ISO YYYY-MM-DD (no vague dates)."})
        else:
            try:
                due_date = dt.date.fromisoformat(due)
                if status == "OPEN" and due_date < today:
                    issues.append({"line": line_no, "code": "OVERDUE_OPEN", "detail": f"OPEN commitment for {owner} is overdue (due {due}, today {today.isoformat()})."})
            except ValueError:
                issues.append({"line": line_no, "code": "INVALID_DUE", "detail": f"Due '{due}' is not a valid calendar date."})

    return {"ok": len(issues) == 0, "rows_checked": len(rows), "issues": issues}


def run_self_test() -> int:
    today = dt.date(2026, 11, 27)
    good = """| Owner | Action | Due | Status |
|---|---|---|---|
| Ops Desk | Verify backup restore | 2026-11-30 | OPEN |
| Finance Desk | Archive monthly receipt | 2026-11-25 | DONE |
"""
    res_good = lint_commitments(good, today)
    assert res_good["ok"] and res_good["rows_checked"] == 2, f"Expected PASS, got {res_good}"

    bad = """| Owner | Action | Due | Status |
|---|---|---|---|
| TBD | Send agenda | ASAP | OPEN |
| Ops Desk | Check DNS | 2026-11-20 | OPEN |
| Ops Desk | Check DNS | 2026-11-29 | MAYBE |
"""
    res_bad = lint_commitments(bad, today)
    codes = {i["code"] for i in res_bad["issues"]}
    expected = {"MISSING_OWNER", "INVALID_DUE", "OVERDUE_OPEN", "DUPLICATE_COMMITMENT", "INVALID_STATUS"}
    assert not res_bad["ok"] and expected.issubset(codes), f"Expected {expected}, got {codes}"

    print("SELF-TEST PASS (2/2 cases verified)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint Markdown meeting action-item and commitment tables.")
    parser.add_argument("path", nargs="?", help="Path to Markdown file containing commitment table(s).")
    parser.add_argument("--today", default=dt.date.today().isoformat(), help="Reference ISO date YYYY-MM-DD for overdue checks.")
    parser.add_argument("--json", action="store_true", help="Output result as JSON.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in self-tests and exit.")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()
    if not args.path:
        parser.error("Provide a Markdown file path or --self-test.")

    today = dt.date.fromisoformat(args.today)
    text = Path(args.path).read_text(encoding="utf-8")
    result = lint_commitments(text, today)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        status = "PASS" if result["ok"] else "FAIL"
        print(f"{status}: {result['rows_checked']} commitment row(s), {len(result['issues'])} issue(s)")
        for issue in result["issues"]:
            print(f"  L{issue['line']} [{issue['code']}] {issue['detail']}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
