#!/usr/bin/env python3
"""Whole-Field Audit Matrix & Gap Ledger (SM-VERIFY).

Validates a JSON list of audited domain claims: enforces primary-source evidence
on VERIFIED/CONTRADICTED rows, detects topic-level contradictions, and renders
a prioritized gap ledger. Zero external dependencies.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import tempfile

VALID_STATUSES = {"VERIFIED", "CONTRADICTED", "UNSUPPORTED", "STALE"}
NEEDS_EVIDENCE = {"VERIFIED", "CONTRADICTED"}


def analyze(rows: list[dict]) -> dict:
    issues: list[dict] = []
    counts = {k: 0 for k in sorted(VALID_STATUSES)}
    by_topic: dict[str, set[str]] = {}

    for idx, row in enumerate(rows, start=1):
        cid = str(row.get("id") or f"C-{idx:03d}")
        topic = str(row.get("topic") or "").strip().lower()
        claim = str(row.get("claim") or "").strip()
        status = str(row.get("status") or "").strip().upper()
        evidence = str(row.get("evidence") or "").strip()

        if not claim:
            issues.append({"id": cid, "code": "EMPTY_CLAIM", "detail": "missing claim text"})
        if status not in VALID_STATUSES:
            issues.append({"id": cid, "code": "INVALID_STATUS", "detail": f"status={status!r}"})
        else:
            counts[status] += 1
        if status in NEEDS_EVIDENCE and not evidence:
            issues.append({"id": cid, "code": "MISSING_EVIDENCE", "detail": f"{status} requires primary evidence pointer"})
        if topic and status in {"VERIFIED", "CONTRADICTED"}:
            by_topic.setdefault(topic, set()).add(status)

    topic_conflicts = sorted(t for t, st in by_topic.items() if {"VERIFIED", "CONTRADICTED"} <= st)
    gaps = [
        {"id": str(r.get("id") or ""), "topic": r.get("topic", ""), "status": str(r.get("status", "")).upper(), "claim": r.get("claim", "")}
        for r in rows
        if str(r.get("status", "")).upper() in {"CONTRADICTED", "UNSUPPORTED", "STALE"}
    ]
    return {
        "ok": len(issues) == 0,
        "total": len(rows),
        "counts": counts,
        "topic_conflicts": topic_conflicts,
        "gaps": gaps,
        "issues": issues,
    }


def render_md(rep: dict) -> str:
    state = "PASS" if rep["ok"] else "FAIL"
    c = rep["counts"]
    lines = [
        f"# Whole-Field Audit Matrix — {state}",
        f"- **Claims:** {rep['total']} | **VERIFIED:** {c['VERIFIED']} | **CONTRADICTED:** {c['CONTRADICTED']} | **UNSUPPORTED:** {c['UNSUPPORTED']} | **STALE:** {c['STALE']}",
        f"- **Topic conflicts:** {', '.join(rep['topic_conflicts']) if rep['topic_conflicts'] else 'none'}",
    ]
    if rep["issues"]:
        lines.append("\n## Audit Integrity Issues")
        for i in rep["issues"]:
            lines.append(f"- `{i['id']}` [{i['code']}]: {i['detail']}")
    if rep["gaps"]:
        lines.append("\n## Open Gaps & Contradictions")
        for g in rep["gaps"]:
            lines.append(f"- `[{g['status']}]` ({g['topic']}) {g['claim']}")
    return "\n".join(lines)


def self_test() -> int:
    sample = [
        {"id": "C-1", "topic": "power", "claim": "UPS holds router 45m", "status": "VERIFIED", "evidence": "bench-test.log:12"},
        {"id": "C-2", "topic": "power", "claim": "UPS holds router 4h", "status": "CONTRADICTED", "evidence": "bench-test.log:14"},
        {"id": "C-3", "topic": "backup", "claim": "Cold drive verified monthly", "status": "UNSUPPORTED", "evidence": ""},
        {"id": "C-4", "topic": "network", "claim": "Failover DNS works", "status": "VERIFIED", "evidence": ""},
    ]
    rep = analyze(sample)
    assert not rep["ok"], rep
    assert rep["topic_conflicts"] == ["power"], rep
    assert len(rep["gaps"]) == 2, rep
    assert any(i["code"] == "MISSING_EVIDENCE" and i["id"] == "C-4" for i in rep["issues"]), rep
    print(json.dumps({"self_test": "PASS", "total": rep["total"], "conflicts": rep["topic_conflicts"], "gaps": len(rep["gaps"]), "issues": len(rep["issues"])}))
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Validate whole-field audit claims and emit a contradiction & gap ledger.")
    p.add_argument("--self-test", action="store_true", help="Run built-in unit checks.")
    p.add_argument("--input", help="Path to JSON array of audited claims.")
    p.add_argument("--format", choices=["json", "md"], default="json", help="Output format.")
    p.add_argument("--strict", action="store_true", help="Exit 1 when audit integrity issues exist.")
    args = p.parse_args(argv)

    if args.self_test:
        return self_test()
    if not args.input:
        p.error("--input is required unless --self-test is passed")

    rows = json.loads(pathlib.Path(args.input).read_text(encoding="utf-8"))
    if not isinstance(rows, list):
        p.error("input JSON must be an array of claim objects")
    rep = analyze(rows)
    print(json.dumps(rep, indent=2) if args.format == "json" else render_md(rep))
    return 1 if (args.strict and not rep["ok"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
