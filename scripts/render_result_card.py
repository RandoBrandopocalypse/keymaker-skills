#!/usr/bin/env python3
"""Craft-stall generator for picture-first chat cards and one-screen Page layouts.
Zero external dependencies; pairs with scripts/result_layout_lint.py."""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

STATUS_ICONS = {
    "done": "✅",
    "ok": "✅",
    "pass": "✅",
    "pending": "⏳",
    "wait": "⏳",
    "wip": "⏳",
    "blocked": "❌",
    "fail": "❌",
    "error": "❌",
}


def sanitize_mermaid_label(text: str, limit: int = 48) -> str:
    cleaned = re.sub(r"[\r\n\"\[\]\{\}\(\)`|]+", " ", str(text))
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) > limit:
        cleaned = cleaned[: limit - 1].rstrip() + "…"
    return cleaned or "Item"


def sanitize_node_id(raw: str, fallback: str) -> str:
    ident = re.sub(r"[^A-Za-z0-9_]", "_", str(raw).strip())
    if not ident or not re.match(r"^[A-Za-z_]", ident):
        ident = fallback
    return ident


def build_mermaid(
    nodes: list[dict],
    edges: list[dict | list] | None = None,
    direction: str = "LR",
    max_boxes: int = 8,
    strict: bool = False,
) -> tuple[str, list[str]]:
    if direction not in ("LR", "TD", "TB", "RL"):
        direction = "LR"
    overflow: list[str] = []
    kept = list(nodes)
    if len(kept) > max_boxes:
        if strict:
            raise ValueError(f"mermaid_too_dense: {len(kept)} nodes exceeds max {max_boxes}")
        extra = kept[max_boxes - 1 :]
        kept = kept[: max_boxes - 1]
        overflow = [sanitize_mermaid_label(n.get("label", n.get("id", "item")), 80) for n in extra]
        kept.append({"id": "OVERFLOW", "label": f"+{len(extra)} more"})

    id_map: dict[str, str] = {}
    lines = ["```mermaid", f"flowchart {direction}"]
    for idx, node in enumerate(kept, 1):
        raw_id = str(node.get("id", f"N{idx}"))
        safe_id = sanitize_node_id(raw_id, f"N{idx}")
        id_map[raw_id] = safe_id
        label = sanitize_mermaid_label(node.get("label", raw_id))
        lines.append(f'  {safe_id}["{label}"]')

    emitted_edges = 0
    for edge in edges or []:
        if isinstance(edge, dict):
            src, dst, elabel = str(edge.get("from", "")), str(edge.get("to", "")), str(edge.get("label", ""))
        elif isinstance(edge, (list, tuple)) and len(edge) >= 2:
            src, dst = str(edge[0]), str(edge[1])
            elabel = str(edge[2]) if len(edge) >= 3 else ""
        else:
            continue
        if src in id_map and dst in id_map:
            if elabel:
                lines.append(f"  {id_map[src]} -->|{sanitize_mermaid_label(elabel, 24)}| {id_map[dst]}")
            else:
                lines.append(f"  {id_map[src]} --> {id_map[dst]}")
            emitted_edges += 1

    if overflow and len(kept) >= 2:
        prev_id = id_map[str(kept[-2].get("id", f"N{len(kept) - 1}"))]
        lines.append(f"  {prev_id} --> {id_map['OVERFLOW']}")
    elif emitted_edges == 0 and len(kept) >= 2:
        ordered_ids = [id_map[str(n.get("id", f"N{i}"))] for i, n in enumerate(kept, 1)]
        for a, b in zip(ordered_ids, ordered_ids[1:]):
            lines.append(f"  {a} --> {b}")

    lines.append("```")
    return "\n".join(lines), overflow


def build_checklist(items: list[dict]) -> str:
    lines: list[str] = []
    for item in items:
        status = str(item.get("status", "pending")).strip().lower()
        icon = STATUS_ICONS.get(status, "⏳")
        text = re.sub(r"\s+", " ", str(item.get("text", "")).strip())
        if text:
            lines.append(f"- {icon} {text}")
    return "\n".join(lines)


def build_table(
    headers: list[str],
    rows: list[list[str]],
    max_cols: int = 4,
    strict: bool = False,
) -> tuple[str, list[str]]:
    overflow: list[str] = []
    if not headers:
        return "", overflow
    if len(headers) > max_cols:
        if strict:
            raise ValueError(f"table_too_wide: {len(headers)} columns exceeds max {max_cols}")
        dropped = headers[max_cols:]
        headers = headers[:max_cols]
        rows = [r[:max_cols] for r in rows]
        overflow.append(f"Trimmed table columns beyond {max_cols}: {', '.join(str(c) for c in dropped)}")

    def fmt_row(cells: list[str]) -> str:
        padded = [str(c).replace("|", "/").replace("\n", " ").strip() for c in cells]
        while len(padded) < len(headers):
            padded.append("")
        return "| " + " | ".join(padded[: len(headers)]) + " |"

    out = [fmt_row(headers), "| " + " | ".join("---" for _ in headers) + " |"]
    for row in rows:
        out.append(fmt_row(row))
    return "\n".join(out), overflow


def one_line(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "").strip())


def render_chat(payload: dict, max_boxes: int = 8, strict: bool = False) -> str:
    nodes = payload.get("nodes") or []
    checklist = payload.get("checklist") or []
    takeaway = one_line(payload.get("takeaway") or payload.get("summary") or "")
    if not nodes and not checklist:
        raise ValueError("missing_visual: chat payload requires 'nodes' or 'checklist'")
    if not takeaway:
        raise ValueError("missing_takeaway: chat payload requires a one-line 'takeaway'")

    if nodes:
        visual, _ = build_mermaid(
            nodes,
            payload.get("edges") or [],
            direction=str(payload.get("direction", "LR")),
            max_boxes=max_boxes,
            strict=strict,
        )
    else:
        visual = build_checklist(checklist)

    return f"{visual}\n{takeaway}\n"


def render_page(
    payload: dict,
    max_boxes: int = 8,
    max_rows: int = 3,
    max_cols: int = 4,
    strict: bool = False,
) -> str:
    title = one_line(payload.get("title") or "Result Summary")
    summary = one_line(payload.get("summary") or payload.get("takeaway") or "")
    parts: list[str] = [f"# {title}"]
    if summary:
        parts.append(summary)

    folded: list[str] = []
    nodes = payload.get("nodes") or []
    checklist = payload.get("checklist") or []
    if nodes:
        diagram, node_overflow = build_mermaid(
            nodes,
            payload.get("edges") or [],
            direction=str(payload.get("direction", "LR")),
            max_boxes=max_boxes,
            strict=strict,
        )
        parts.append(diagram)
        if node_overflow:
            folded.append("Folded diagram nodes: " + "; ".join(node_overflow))
    elif checklist:
        parts.append(build_checklist(checklist))

    for heading, key in (("Needs you", "needs_you"), ("Done", "done")):
        items = [one_line(x) for x in (payload.get(key) or []) if one_line(x)]
        if not items:
            continue
        if strict and len(items) > max_rows:
            raise ValueError(f"{key}_too_long: {len(items)} rows exceeds max {max_rows}")
        kept = items[:max_rows]
        extra = items[max_rows:]
        parts.append(f"## {heading}\n" + "\n".join(f"- {item}" for item in kept))
        for item in extra:
            folded.append(f"{heading} (overflow): {item}")

    table = payload.get("table")
    if isinstance(table, dict) and table.get("headers"):
        tbl_md, tbl_overflow = build_table(
            table.get("headers") or [],
            table.get("rows") or [],
            max_cols=max_cols,
            strict=strict,
        )
        if tbl_md:
            parts.append(tbl_md)
        folded.extend(tbl_overflow)

    proof = [one_line(p) for p in (payload.get("proof") or []) if one_line(p)]
    folded.extend(proof)

    if folded:
        detail_lines = "\n".join(f"- {line}" for line in folded)
        parts.append(f"## Proof & details\n\n<details>\n<summary>Expand proof & overflow</summary>\n\n{detail_lines}\n\n</details>")

    return "\n\n".join(parts) + "\n"


def self_test() -> int:
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import result_layout_lint

    chat_mermaid = render_chat(
        {
            "direction": "LR",
            "nodes": [
                {"id": "A", "label": "Input JSON"},
                {"id": "B", "label": "Render Card"},
                {"id": "C", "label": "Layout Lint"},
            ],
            "edges": [{"from": "A", "to": "B"}, {"from": "B", "to": "C"}],
            "takeaway": "Rendered card passed layout lint on the first try.",
        }
    )
    r1 = result_layout_lint.lint_chat(chat_mermaid)
    assert r1["ok"], f"chat_mermaid failed lint_chat: {r1}"

    chat_check = render_chat(
        {
            "checklist": [
                {"status": "done", "text": "Index synced"},
                {"status": "pending", "text": "Owner sign-off"},
            ],
            "takeaway": "One item awaits owner approval.",
        }
    )
    r2 = result_layout_lint.lint_chat(chat_check)
    assert r2["ok"], f"chat_check failed lint_chat: {r2}"

    page_out = render_page(
        {
            "title": "Morning Sprint Pack",
            "summary": "Kit green at 28 scripts; 3 items need tap approval.",
            "nodes": [{"id": "K", "label": "Kit Green"}, {"id": "P", "label": "Pack Ready"}],
            "needs_you": ["Approve A", "Approve B", "Approve C", "Approve D", "Approve E"],
            "done": ["Shipped 1", "Shipped 2", "Shipped 3", "Shipped 4"],
            "table": {
                "headers": ["Item", "Owner", "State", "Notes", "ExtraCol"],
                "rows": [["Kit", "Craft", "Pass", "Clean", "Dropped"]],
            },
            "proof": ["test_kit.sh ALL CHECKS PASSED"],
        }
    )
    r3 = result_layout_lint.lint_page(page_out)
    assert r3["ok"], f"page_out failed lint_page: {r3}"
    assert "<details>" in page_out and "Approve D" in page_out and "ExtraCol" in page_out

    many_nodes = {"nodes": [{"id": f"N{i}", "label": f"Step {i}"} for i in range(1, 11)], "takeaway": "Folded."}
    folded_chat = render_chat(many_nodes)
    r4 = result_layout_lint.lint_chat(folded_chat)
    assert r4["ok"] and "+3 more" in folded_chat, f"folded_chat failed: {r4}"
    raised = False
    try:
        render_chat(many_nodes, strict=True)
    except ValueError:
        raised = True
    assert raised, "expected strict mode to reject >8 nodes"

    print("SELF-TEST PASS (4/4)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate picture-first chat cards and one-screen Page/Canvas layouts from JSON."
    )
    parser.add_argument("input", nargs="?", help="JSON input file (omit to read stdin).")
    parser.add_argument("--mode", choices=("chat", "page"), default="chat", help="Output layout mode.")
    parser.add_argument("--max-boxes", type=int, default=8, help="Max mermaid nodes before folding.")
    parser.add_argument("--max-rows", type=int, default=3, help="Max Needs-you/Done rows in page mode.")
    parser.add_argument("--max-cols", type=int, default=4, help="Max table columns in page mode.")
    parser.add_argument("--strict", action="store_true", help="Fail instead of folding overflow.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in self-tests and exit.")
    args = parser.parse_args()

    if args.self_test:
        return self_test()

    raw = pathlib.Path(args.input).read_text(encoding="utf-8") if args.input else sys.stdin.read()
    payload = json.loads(raw)
    try:
        if args.mode == "page":
            out = render_page(
                payload,
                max_boxes=args.max_boxes,
                max_rows=args.max_rows,
                max_cols=args.max_cols,
                strict=args.strict,
            )
        else:
            out = render_chat(payload, max_boxes=args.max_boxes, strict=args.strict)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
