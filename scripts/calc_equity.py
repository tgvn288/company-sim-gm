#!/usr/bin/env python3
"""Calculate post-money valuation and new investor ownership."""

from __future__ import annotations

import argparse
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def parse_decimal(value: str, name: str) -> Decimal:
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError(f"{name} must be a number: {value}") from exc
    if number < 0:
        raise argparse.ArgumentTypeError(f"{name} must be non-negative: {value}")
    return number


def fmt_decimal(value: Decimal) -> str:
    if value == value.to_integral_value():
        return str(value.quantize(Decimal("1")))
    return format(value.normalize(), "f")


def fmt_percent(share: Decimal) -> str:
    percent = (share * Decimal("100")).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
    if percent == percent.to_integral_value():
        return f"{percent.quantize(Decimal('1'))}%"
    return f"{format(percent.normalize(), 'f')}%"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Calculate financing dilution.")
    parser.add_argument("--pre", required=True, help="Pre-money valuation.")
    parser.add_argument("--investment", required=True, help="Investment amount.")
    args = parser.parse_args()

    pre = parse_decimal(args.pre, "--pre")
    investment = parse_decimal(args.investment, "--investment")
    post = pre + investment
    if post == 0:
        parser.error("--pre + --investment must be greater than 0")

    share = investment / post
    founder_remaining = Decimal("1") - share

    print(f"pre_money_valuation={fmt_decimal(pre)}")
    print(f"investment_amount={fmt_decimal(investment)}")
    print(f"post_money_valuation={fmt_decimal(post)}")
    print(f"new_investor_share={fmt_decimal(share)}")
    print(f"new_investor_share_percent={fmt_percent(share)}")
    print(f"existing_holders_remaining_share={fmt_decimal(founder_remaining)}")
    print(f"existing_holders_remaining_share_percent={fmt_percent(founder_remaining)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
