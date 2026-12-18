#!/usr/bin/env python3
"""Append and summarize show-your-work Markdown decision log rows.

Zero-dependency CLI for the Counsel stall (SM-COUNSEL).
Pairs with scripts/decision_log_lint.py (6-column schema:
time | phase | what was done | why | evidence | result).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import re
import sys
import tempfile

VALID_RESULTS = ("kept", "discarded", "blocked", "needs the user")
PLACEHOLDER_RE = re.compile(r"^(tbd|todo|n/a|none|\?+|-+)$", re.IGNORECASE)
MAX_EVIDENCE_CHARS = 160
HEADER_ROW = "| time | phase | what was done | why | evidence | result |"
SEP_ROW = "|---|---|---|---|---|---|"


def clean_cell(value: str) -> str:
    text = re.sub(r"[\r\n]+", " ", str(value or "")).strip()
    text = re.sub(r"\s+", " ", text)
    return text.replace("|", "/")


def default_time_label() -> str:
    now = dt.datetime.now().astimezone()
    tz_name = now.tzname() or "LOCAL"
    return f"{now.strftime('%H:%M')} {tz_name}"


def validate_entry(
    time_str: str,
    phase: str,
    what: str,
    why: str,
    evidence: str,
    result: str,
) -> dict[str, str]:
    row = {
        "time": clean_cell(time_str or default_time_label()),
        "phase": clean_cell(phase),
        "what": clean_cell(what),
        "why": clean_cell(why),
        "evidence": clean_cell(evidence),
        "result": clean_cell(result).lower(),
    }
    for key in ("time", "phase", "what", "why"):
        if not row[key] or PLACEHOLDER_RE.match(row[key]):
            raise ValueError(f"invalid_{key}: field '{key}' must be concrete, non-placeholder text")
    if not row["evidence"] or PLACEHOLDER_RE.match(row["evidence"]):
        raise ValueError("invalid_evidence: evidence must be a concrete pointer (path, URL, or ID)")
    if len(row["evidence"]) > MAX_EVIDENCE_CHARS:
        raise ValueError(
            f"evidence_too_long: evidence is {len(row['evidence'])} chars (max {MAX_EVIDENCE_CHARS})"
        )
    if row["result"] not in VALID_RESULTS:
        raise ValueError(f"invalid_result: expected one of {list(VALID_RESULTS)}, got {row['result']!r}")
    return row


def format_row(row: dict[str, str]) -> str:
    return (
        f"| {row['time']} | {row['phase']} | {row['what']} | "
        f"{row['why']} | {row['evidence']} | {row['result']} |"
    )


def append_entry(path: pathlib.Path, row: dict[str, str], title: str = "Run Decision Log") -> str:
    line = format_row(row)
    if not path.exists() or not path.read_text(encoding="utf-8").strip():
        path.parent.mkdir(parents=True, exist_ok=True)
        content = f"# {clean_cell(title)}\n\n{HEADER_ROW}\n{SEP_ROW}\n{line}\n"
        path.write_text(content, encoding="utf-8")
        return line

    existing = path.read_text(encoding="utf-8")
    if HEADER_ROW.lower() not in existing.lower():
        raise ValueError("missing_header: target file exists without the 6-column decision log header")
    prefix = "" if existing.endswith("\n") else "\n"
    path.write_text(existing + prefix + line + "\n", encoding="utf-8")
    return line


def summarize_log(path: pathlib.Path) -> dict:
    text = path.read_text(encoding="utf-8")
    counts = {k: 0 for k in VALID_RESULTS}
    attention: list[dict[str, str]] = []
    in_table = False
    for raw in text.splitlines():
        s = raw.strip()
        if not s or "|" not in s:
            if in_table:
                break
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if [c.lower() for c in cells[:6]] == ["time", "phase", "what was done", "why", "evidence", "result"]:
            in_table = True
            continue
        if not in_table or all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c):
            continue
        if len(cells) < 6:
            continue
        res = cells[5].lower()
        if res in counts:
            counts[res] += 1
        if res in ("blocked", "needs the user"):
            attention.append(
                {"time": cells[0], "phase": cells[1], "what": cells[2], "evidence": cells[4], "result": res}
            )
    return {"total": sum(counts.values()), "counts": counts, "attention": attention}


def self_test() -> int:
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import decision_log_lint

    with tempfile.TemporaryDirectory() as tmp:
        log_path = pathlib.Path(tmp) / "decisions.md"
        r1 = validate_entry(
            "06:28 CT",
            "build",
            "Added decision_log_append.py",
            "Close SM-COUNSEL writer gap",
            "scripts/decision_log_append.py",
            "kept",
        )
        append_entry(log_path, r1, title="Sprint Decisions")

        r2 = validate_entry(
            "06:29 CT",
            "review",
            "Hold public push | wait for owner",
            "Fri 2 PM CT gate active",
            "MORNING-APPROVE-PACK.md#AP-01",
            "needs the user",
        )
        append_entry(log_path, r2)

        lint_res = decision_log_lint.lint_decision_log(log_path.read_text(encoding="utf-8"))
        assert lint_res["ok"] and lint_res["rows_checked"] == 2, f"lint failed: {lint_res}"
        assert len(lint_res["attention_rows"]) == 1, f"expected 1 attention row: {lint_res}"

        summary = summarize_log(log_path)
        assert summary["total"] == 2 and summary["counts"]["kept"] == 1
        assert len(summary["attention"]) == 1 and "/" in summary["attention"][0]["what"]

        bad_cases = 0
        for kwargs in (
            dict(time_str="06:30 CT", phase="audit", what="Check", why="TBD", evidence="a.md", result="kept"),
            dict(time_str="06:30 CT", phase="audit", what="Check", why="Real", evidence="N/A", result="kept"),
            dict(time_str="06:30 CT", phase="audit", what="Check", why="Real", evidence="a.md", result="maybe"),
        ):
            try:
                validate_entry(**kwargs)
            except ValueError:
                bad_cases += 1
        assert bad_cases == 3, f"expected 3 rejected bad cases, got {bad_cases}"

    print("SELF-TEST PASS (4/4)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Append validated rows to a show-your-work decision log or summarize open attention items."
    )
    parser.add_argument("path", nargs="?", help="Path to Markdown decision log file.")
    parser.add_argument("--title", default="Run Decision Log", help="Heading used when creating a new file.")
    parser.add_argument("--time", default="", help="Timestamp label (defaults to local HH:MM TZ).")
    parser.add_argument("--phase", default="", help="Work phase (e.g. research, build, review).")
    parser.add_argument("--what", default="", help="What was done.")
    parser.add_argument("--why", default="", help="Why this decision was made.")
    parser.add_argument("--evidence", default="", help="Concrete pointer (path, URL, or ID; <=160 chars).")
    parser.add_argument("--result", choices=VALID_RESULTS, help="Decision outcome status.")
    parser.add_argument("--summary", action="store_true", help="Summarize counts and attention rows.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in self-tests and exit.")
    args = parser.parse_args()

    if args.self_test:
        return self_test()
    if not args.path:
        parser.error("Provide a decision log path or --self-test.")

    target = pathlib.Path(args.path)
    if args.summary:
        data = summarize_log(target)
        if args.json:
            print(json.dumps(data, indent=2))
        else:
            c = data["counts"]
            print(
                f"TOTAL={data['total']} kept={c['kept']} discarded={c['discarded']} "
                f"blocked={c['blocked']} needs_user={c['needs the user']}"
            )
            for item in data["attention"]:
                print(f"- [{item['result']}] {item['time']} ({item['phase']}): {item['what']} -> {item['evidence']}")
        return 0

    try:
        row = validate_entry(
            args.time,
            args.phase,
            args.what,
            args.why,
            args.evidence,
            args.result or "",
        )
        written = append_entry(target, row, title=args.title)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps({"ok": True, "path": str(target), "row": row}, indent=2))
    else:
        print(written)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
