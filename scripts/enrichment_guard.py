#!/usr/bin/env python3
"""Pre-call budget and privacy gate for paid people/contact enrichment APIs.

Blocks personal PII fields (personal email, personal phone, home address) by default
and enforces a hard per-run USD spend cap (default 0.0 = zero spend without explicit opt-in).

Exit codes:
  0 = ALLOW
  2 = BLOCK_PRIVACY
  3 = BLOCK_BUDGET
"""
from __future__ import annotations

import argparse
import json
import sys

BLOCKED_PERSONAL_FIELDS = {
    "personal_email",
    "personal_phone",
    "mobile_phone",
    "home_address",
    "ssn",
    "dob",
}

ALLOWED_WORK_FIELDS = {
    "name",
    "title",
    "company",
    "work_email",
    "linkedin_url",
    "company_domain",
}


def evaluate_request(
    profiles: int,
    unit_cost_usd: float,
    fields: list[str],
    max_spend_usd: float = 0.0,
    owner_approved_personal_pii: bool = False,
) -> dict:
    norm_fields = [f.strip().lower() for f in fields if f.strip()]
    personal_hits = sorted(f for f in norm_fields if f in BLOCKED_PERSONAL_FIELDS)
    unknown_fields = sorted(
        f for f in norm_fields if f not in BLOCKED_PERSONAL_FIELDS and f not in ALLOWED_WORK_FIELDS
    )
    est_cost = round(max(0, profiles) * max(0.0, unit_cost_usd), 4)

    if personal_hits and not owner_approved_personal_pii:
        return {
            "decision": "BLOCK_PRIVACY",
            "exit_code": 2,
            "estimated_cost_usd": est_cost,
            "blocked_fields": personal_hits,
            "reason": "Personal contact/PII enrichment is blocked by default; use published business contacts only.",
        }

    if est_cost > max_spend_usd:
        return {
            "decision": "BLOCK_BUDGET",
            "exit_code": 3,
            "estimated_cost_usd": est_cost,
            "max_spend_usd": max_spend_usd,
            "reason": f"Estimated spend ({est_cost} USD) exceeds cap ({max_spend_usd} USD); owner approval required.",
        }

    return {
        "decision": "ALLOW",
        "exit_code": 0,
        "estimated_cost_usd": est_cost,
        "max_spend_usd": max_spend_usd,
        "fields": norm_fields,
        "unknown_fields": unknown_fields,
        "reason": "Within budget cap and business-contact privacy scope.",
    }


def self_test() -> int:
    # 1. Default blocks personal phone/email
    r1 = evaluate_request(10, 0.07, ["name", "personal_phone", "personal_email"], max_spend_usd=5.0)
    assert r1["decision"] == "BLOCK_PRIVACY" and r1["exit_code"] == 2, r1

    # 2. Default 0.0 cap blocks any paid call even for work fields
    r2 = evaluate_request(10, 0.07, ["name", "work_email"], max_spend_usd=0.0)
    assert r2["decision"] == "BLOCK_BUDGET" and r2["exit_code"] == 3, r2

    # 3. Free public work-contact lookup passes at 0.0 cap
    r3 = evaluate_request(25, 0.0, ["name", "title", "company", "work_email"], max_spend_usd=0.0)
    assert r3["decision"] == "ALLOW" and r3["exit_code"] == 0, r3

    # 4. Paid work-contact call within explicit cap passes
    r4 = evaluate_request(10, 0.07, ["name", "company", "work_email"], max_spend_usd=1.0)
    assert r4["decision"] == "ALLOW" and r4["estimated_cost_usd"] == 0.7, r4

    print(json.dumps({"self_test": "PASS", "cases": 4}))
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Budget and privacy gate for paid people/contact enrichment APIs.")
    p.add_argument("--self-test", action="store_true", help="Run built-in unit checks.")
    p.add_argument("--profiles", type=int, default=0, help="Number of profiles to enrich.")
    p.add_argument("--unit-cost", type=float, default=0.0, help="Cost per matched profile in USD.")
    p.add_argument("--max-spend", type=float, default=0.0, help="Maximum approved USD spend (default 0.0).")
    p.add_argument(
        "--fields",
        default="name,title,company,work_email",
        help="Comma-separated requested fields.",
    )
    p.add_argument(
        "--owner-approved-personal-pii",
        action="store_true",
        help="Explicit opt-in only when owner approved personal PII scope.",
    )
    args = p.parse_args(argv)

    if args.self_test:
        return self_test()

    fields = [f.strip() for f in args.fields.split(",") if f.strip()]
    res = evaluate_request(
        profiles=args.profiles,
        unit_cost_usd=args.unit_cost,
        fields=fields,
        max_spend_usd=args.max_spend,
        owner_approved_personal_pii=args.owner_approved_personal_pii,
    )
    print(json.dumps(res, indent=2))
    return int(res["exit_code"])


if __name__ == "__main__":
    raise SystemExit(main())
