#!/usr/bin/env python3
"""Daily Decision Queue & Cap Router (SM-COUNSEL).

Ranks open owner decisions by urgency (<48h), reversibility, and impact,
enforces a daily decision budget (default 2/day, hard cap 5), routes low-impact
reversible items with explicit defaults into an auto-act lane, and renders a
compact Markdown or JSON digest. Zero external dependencies.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any

VALID_STATUSES = {"open", "approved", "deferred", "dropped"}
VALID_REVERSIBILITY = {"irreversible", "reversible"}


def _sort_key(item: dict[str, Any]) -> tuple[int, int, float, int, str]:
    deadline = item.get("deadline_hours")
    urgent = 0 if (isinstance(deadline, (int, float)) and deadline <= 48) else 1
    irreversible = 0 if item.get("reversibility") == "irreversible" else 1
    deadline_val = float(deadline) if isinstance(deadline, (int, float)) else 1e9
    impact = -int(item.get("impact", 1))
    return (urgent, irreversible, deadline_val, impact, str(item.get("id", "")))


def route_decisions(
    items: list[dict[str, Any]],
    daily_cap: int = 2,
    hard_cap: int = 5,
    auto_route_reversible: bool = True,
    auto_max_impact: int = 2,
) -> dict[str, Any]:
    effective_cap = max(0, min(daily_cap, hard_cap))
    open_items = [x for x in items if str(x.get("status", "open")).lower() == "open"]
    closed_count = len(items) - len(open_items)

    missing_default: list[str] = []
    auto_act: list[dict[str, Any]] = []
    needs_owner: list[dict[str, Any]] = []

    for item in open_items:
        item_id = str(item.get("id", "UNKNOWN"))
        rev = str(item.get("reversibility", "irreversible")).lower()
        if rev not in VALID_REVERSIBILITY:
            rev = "irreversible"
        default_action = str(item.get("default_action") or "").strip()
        impact = int(item.get("impact", 3))
        deadline = item.get("deadline_hours")
        is_urgent = isinstance(deadline, (int, float)) and deadline <= 48

        normalized = {
            "id": item_id,
            "title": str(item.get("title", "")).strip(),
            "reversibility": rev,
            "deadline_hours": deadline,
            "impact": impact,
            "default_action": default_action,
            "owner_seat": str(item.get("owner_seat", "")).strip(),
        }

        if not default_action:
            missing_default.append(item_id)

        if (
            auto_route_reversible
            and rev == "reversible"
            and impact <= auto_max_impact
            and not is_urgent
            and bool(default_action)
        ):
            auto_act.append(normalized)
        else:
            needs_owner.append(normalized)

    needs_owner.sort(key=_sort_key)
    auto_act.sort(key=_sort_key)

    surface_today = needs_owner[:effective_cap]
    deferred_over_cap = needs_owner[effective_cap:]

    surfaced_missing = [x["id"] for x in surface_today if not x["default_action"]]

    return {
        "daily_cap": effective_cap,
        "hard_cap": hard_cap,
        "total_input": len(items),
        "open_count": len(open_items),
        "closed_skipped": closed_count,
        "surface_today": surface_today,
        "auto_act_candidates": auto_act,
        "deferred_over_cap": deferred_over_cap,
        "missing_default_ids": missing_default,
        "surfaced_missing_default_ids": surfaced_missing,
    }


def render_markdown(plan: dict[str, Any]) -> str:
    lines = [
        f"## Surface Today ({len(plan['surface_today'])}/{plan['daily_cap']} daily cap)",
    ]
    if not plan["surface_today"]:
        lines.append("- None.")
    for item in plan["surface_today"]:
        due = f", due in {item['deadline_hours']}h" if item["deadline_hours"] is not None else ""
        default_txt = item["default_action"] or "MISSING_DEFAULT"
        lines.append(
            f"- **{item['id']}** ({item['reversibility']}, impact {item['impact']}{due}): "
            f"{item['title']} — **Default:** {default_txt}"
        )

    if plan["auto_act_candidates"]:
        lines.append("")
        lines.append(f"## Reversible Auto-Act Lane ({len(plan['auto_act_candidates'])})")
        for item in plan["auto_act_candidates"]:
            lines.append(
                f"- **{item['id']}** (reversible, impact {item['impact']}): "
                f"{item['title']} -> `{item['default_action']}`"
            )

    if plan["deferred_over_cap"]:
        lines.append("")
        lines.append(f"## Deferred Over Daily Cap ({len(plan['deferred_over_cap'])})")
        for item in plan["deferred_over_cap"]:
            lines.append(
                f"- **{item['id']}** ({item['reversibility']}, impact {item['impact']}): {item['title']}"
            )

    if plan["missing_default_ids"]:
        lines.append("")
        lines.append(
            f"## Missing Explicit Default: {', '.join(plan['missing_default_ids'])}"
        )

    return "\n".join(lines)


def run_self_test() -> int:
    sample = [
        {
            "id": "D-HIGH",
            "title": "Pick annual domain registrar",
            "reversibility": "irreversible",
            "deadline_hours": 120,
            "impact": 5,
            "default_action": "Keep current registrar",
            "status": "open",
        },
        {
            "id": "D-URGENT",
            "title": "Confirm tax withholding election",
            "reversibility": "irreversible",
            "deadline_hours": 18,
            "impact": 4,
            "default_action": "Use sell-to-cover default",
            "status": "open",
        },
        {
            "id": "D-EXTRA",
            "title": "Choose backup drive capacity",
            "reversibility": "irreversible",
            "deadline_hours": 168,
            "impact": 3,
            "default_action": "2 TB encrypted SSD",
            "status": "open",
        },
        {
            "id": "D-REV",
            "title": "Rename local draft folder",
            "reversibility": "reversible",
            "deadline_hours": None,
            "impact": 1,
            "default_action": "Rename to archive-2026",
            "status": "open",
        },
        {
            "id": "D-DONE",
            "title": "Already approved item",
            "reversibility": "irreversible",
            "deadline_hours": 12,
            "impact": 5,
            "default_action": "Proceed",
            "status": "approved",
        },
    ]

    plan = route_decisions(sample, daily_cap=2, hard_cap=5, auto_route_reversible=True)
    assert [x["id"] for x in plan["surface_today"]] == ["D-URGENT", "D-HIGH"], plan
    assert [x["id"] for x in plan["deferred_over_cap"]] == ["D-EXTRA"], plan
    assert [x["id"] for x in plan["auto_act_candidates"]] == ["D-REV"], plan
    assert plan["closed_skipped"] == 1, plan

    strict_sample = [
        {
            "id": "D-NODEFAULT",
            "title": "Open question with no default",
            "reversibility": "irreversible",
            "deadline_hours": 12,
            "impact": 4,
            "default_action": "",
            "status": "open",
        }
    ]
    strict_plan = route_decisions(strict_sample, daily_cap=2)
    assert strict_plan["surfaced_missing_default_ids"] == ["D-NODEFAULT"], strict_plan

    md = render_markdown(plan)
    assert "## Surface Today (2/2 daily cap)" in md and "D-URGENT" in md, md

    print("SELF-TEST PASS (4/4): urgency ranking, daily cap, reversible auto-route, strict default guard")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Rank open owner decisions, enforce daily cap, and route reversible defaults."
    )
    parser.add_argument("input_json", nargs="?", help="Path to JSON array of decision objects")
    parser.add_argument("--daily-cap", type=int, default=2, help="Decisions to surface today (default: 2)")
    parser.add_argument("--hard-cap", type=int, default=5, help="Maximum allowed daily cap (default: 5)")
    parser.add_argument(
        "--no-auto-route-reversible",
        action="store_true",
        help="Keep low-impact reversible items in the owner queue instead of the auto-act lane",
    )
    parser.add_argument(
        "--auto-max-impact",
        type=int,
        default=2,
        help="Max impact score (1-5) eligible for reversible auto-act lane (default: 2)",
    )
    parser.add_argument("--format", choices=("md", "json"), default="md", help="Output format")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit 2 if any surfaced decision is missing an explicit default_action",
    )
    parser.add_argument("--self-test", action="store_true", help="Run built-in verification assertions")
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()

    if not args.input_json:
        parser.error("Provide input_json or pass --self-test")

    raw = json.loads(pathlib.Path(args.input_json).read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise SystemExit("Input JSON must be a list of decision objects")

    plan = route_decisions(
        raw,
        daily_cap=args.daily_cap,
        hard_cap=args.hard_cap,
        auto_route_reversible=not args.no_auto_route_reversible,
        auto_max_impact=args.auto_max_impact,
    )

    if args.format == "json":
        print(json.dumps(plan, indent=2))
    else:
        print(render_markdown(plan))

    if args.strict and plan["surfaced_missing_default_ids"]:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
