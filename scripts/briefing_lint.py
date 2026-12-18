#!/usr/bin/env python3
"""Craft-stall briefing linter: enforces word budgets and flags filler/meta openers.
Zero external dependencies."""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

FILLER_PATTERNS = [
    r"\bhere['’]s (a |the )?(quick |brief )?(summary|recap|overview|breakdown)\b",
    r"\bhope this helps\b",
    r"\blet me know if you (need|want|have)\b",
    r"\bjust wanted to (let you know|follow up|check in)\b",
    r"\bin conclusion\b",
    r"\bto summarize\b",
    r"\bdelve into\b",
    r"\bleverage\b",
    r"\bsynergy\b",
]
COMPILED_FILLERS = [re.compile(p, re.IGNORECASE) for p in FILLER_PATTERNS]


def lint_briefing(text: str, max_words: int = 120) -> dict:
    words = re.findall(r"\b\w+(?:['’-]\w+)*\b", text)
    word_count = len(words)
    filler_hits = []
    for pat in COMPILED_FILLERS:
        m = pat.search(text)
        if m:
            filler_hits.append(m.group(0))
    ok = (word_count <= max_words) and (len(filler_hits) == 0)
    return {
        "ok": ok,
        "word_count": word_count,
        "max_words": max_words,
        "over_budget_by": max(0, word_count - max_words),
        "filler_hits": filler_hits,
    }


def self_test() -> int:
    clean = "Shipped `briefing_lint.py` for the Craft stall. All 16 scripts pass `test_kit.sh` with zero leaks."
    r1 = lint_briefing(clean, max_words=120)
    assert r1["ok"] is True, r1

    sloppy = "Here's a quick summary: we should leverage synergy. Hope this helps! Let me know if you need anything."
    r2 = lint_briefing(sloppy, max_words=120)
    assert r2["ok"] is False and len(r2["filler_hits"]) >= 3, r2

    too_long = " ".join(["word"] * 130)
    r3 = lint_briefing(too_long, max_words=120)
    assert r3["ok"] is False and r3["over_budget_by"] == 10, r3

    print(json.dumps({"self_test": "PASS", "cases": 3}))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Lint a Craft-stall briefing for word budget and filler phrases.")
    ap.add_argument("file", nargs="?", help="Path to text/markdown file (or '-' for stdin)")
    ap.add_argument("--max-words", type=int, default=120, help="Maximum allowed words (default: 120)")
    ap.add_argument("--self-test", action="store_true", help="Run built-in self-test")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()
    if not args.file:
        ap.error("Provide a file path, '-', or --self-test")

    if args.file == "-":
        text = sys.stdin.read()
    else:
        p = pathlib.Path(args.file)
        if not p.exists():
            print(json.dumps({"ok": False, "error": f"File not found: {p}"}))
            return 2
        text = p.read_text(encoding="utf-8", errors="ignore")

    res = lint_briefing(text, max_words=args.max_words)
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
