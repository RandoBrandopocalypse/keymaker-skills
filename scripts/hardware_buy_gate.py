#!/usr/bin/env python3
"""Zero-dependency hardware buy-vs-wait & resilience priority gate ([BK-12C]).
Enforces two hard rules before recommending any hardware or homelab purchase:
1. Verification: every price must carry a seller, http(s) URL, and check timestamp.
2. Resilience order: accounts (L0) and power (L1) come before gadgets (L2-L4).
All buy/wait verdicts are explicitly labeled as opinion with reasons.
"""
import argparse
import json
import pathlib
import sys
import tempfile

TIER_RANK = {"L0": 0, "L1": 1, "L2": 2, "L3": 3, "L4": 4}


def load_open_lower_tiers(state_path: str | None, item_tier: str) -> list[str]:
    if not state_path:
        return []
    p = pathlib.Path(state_path)
    if not p.exists():
        return []
    data = json.loads(p.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("checks", [])
    item_rank = TIER_RANK[item_tier]
    blockers = []
    for row in items:
        tier = str(row.get("tier", "")).upper()
        if tier in TIER_RANK and TIER_RANK[tier] < min(item_rank, 2) and not row.get("done", False):
            blockers.append(f"{tier}:{row.get('id', 'unknown')}")
    return blockers


def evaluate(
    name: str,
    tier: str,
    price: float | None,
    target: float | None,
    seller: str,
    url: str,
    checked_at: str,
    readiness_state: str | None = None,
) -> dict:
    reasons = []
    if not seller.strip() or not (url.startswith("http://") or url.startswith("https://")) or not checked_at.strip() or price is None or price <= 0:
        return {
            "item": name,
            "tier": tier,
            "verdict": "UNVERIFIED_LISTING",
            "verdict_type": "opinion",
            "reasons": ["Missing verified live price, seller, http(s) URL, or check timestamp."],
        }

    blockers = load_open_lower_tiers(readiness_state, tier)
    if blockers:
        return {
            "item": name,
            "tier": tier,
            "price": price,
            "target": target,
            "seller": seller,
            "url": url,
            "checked_at": checked_at,
            "verdict": "WAIT_LOWER_TIER_OPEN",
            "verdict_type": "opinion",
            "reasons": [f"Accounts (L0) and power (L1) come before {tier} hardware; open blockers: {', '.join(blockers)}"],
        }

    if target is not None and target > 0:
        pct_under = (target - price) / target * 100.0
        if pct_under >= 20.0:
            verdict = "BUY_RARE_DEAL"
            reasons.append(f"${price:,.2f} is {pct_under:.1f}% under target ${target:,.2f} (>=20% rare-deal threshold).")
        elif price <= target:
            verdict = "BUY_HIT_TARGET"
            reasons.append(f"${price:,.2f} meets or beats target ${target:,.2f}.")
        else:
            verdict = "WAIT_ABOVE_TARGET"
            reasons.append(f"${price:,.2f} is above target ${target:,.2f} by ${price - target:,.2f}.")
    else:
        verdict = "REVIEW_NO_TARGET"
        reasons.append(f"Verified at ${price:,.2f} ({seller}); set a target price before buying.")

    return {
        "item": name,
        "tier": tier,
        "price": price,
        "target": target,
        "seller": seller,
        "url": url,
        "checked_at": checked_at,
        "verdict": verdict,
        "verdict_type": "opinion",
        "reasons": reasons,
    }


def run_self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        st = pathlib.Path(td) / "state.json"
        st.write_text(json.dumps([{"id": "L0_keys", "tier": "L0", "done": False}]), encoding="utf-8")

        r1 = evaluate("Homelab Rig", "L4", 4299.0, 4500.0, "Vendor", "https://example.test/rig", "2026-11-27T04:30:00-06:00", str(st))
        assert r1["verdict"] == "WAIT_LOWER_TIER_OPEN", r1

        r2 = evaluate("Mystery GPU", "L3", None, 500.0, "", "", "")
        assert r2["verdict"] == "UNVERIFIED_LISTING", r2

        st.write_text(json.dumps([{"id": "L0_keys", "tier": "L0", "done": True}, {"id": "L1_ups", "tier": "L1", "done": True}]), encoding="utf-8")
        r3 = evaluate("Used UPS", "L1", 75.0, 100.0, "Seller", "https://example.test/ups", "2026-11-27T04:30:00-06:00", str(st))
        assert r3["verdict"] == "BUY_RARE_DEAL", r3

        r4 = evaluate("Mini Server", "L4", 650.0, 500.0, "Seller", "https://example.test/mini", "2026-11-27T04:30:00-06:00", str(st))
        assert r4["verdict"] == "WAIT_ABOVE_TARGET", r4

    print(json.dumps({"status": "ok", "mode": "self-test", "cases": 4}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Hardware buy-vs-wait & resilience priority gate.")
    ap.add_argument("--name", default="", help="Hardware item name")
    ap.add_argument("--tier", choices=list(TIER_RANK.keys()), default="L4", help="Resilience tier (L0 accounts, L1 power, L2 backup/mesh, L3 local AI, L4 gadgets)")
    ap.add_argument("--price", type=float, default=None, help="Verified live price in USD")
    ap.add_argument("--target", type=float, default=None, help="Target buy price in USD")
    ap.add_argument("--seller", default="", help="Seller name")
    ap.add_argument("--url", default="", help="Verified listing URL")
    ap.add_argument("--checked-at", default="", help="ISO timestamp when listing was verified")
    ap.add_argument("--readiness-state", default=None, help="Optional outage_readiness_check.py JSON state file")
    ap.add_argument("--self-test", action="store_true", help="Run offline self-test")
    args = ap.parse_args()

    if args.self_test:
        return run_self_test()

    res = evaluate(args.name, args.tier, args.price, args.target, args.seller, args.url, args.checked_at, args.readiness_state)
    print(json.dumps(res, indent=2))
    return 0 if res["verdict"].startswith("BUY_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
