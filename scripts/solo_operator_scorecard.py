#!/usr/bin/env python3
"""Validate a 7-day one-person company operating scorecard.

Zero-dependency CLI that enforces the solo-operator-weekly-kit guardrails:
one primary offer, one distribution channel, shipped output, non-zero
distribution and feedback actions, evidence-backed traction signals, and an
explicit item to cut next week.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def validate_scorecard(data: dict[str, Any]) -> dict[str, Any]:
    findings: list[dict[str, str]] = []

    offer = data.get("offer")
    if isinstance(offer, list):
        if len(offer) != 1 or not str(offer[0]).strip():
            findings.append({
                "code": "OFFER_SPRAWL",
                "message": f"Expected exactly 1 primary offer, got {len(offer)}.",
            })
    elif not isinstance(offer, str) or not offer.strip():
        findings.append({
            "code": "MISSING_CORE_FIELD",
            "message": "Missing non-empty 'offer' string.",
        })

    channel = data.get("distribution_channel")
    if not isinstance(channel, str) or not channel.strip():
        findings.append({
            "code": "MISSING_CORE_FIELD",
            "message": "Missing non-empty 'distribution_channel' string.",
        })

    next_cut = data.get("next_week_cut")
    if not isinstance(next_cut, str) or not next_cut.strip():
        findings.append({
            "code": "MISSING_CORE_FIELD",
            "message": "Missing 'next_week_cut' naming one task or distraction to drop.",
        })

    days = data.get("days")
    shipped_count = 0
    dist_count = 0
    feedback_count = 0

    if not isinstance(days, list) or len(days) != 7:
        findings.append({
            "code": "INCOMPLETE_WEEK",
            "message": f"Expected 7 daily entries in 'days', got {len(days) if isinstance(days, list) else 0}.",
        })
    else:
        seen_days: set[int] = set()
        for idx, entry in enumerate(days, start=1):
            if not isinstance(entry, dict):
                findings.append({
                    "code": "INVALID_DAY_ENTRY",
                    "message": f"Day entry #{idx} must be a JSON object.",
                })
                continue
            dnum = entry.get("day")
            if not isinstance(dnum, int) or dnum < 1 or dnum > 7 or dnum in seen_days:
                findings.append({
                    "code": "INCOMPLETE_WEEK",
                    "message": f"Day entry #{idx} has invalid or duplicate 'day' value: {dnum!r}.",
                })
            else:
                seen_days.add(dnum)
            if str(entry.get("shipped", "")).strip():
                shipped_count += 1
            dist_val = entry.get("distribution_actions", 0)
            fb_val = entry.get("feedback_loops", 0)
            if isinstance(dist_val, int) and dist_val > 0:
                dist_count += dist_val
            if isinstance(fb_val, int) and fb_val > 0:
                feedback_count += fb_val

        if shipped_count == 0:
            findings.append({
                "code": "ZERO_SHIPPED",
                "message": "Zero shipped artifacts logged across all 7 days.",
            })
        if dist_count == 0:
            findings.append({
                "code": "ZERO_DISTRIBUTION",
                "message": "Zero distribution actions logged (silent tinkering trap).",
            })
        if feedback_count == 0:
            findings.append({
                "code": "NO_FEEDBACK_LOOP",
                "message": "Zero direct feedback loops logged across the week.",
            })

    signals = data.get("traction_signals", [])
    if not isinstance(signals, list):
        findings.append({
            "code": "INVALID_SIGNALS",
            "message": "'traction_signals' must be a list of objects with 'kind' and 'evidence'.",
        })
    else:
        for i, sig in enumerate(signals, start=1):
            if not isinstance(sig, dict) or not str(sig.get("evidence", "")).strip():
                findings.append({
                    "code": "UNVERIFIED_SIGNAL",
                    "message": f"Traction signal #{i} is missing non-empty 'evidence'.",
                })

    return {
        "ok": len(findings) == 0,
        "summary": {
            "days_shipped": shipped_count,
            "distribution_actions": dist_count,
            "feedback_loops": feedback_count,
            "traction_signals": len(signals) if isinstance(signals, list) else 0,
        },
        "findings": findings,
    }


def run_self_test() -> int:
    good = {
        "offer": "Reusable agent workflow starter kit",
        "distribution_channel": "Public GitHub repo + weekly changelog thread",
        "next_week_cut": "Drop manual formatting of release notes",
        "days": [
            {"day": 1, "shipped": "Offer spec", "distribution_actions": 0, "feedback_loops": 0},
            {"day": 2, "shipped": "Starter CLI script", "distribution_actions": 0, "feedback_loops": 0},
            {"day": 3, "shipped": "Public README", "distribution_actions": 1, "feedback_loops": 0},
            {"day": 4, "shipped": "", "distribution_actions": 2, "feedback_loops": 3},
            {"day": 5, "shipped": "Fix from user feedback", "distribution_actions": 1, "feedback_loops": 1},
            {"day": 6, "shipped": "Automated check script", "distribution_actions": 0, "feedback_loops": 0},
            {"day": 7, "shipped": "Weekly scorecard", "distribution_actions": 1, "feedback_loops": 0},
        ],
        "traction_signals": [
            {"kind": "trial", "evidence": "3 external testers ran --self-test and replied with logs"},
        ],
    }
    res_good = validate_scorecard(good)
    assert res_good["ok"], f"Expected good scorecard to pass, got {res_good}"

    tinker = {
        "offer": ["Offer A", "Offer B"],
        "distribution_channel": "X",
        "next_week_cut": "",
        "days": [
            {"day": i, "shipped": "Tweaked code", "distribution_actions": 0, "feedback_loops": 0}
            for i in range(1, 8)
        ],
        "traction_signals": [],
    }
    res_tinker = validate_scorecard(tinker)
    codes = {f["code"] for f in res_tinker["findings"]}
    assert not res_tinker["ok"], "Expected tinkering scorecard to fail"
    assert {"OFFER_SPRAWL", "ZERO_DISTRIBUTION", "NO_FEEDBACK_LOOP", "MISSING_CORE_FIELD"} <= codes, codes

    unverified = dict(good)
    unverified["traction_signals"] = [{"kind": "revenue", "evidence": ""}]
    res_unv = validate_scorecard(unverified)
    assert any(f["code"] == "UNVERIFIED_SIGNAL" for f in res_unv["findings"]), res_unv

    print("SELF-TEST PASS (3/3 cases verified)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate a 7-day solo-operator weekly scorecard JSON file."
    )
    parser.add_argument("path", nargs="?", help="Path to weekly scorecard JSON file.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in self-tests.")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    if not args.path:
        parser.error("Provide a scorecard JSON path or --self-test.")

    raw = Path(args.path).read_text(encoding="utf-8")
    result = validate_scorecard(json.loads(raw))

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        status = "PASS" if result["ok"] else "FAIL"
        s = result["summary"]
        print(
            f"{status}: days_shipped={s['days_shipped']} "
            f"distribution={s['distribution_actions']} "
            f"feedback={s['feedback_loops']} "
            f"signals={s['traction_signals']}"
        )
        for f in result["findings"]:
            print(f"- [{f['code']}] {f['message']}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
