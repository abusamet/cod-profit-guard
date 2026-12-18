# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Abu Samet Ibna Haque
"""Command-line interface: analyze, price, scenarios, batch."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .economics import analyze
from .models import OrderInput
from .pricing import (
    break_even_price,
    max_ad_cost_per_shipped_order,
    price_scenarios,
    recommended_price,
    return_rate_scenarios,
)
from .report import analyze_csv, render_markdown, render_text


def _add_order_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--price", type=float, required=True,
                        help="selling price")
    parser.add_argument("--cost", type=float, required=True,
                        help="product cost")
    parser.add_argument("--courier", type=float, required=True,
                        help="courier delivery cost you pay")
    parser.add_argument("--packaging", type=float, default=0.0)
    parser.add_argument("--delivery-charge", type=float, default=0.0,
                        help="delivery charge shown to the customer")
    parser.add_argument("--cod-fee-percent", type=float, default=1.0)
    parser.add_argument("--return-rate", type=float, default=15.0,
                        help="percent of shipped parcels that come back")
    parser.add_argument("--return-courier", type=float, default=None,
                        help="return courier cost (default: same as --courier)")
    parser.add_argument("--damaged-loss", type=float, default=0.0,
                        help="average product value lost per return")
    parser.add_argument("--ad-cost", type=float, default=0.0,
                        help="ad spend per shipped order")
    parser.add_argument("--other-cost", type=float, default=0.0)


def _order_from(args: argparse.Namespace) -> OrderInput:
    return OrderInput(
        selling_price=args.price,
        product_cost=args.cost,
        courier_delivery_cost=args.courier,
        packaging_cost=args.packaging,
        delivery_charge_customer=args.delivery_charge,
        cod_fee_percent=args.cod_fee_percent,
        return_rate_percent=args.return_rate,
        return_courier_cost=args.return_courier,
        damaged_loss_per_return=args.damaged_loss,
        ad_cost_per_shipped_order=args.ad_cost,
        other_cost_per_shipped_order=args.other_cost,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cod-profit-guard",
        description="True COD profit per shipped order, returns included.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    analyze_parser = sub.add_parser("analyze", help="analyze one product")
    _add_order_args(analyze_parser)
    analyze_parser.add_argument("--format", choices=["text", "json", "markdown"],
                                default="text")
    analyze_parser.add_argument("--lang", choices=["en", "bn"], default="en")

    price_parser = sub.add_parser(
        "price", help="break-even and recommended price for a target profit")
    _add_order_args(price_parser)
    price_parser.add_argument("--target-profit", type=float, default=0.0,
                              help="target expected profit per shipped order")

    scenario_parser = sub.add_parser(
        "scenarios", help="expected profit across return rates and prices")
    _add_order_args(scenario_parser)
    scenario_parser.add_argument(
        "--return-rates", default="0,10,15,20,25,30",
        help="comma-separated return-rate percents")
    scenario_parser.add_argument(
        "--prices", default="",
        help="comma-separated selling prices (optional)")

    batch_parser = sub.add_parser("batch", help="analyze a CSV of products")
    batch_parser.add_argument("csv_file", help="path to CSV file")
    batch_parser.add_argument("--format", choices=["text", "json"],
                              default="text")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "batch":
            results = analyze_csv(Path(args.csv_file).read_text(encoding="utf-8"))
            if args.format == "json":
                print(json.dumps(results, indent=2))
            else:
                for row in results:
                    print(
                        f"{row['name']}: expected "
                        f"{row['expected_profit_per_shipped_order']:.2f} "
                        f"per shipped order, health {row['health']}, "
                        f"break-even price {row['break_even_price']:.2f}"
                    )
            return 0

        order = _order_from(args)
        if args.command == "analyze":
            if args.format == "json":
                payload = analyze(order).to_dict()
                payload["break_even_price"] = round(break_even_price(order), 2)
                payload["max_ad_cost_per_shipped_order"] = round(
                    max_ad_cost_per_shipped_order(order), 2)
                print(json.dumps(payload, indent=2))
            elif args.format == "markdown":
                print(render_markdown(order), end="")
            else:
                print(render_text(order, lang=args.lang))
        elif args.command == "price":
            print(json.dumps({
                "break_even_price": round(break_even_price(order), 2),
                "recommended_price": round(
                    recommended_price(order, args.target_profit), 2),
                "target_expected_profit": args.target_profit,
                "max_ad_cost_per_shipped_order": round(
                    max_ad_cost_per_shipped_order(
                        order, args.target_profit), 2),
            }, indent=2))
        elif args.command == "scenarios":
            rates = [float(x) for x in args.return_rates.split(",") if x.strip()]
            payload = {"return_rate_scenarios": return_rate_scenarios(order, rates)}
            if args.prices.strip():
                prices = [float(x) for x in args.prices.split(",") if x.strip()]
                payload["price_scenarios"] = price_scenarios(order, prices)
            print(json.dumps(payload, indent=2))
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
