#!/usr/bin/env python3
"""Deterministic deal-stacking, out-the-door cost, and fake-sale calculator (SM-MONEY)."""

from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Iterable

CENT = Decimal("0.01")
HUNDRED = Decimal("100")


def to_decimal(value: str | float | int | Decimal, label: str) -> Decimal:
    try:
        dec = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"Invalid decimal for {label}: {value!r}") from exc
    if not dec.is_finite():
        raise ValueError(f"Non-finite value for {label}: {value!r}")
    return dec


def round_cent(amount: Decimal) -> Decimal:
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)


def compute_deal(
    *,
    sale_price: Decimal,
    list_price: Decimal | None = None,
    typical_90d: Decimal | None = None,
    pct_offs: Iterable[Decimal] = (),
    flat_offs: Iterable[Decimal] = (),
    shipping: Decimal = Decimal("0"),
    tax_pct: Decimal = Decimal("0"),
    cashback_pct: Decimal = Decimal("0"),
    credit_value: Decimal = Decimal("0"),
) -> dict[str, object]:
    if sale_price < 0:
        raise ValueError("sale_price must be >= 0")
    if list_price is not None and list_price < 0:
        raise ValueError("list_price must be >= 0")
    if typical_90d is not None and typical_90d <= 0:
        raise ValueError("typical_90d must be > 0")
    if shipping < 0 or credit_value < 0:
        raise ValueError("shipping and credit_value must be >= 0")
    if tax_pct < 0 or tax_pct > HUNDRED:
        raise ValueError("tax_pct must be between 0 and 100")
    if cashback_pct < 0 or cashback_pct > HUNDRED:
        raise ValueError("cashback_pct must be between 0 and 100")

    subtotal = sale_price
    for pct in pct_offs:
        if pct < 0 or pct > HUNDRED:
            raise ValueError(f"pct_off out of range 0..100: {pct}")
        subtotal = subtotal * (HUNDRED - pct) / HUNDRED
    for flat in flat_offs:
        if flat < 0:
            raise ValueError(f"flat_off must be >= 0: {flat}")
        subtotal -= flat
    subtotal = max(Decimal("0"), round_cent(subtotal))

    tax_amount = round_cent(subtotal * tax_pct / HUNDRED)
    out_the_door = round_cent(subtotal + shipping + tax_amount)
    cashback_amount = round_cent(subtotal * cashback_pct / HUNDRED)
    effective_net = max(Decimal("0"), round_cent(out_the_door - cashback_amount - credit_value))

    claimed_pct = None
    if list_price is not None and list_price > 0:
        claimed_pct = round_cent((list_price - sale_price) / list_price * HUNDRED)

    real_savings_vs_typical = None
    real_pct_vs_typical = None
    fake_sale_flag = False
    verdict = "UNVERIFIED_BASELINE"

    if typical_90d is not None:
        real_savings_vs_typical = round_cent(typical_90d - effective_net)
        real_pct_vs_typical = round_cent(real_savings_vs_typical / typical_90d * HUNDRED)
        if sale_price >= typical_90d and (claimed_pct is not None and claimed_pct >= Decimal("10")):
            fake_sale_flag = True
        if fake_sale_flag and real_pct_vs_typical < Decimal("5"):
            verdict = "FAKE_SALE"
        elif real_pct_vs_typical >= Decimal("15"):
            verdict = "REAL_DEAL"
        elif real_pct_vs_typical >= Decimal("5"):
            verdict = "MODEST_DEAL"
        else:
            verdict = "SKIP_OR_WAIT"

    return {
        "sale_price": f"{round_cent(sale_price):.2f}",
        "list_price": f"{round_cent(list_price):.2f}" if list_price is not None else None,
        "typical_90d": f"{round_cent(typical_90d):.2f}" if typical_90d is not None else None,
        "subtotal_after_coupons": f"{subtotal:.2f}",
        "tax_amount": f"{tax_amount:.2f}",
        "shipping": f"{round_cent(shipping):.2f}",
        "out_the_door": f"{out_the_door:.2f}",
        "cashback_amount": f"{cashback_amount:.2f}",
        "credit_value": f"{round_cent(credit_value):.2f}",
        "effective_net": f"{effective_net:.2f}",
        "claimed_discount_pct": f"{claimed_pct:.2f}" if claimed_pct is not None else None,
        "real_savings_vs_typical": (
            f"{real_savings_vs_typical:.2f}" if real_savings_vs_typical is not None else None
        ),
        "real_discount_pct_vs_typical": (
            f"{real_pct_vs_typical:.2f}" if real_pct_vs_typical is not None else None
        ),
        "fake_sale_flag": fake_sale_flag,
        "verdict": verdict,
    }


def run_self_test() -> int:
    fake = compute_deal(
        list_price=Decimal("200.00"),
        sale_price=Decimal("149.99"),
        typical_90d=Decimal("145.00"),
        tax_pct=Decimal("8.25"),
    )
    assert fake["fake_sale_flag"] is True, fake
    assert fake["verdict"] == "FAKE_SALE", fake

    stacked = compute_deal(
        list_price=Decimal("120.00"),
        sale_price=Decimal("100.00"),
        typical_90d=Decimal("95.00"),
        pct_offs=[Decimal("15"), Decimal("10")],
        flat_offs=[Decimal("5.00")],
        shipping=Decimal("0"),
        tax_pct=Decimal("8.25"),
        cashback_pct=Decimal("5"),
        credit_value=Decimal("5.00"),
    )
    assert stacked["subtotal_after_coupons"] == "71.50", stacked
    assert stacked["tax_amount"] == "5.90", stacked
    assert stacked["out_the_door"] == "77.40", stacked
    assert stacked["cashback_amount"] == "3.58", stacked
    assert stacked["effective_net"] == "68.82", stacked
    assert stacked["verdict"] == "REAL_DEAL", stacked

    no_base = compute_deal(sale_price=Decimal("40.00"), flat_offs=[Decimal("10.00")])
    assert no_base["verdict"] == "UNVERIFIED_BASELINE", no_base
    assert no_base["effective_net"] == "30.00", no_base

    rejected = False
    try:
        compute_deal(sale_price=Decimal("-1"))
    except ValueError:
        rejected = True
    assert rejected, "negative sale_price must fail"

    print("SELF-TEST PASS (4/4)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Compute stacked coupon subtotals, out-the-door cost, effective net cost, and fake-sale verdict."
    )
    parser.add_argument("--sale-price", help="Current listed sale price.")
    parser.add_argument("--list-price", help="Crossed-out MSRP or advertised list price.")
    parser.add_argument("--typical-90d", help="Verified 90-day typical street price.")
    parser.add_argument(
        "--pct-off",
        action="append",
        default=[],
        help="Sequential percentage coupon (repeatable, e.g. --pct-off 15 --pct-off 10).",
    )
    parser.add_argument(
        "--flat-off",
        action="append",
        default=[],
        help="Flat currency coupon applied after percentage coupons (repeatable).",
    )
    parser.add_argument("--shipping", default="0", help="Shipping cost (default: 0).")
    parser.add_argument("--tax-pct", default="0", help="Sales tax percentage (default: 0).")
    parser.add_argument("--cashback-pct", default="0", help="Portal/card cashback percentage (default: 0).")
    parser.add_argument("--credit-value", default="0", help="Store credit or gift-card value earned (default: 0).")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in verification suite.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.self_test:
        return run_self_test()
    if not args.sale_price:
        parser.error("--sale-price is required unless --self-test is passed.")

    result = compute_deal(
        sale_price=to_decimal(args.sale_price, "sale_price"),
        list_price=to_decimal(args.list_price, "list_price") if args.list_price else None,
        typical_90d=to_decimal(args.typical_90d, "typical_90d") if args.typical_90d else None,
        pct_offs=[to_decimal(v, "pct_off") for v in args.pct_off],
        flat_offs=[to_decimal(v, "flat_off") for v in args.flat_off],
        shipping=to_decimal(args.shipping, "shipping"),
        tax_pct=to_decimal(args.tax_pct, "tax_pct"),
        cashback_pct=to_decimal(args.cashback_pct, "cashback_pct"),
        credit_value=to_decimal(args.credit_value, "credit_value"),
    )

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(
            f"{result['verdict']}: subtotal={result['subtotal_after_coupons']} "
            f"otd={result['out_the_door']} net={result['effective_net']} "
            f"fake_sale={result['fake_sale_flag']}"
        )
        if result["real_discount_pct_vs_typical"] is not None:
            print(
                f"vs_90d_typical: savings={result['real_savings_vs_typical']} "
                f"({result['real_discount_pct_vs_typical']}%)"
            )
    return 0 if result["verdict"] != "FAKE_SALE" else 2


if __name__ == "__main__":
    sys.exit(main())
