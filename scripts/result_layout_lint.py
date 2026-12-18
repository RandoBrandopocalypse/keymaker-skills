#!/usr/bin/env python3
"""Craft-stall presentation linter for picture-first chat replies and one-screen Pages.
Zero external dependencies."""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

MERMAID_BLOCK_RE = re.compile(r"```mermaid\s*\n(.*?)\n```", re.S | re.I)
NODE_ID_RE = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*(?:\[|\(|\{|\[\[|\(\()")
EDGE_RE = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*(?:-->|---|-\.-|==>)\s*(?:\|[^|]*\|\s*)?([A-Za-z_][A-Za-z0-9_]*)")
VISUAL_TAG_RE = re.compile(r"<(?:Image|Chart|Mermaid)\b|!\[[^\]]*\]\([^)]+\)", re.I)
CHECKLIST_LINE_RE = re.compile(r"^\s*(?:[-*]\s*)?[✅⏳❌]")


def count_mermaid_nodes(block: str) -> int:
    nodes: set[str] = set()
    for line in block.splitlines():
        s = line.strip()
        if not s or s.startswith(("%%", "graph ", "flowchart ", "subgraph ", "end", "style ", "classDef ", "class ", "linkStyle ")):
            continue
        for m in NODE_ID_RE.finditer(s):
            nodes.add(m.group(1))
        for m in EDGE_RE.finditer(s):
            nodes.add(m.group(1))
            nodes.add(m.group(2))
    return len(nodes)


def max_table_columns(text: str) -> int:
    max_cols = 0
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|") and s.count("|") >= 2:
            cols = [c.strip() for c in s.strip("|").split("|")]
            if cols and not all(re.fullmatch(r":?-+:?", c) for c in cols if c):
                max_cols = max(max_cols, len(cols))
    return max_cols


def count_section_rows(text: str, heading: str) -> int:
    pat = re.compile(rf"(?:^|\n)(?:#+\s*{re.escape(heading)}|\*\*{re.escape(heading)}\*\*:?)\s*\n(.*?)(?=\n(?:#+\s|\*\*[A-Z]|\Z))", re.S | re.I)
    m = pat.search(text)
    if not m:
        return 0
    rows = [ln for ln in m.group(1).splitlines() if re.match(r"^\s*(?:[-*]|\d+\.)\s+\S", ln)]
    return len(rows)


def lint_chat(text: str, max_boxes: int = 8, max_prose_lines: int = 2) -> dict:
    findings: list[str] = []
    mermaid_blocks = MERMAID_BLOCK_RE.findall(text)
    has_mermaid = bool(mermaid_blocks)
    has_visual_tag = bool(VISUAL_TAG_RE.search(text))
    has_checklist = any(CHECKLIST_LINE_RE.match(ln) for ln in text.splitlines())
    has_picture = has_mermaid or has_visual_tag or has_checklist

    if not has_picture:
        findings.append("missing_picture_first: expected mermaid block, image/chart tag, or status checklist")

    stripped_lead = text.lstrip()
    if has_mermaid:
        first_mermaid = MERMAID_BLOCK_RE.search(stripped_lead)
        if first_mermaid and stripped_lead[: first_mermaid.start()].strip():
            findings.append("prose_before_picture: move the diagram ahead of opening text")

    box_counts = [count_mermaid_nodes(b) for b in mermaid_blocks]
    for idx, cnt in enumerate(box_counts, 1):
        if cnt > max_boxes:
            findings.append(f"mermaid_too_dense: block {idx} has {cnt} nodes (max {max_boxes})")

    remainder = MERMAID_BLOCK_RE.sub("", text)
    prose_lines = [
        ln.strip()
        for ln in remainder.splitlines()
        if ln.strip() and not VISUAL_TAG_RE.search(ln) and not CHECKLIST_LINE_RE.match(ln)
    ]
    if len(prose_lines) > max_prose_lines:
        findings.append(f"too_much_prose: {len(prose_lines)} lines after visual (max {max_prose_lines})")

    return {
        "mode": "chat",
        "ok": len(findings) == 0,
        "has_picture": has_picture,
        "mermaid_box_counts": box_counts,
        "prose_lines": len(prose_lines),
        "findings": findings,
    }


def lint_page(text: str, max_boxes: int = 8, max_cols: int = 4, max_rows: int = 3) -> dict:
    findings: list[str] = []
    if re.search(r"<\s*TableOfContents\b", text, re.I):
        findings.append("forbidden_toc: remove <TableOfContents> for one-screen Page layout")

    cols = max_table_columns(text)
    if cols > max_cols:
        findings.append(f"table_too_wide: {cols} columns (max {max_cols})")

    needs_rows = count_section_rows(text, "Needs you")
    if needs_rows > max_rows:
        findings.append(f"needs_you_too_long: {needs_rows} rows (max {max_rows})")

    done_rows = count_section_rows(text, "Done")
    if done_rows > max_rows:
        findings.append(f"done_too_long: {done_rows} rows (max {max_rows})")

    box_counts = [count_mermaid_nodes(b) for b in MERMAID_BLOCK_RE.findall(text)]
    for idx, cnt in enumerate(box_counts, 1):
        if cnt > max_boxes:
            findings.append(f"mermaid_too_dense: block {idx} has {cnt} nodes (max {max_boxes})")

    return {
        "mode": "page",
        "ok": len(findings) == 0,
        "max_table_cols": cols,
        "needs_you_rows": needs_rows,
        "done_rows": done_rows,
        "mermaid_box_counts": box_counts,
        "findings": findings,
    }


def self_test() -> int:
    good_chat = (
        "```mermaid\nflowchart LR\n  A[Input] --> B[Check]\n  B --> C[Ship]\n```\n"
        "All 3 checks passed; ready for morning review."
    )
    bad_chat = (
        "Here is a long intro before the diagram.\n"
        "```mermaid\nflowchart TD\n"
        "  N1[One] --> N2[Two]\n  N2 --> N3[Three]\n  N3 --> N4[Four]\n"
        "  N4 --> N5[Five]\n  N5 --> N6[Six]\n  N6 --> N7[Seven]\n"
        "  N7 --> N8[Eight]\n  N8 --> N9[Nine]\n```\n"
        "Line one.\nLine two.\nLine three.\n"
    )
    good_page = (
        "# Sprint Pack\n\n## Needs you\n- Approve AP-01\n- Approve AP-02\n\n"
        "## Done\n- Shipped script\n\n| Item | Owner | Status |\n|---|---|---|\n| Kit | Egg | Pass |\n"
    )
    bad_page = (
        "<TableOfContents />\n\n## Needs you\n- A\n- B\n- C\n- D\n\n"
        "| C1 | C2 | C3 | C4 | C5 |\n|---|---|---|---|---|\n| 1 | 2 | 3 | 4 | 5 |\n"
    )

    r1 = lint_chat(good_chat)
    r2 = lint_chat(bad_chat)
    r3 = lint_page(good_page)
    r4 = lint_page(bad_page)

    assert r1["ok"], f"expected good_chat pass: {r1}"
    assert not r2["ok"] and len(r2["findings"]) >= 3, f"expected bad_chat fail: {r2}"
    assert r3["ok"], f"expected good_page pass: {r3}"
    assert not r4["ok"] and len(r4["findings"]) >= 3, f"expected bad_page fail: {r4}"
    print("SELF-TEST PASS (4/4)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Lint picture-first chat outputs and one-screen Page/Canvas layouts."
    )
    parser.add_argument("path", nargs="?", help="Markdown or Canvas file to lint (omit to read stdin).")
    parser.add_argument("--mode", choices=("chat", "page"), default="chat", help="Validation ruleset.")
    parser.add_argument("--max-boxes", type=int, default=8, help="Max mermaid nodes per diagram.")
    parser.add_argument("--max-prose-lines", type=int, default=2, help="Max prose lines after visual in chat mode.")
    parser.add_argument("--max-cols", type=int, default=4, help="Max table columns in page mode.")
    parser.add_argument("--max-rows", type=int, default=3, help="Max Needs-you / Done rows in page mode.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in self-tests and exit.")
    args = parser.parse_args()

    if args.self_test:
        return self_test()

    if args.path:
        text = pathlib.Path(args.path).read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()

    if args.mode == "page":
        res = lint_page(text, max_boxes=args.max_boxes, max_cols=args.max_cols, max_rows=args.max_rows)
    else:
        res = lint_chat(text, max_boxes=args.max_boxes, max_prose_lines=args.max_prose_lines)

    if args.json:
        print(json.dumps(res, indent=2))
    else:
        status = "PASS" if res["ok"] else "FAIL"
        print(f"{status} [{res['mode']}]")
        for f in res["findings"]:
            print(f"- {f}")
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
