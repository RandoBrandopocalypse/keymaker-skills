#!/usr/bin/env python3
"""Score whether a paid SaaS/app subscription is worth replacing with a 1-hour
personal build or an open-source drop-in (Money stall). Zero deps."""

import argparse
import json
import sys


def score_app(
    name: str,
    monthly_cost: float,
    build_hours: float,
    hourly_value: float,
    maintenance_risk: str,
    features_needed: int,
    seats: int = 1,
    oss_alternative: str = "",
) -> dict:
    seats = max(1, int(seats))
    total_monthly = round(monthly_cost * seats, 2)
    annual_cost = round(total_monthly * 12.0, 2)
    build_cost_equiv = round(build_hours * hourly_value, 2)
    payback_months = round((build_cost_equiv / total_monthly), 1) if total_monthly > 0 else 999.0

    risk_norm = maintenance_risk.lower()
    risk_penalty = {"low": 0, "medium": 20, "high": 45}.get(risk_norm, 20)
    scope_penalty = max(0, (features_needed - 3) * 10)
    raw_score = 100 - risk_penalty - scope_penalty - min(40, int(payback_months * 4))
    score = max(0, min(100, raw_score))

    oss_clean = oss_alternative.strip()
    if risk_norm == "high":
        verdict = "KEEP_PAID"
    elif oss_clean and score >= 55:
        verdict = "USE_OSS_DROP_IN"
    elif score >= 65 and build_hours <= 2.0:
        verdict = "REPLACE_NOW"
    elif score >= 40:
        verdict = "BUILD_PROTOTYPE_FIRST"
    else:
        verdict = "KEEP_PAID"

    return {
        "app": name,
        "seats": seats,
        "monthly_cost_per_seat": monthly_cost,
        "monthly_cost": total_monthly,
        "annual_cost": annual_cost,
        "build_hours": build_hours,
        "payback_months": payback_months,
        "maintenance_risk": risk_norm,
        "features_needed": features_needed,
        "oss_alternative": oss_clean or None,
        "score": score,
        "verdict": verdict,
    }


def self_test() -> int:
    r1 = score_app("Simple Tracker", 20.0, 1.0, 25.0, "low", 2)
    r2 = score_app("Complex Enterprise Suite", 10.0, 12.0, 25.0, "high", 9)
    r3 = score_app(
        "DocuSign Team PDF Signing",
        45.0,
        2.0,
        25.0,
        "medium",
        3,
        seats=15,
        oss_alternative="Documenso / OpenSign",
    )
    r4 = score_app(
        "Regulated E-Sign Audit Vault",
        45.0,
        2.0,
        25.0,
        "high",
        3,
        seats=15,
        oss_alternative="Documenso / OpenSign",
    )
    assert r1["verdict"] == "REPLACE_NOW", f"Expected REPLACE_NOW, got {r1}"
    assert r2["verdict"] == "KEEP_PAID", f"Expected KEEP_PAID, got {r2}"
    assert r3["annual_cost"] == 8100.0 and r3["verdict"] == "USE_OSS_DROP_IN", f"Expected USE_OSS_DROP_IN (8100 USD/yr), got {r3}"
    assert r4["verdict"] == "KEEP_PAID", f"Expected KEEP_PAID on high compliance risk, got {r4}"
    print("SELF_TEST_PASS")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(
        description="Score a paid app/SaaS for a 1-hour personal build or open-source drop-in."
    )
    p.add_argument("--name", help="App or subscription name")
    p.add_argument("--monthly-cost", type=float, default=0.0, help="Monthly subscription cost per seat")
    p.add_argument("--seats", type=int, default=1, help="Number of paid seats (default: 1)")
    p.add_argument("--build-hours", type=float, default=1.0, help="Estimated setup or build time in hours")
    p.add_argument("--hourly-value", type=float, default=25.0, help="User time value per hour")
    p.add_argument("--risk", choices=["low", "medium", "high"], default="low", help="Maintenance/compliance risk")
    p.add_argument("--features", type=int, default=2, help="Count of core features actually used")
    p.add_argument("--oss-alternative", default="", help="Vetted free/open-source drop-in if one exists")
    p.add_argument("--self-test", action="store_true", help="Run built-in assertions and exit")
    args = p.parse_args()

    if args.self_test:
        return self_test()
    if not args.name:
        p.error("--name is required unless --self-test is passed")

    result = score_app(
        args.name,
        args.monthly_cost,
        args.build_hours,
        args.hourly_value,
        args.risk,
        args.features,
        seats=args.seats,
        oss_alternative=args.oss_alternative,
    )
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
