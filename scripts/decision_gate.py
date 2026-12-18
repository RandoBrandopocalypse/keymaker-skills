#!/usr/bin/env python3
"""Decision Brief Linter (SM-COUNSEL).

Enforces single-question, explicit-default, reversibility-tagged, low-filler
decision asks before they reach a human owner. Zero external dependencies.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

DEFAULT_RE = re.compile(r"\b(default|recommendation|recommended|my pick|pick)\s*[:\-]", re.I)
REV_RE = re.compile(r"\b(reversible|irreversible|one-way|two-way|ask-first|one-tap|gate)\b", re.I)
BANNED_FILLER = (
    "just checking in",
    "let me know what you think",
    "happy to discuss",
    "feel free to",
    "hope this helps",
    "quick thoughts",
)


def lint_text(text: str, max_words: int = 120) -> dict:
    clean = text.strip()
    words = re.findall(r"\S+", clean)
    q_count = clean.count("?")
    issues: list[dict] = []
    warnings: list[dict] = []

    if q_count == 0:
        issues.append({"code": "NO_QUESTION", "detail": "Decision brief must contain exactly 1 explicit question ('?')."})
    elif q_count > 1:
        issues.append({"code": "MULTI_QUESTION", "detail": f"Found {q_count} questions; split to 1 question per brief."})

    if not DEFAULT_RE.search(clean):
        issues.append({"code": "NO_DEFAULT", "detail": "Missing explicit default or recommendation (e.g. 'Default: ...')."})

    if not REV_RE.search(clean):
        issues.append({"code": "NO_REVERSIBILITY", "detail": "Missing reversibility/gate tag (e.g. 'reversible' or 'irreversible')."})

    if len(words) > max_words:
        issues.append({"code": "OVER_WORD_BUDGET", "detail": f"{len(words)} words > max {max_words}."})

    low = clean.lower()
    hits = [p for p in BANNED_FILLER if p in low]
    if hits:
        warnings.append({"code": "FILLER_PHRASE", "detail": f"Remove filler: {', '.join(hits)}"})

    return {
        "ok": len(issues) == 0,
        "words": len(words),
        "questions": q_count,
        "issues": issues,
        "warnings": warnings,
    }


def render_md(rep: dict) -> str:
    status = "PASS" if rep["ok"] else "FAIL"
    lines = [
        f"# Decision Gate — {status}",
        f"- **Words:** {rep['words']} | **Questions:** {rep['questions']} | **Issues:** {len(rep['issues'])} | **Warnings:** {len(rep['warnings'])}",
    ]
    for i in rep["issues"]:
        lines.append(f"- FAIL [{i['code']}]: {i['detail']}")
    for w in rep["warnings"]:
        lines.append(f"- WARN [{w['code']}]: {w['detail']}")
    return "\n".join(lines)


def self_test() -> int:
    good = (
        "Gate: irreversible (public repo push).\n"
        "Default: hold push until Friday 2:00 PM CT.\n"
        "Approve publishing bstack-kit after the 2:00 PM CT review?"
    )
    bad = (
        "Just checking in! Should we push the repo now? Or wait until Friday? "
        "Let me know what you think."
    )
    r_good = lint_text(good)
    r_bad = lint_text(bad)
    assert r_good["ok"] and not r_good["warnings"], r_good
    bad_codes = {i["code"] for i in r_bad["issues"]}
    bad_warns = {w["code"] for w in r_bad["warnings"]}
    assert {"MULTI_QUESTION", "NO_DEFAULT", "NO_REVERSIBILITY"} <= bad_codes, r_bad
    assert "FILLER_PHRASE" in bad_warns, r_bad
    print(json.dumps({"self_test": "PASS", "good_ok": r_good["ok"], "bad_issues": sorted(bad_codes), "bad_warnings": sorted(bad_warns)}))
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Lint a decision brief for 1 question, explicit default, reversibility tag, and low filler.")
    p.add_argument("--self-test", action="store_true", help="Run built-in unit checks.")
    p.add_argument("--file", help="Path to a markdown/text decision brief.")
    p.add_argument("--stdin", action="store_true", help="Read decision brief from stdin.")
    p.add_argument("--max-words", type=int, default=120, help="Maximum word budget (default: 120).")
    p.add_argument("--format", choices=["json", "md"], default="json", help="Output format.")
    p.add_argument("--strict", action="store_true", help="Exit 1 when any issue is found.")
    args = p.parse_args(argv)

    if args.self_test:
        return self_test()
    if args.file:
        text = pathlib.Path(args.file).read_text(encoding="utf-8")
    elif args.stdin:
        text = sys.stdin.read()
    else:
        p.error("pass --file, --stdin, or --self-test")

    rep = lint_text(text, max_words=args.max_words)
    print(json.dumps(rep, indent=2) if args.format == "json" else render_md(rep))
    return 1 if (args.strict and not rep["ok"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
