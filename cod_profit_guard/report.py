# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Abu Samet Ibna Haque
"""Human-readable reports (English and Bangla) and batch CSV analysis."""

from __future__ import annotations

import csv
import io

from .economics import Analysis, analyze
from .models import OrderInput
from .pricing import break_even_price, max_ad_cost_per_shipped_order

_LABELS = {
    "en": {
        "title": "COD Profit Guard analysis",
        "collected": "Collected from customer",
        "cod_fee": "COD fee kept by courier",
        "delivered": "Profit if delivered",
        "returned": "Profit if returned",
        "expected": "Expected profit per shipped order",
        "per100": "Expected profit per 100 shipped orders",
        "margin": "Margin (% of selling price)",
        "health": "Health",
        "break_even": "Break-even selling price",
        "max_ad": "Max ad cost per shipped order (break-even)",
        "warnings": "Warnings",
    },
    "bn": {
        "title": "COD Profit Guard বিশ্লেষণ",
        "collected": "ক্রেতার কাছ থেকে সংগ্রহ",
        "cod_fee": "কুরিয়ারের COD ফি",
        "delivered": "ডেলিভারি হলে লাভ",
        "returned": "রিটার্ন হলে লাভ/ক্ষতি",
        "expected": "প্রতি পাঠানো অর্ডারে প্রত্যাশিত লাভ",
        "per100": "প্রতি ১০০ অর্ডারে প্রত্যাশিত লাভ",
        "margin": "মার্জিন (বিক্রয়মূল্যের %)",
        "health": "অবস্থা",
        "break_even": "ব্রেক-ইভেন বিক্রয়মূল্য",
        "max_ad": "সর্বোচ্চ বিজ্ঞাপন খরচ (প্রতি অর্ডার, ব্রেক-ইভেন)",
        "warnings": "সতর্কতা",
    },
}


def render_text(order: OrderInput, lang: str = "en") -> str:
    if lang not in _LABELS:
        raise ValueError(f"unsupported lang: {lang} (use en or bn)")
    labels = _LABELS[lang]
    result: Analysis = analyze(order)
    lines = [
        labels["title"],
        f"{labels['collected']}: {result.collected_from_customer:.2f}",
        f"{labels['cod_fee']}: {result.cod_fee:.2f}",
        f"{labels['delivered']}: {result.delivered_profit:.2f}",
        f"{labels['returned']}: {result.return_loss:.2f}",
        f"{labels['expected']}: {result.expected_profit_per_shipped_order:.2f}",
        f"{labels['per100']}: {result.expected_profit_per_100_shipped:.2f}",
        f"{labels['margin']}: {result.margin_percent_of_price:.2f}",
        f"{labels['health']}: {result.health}",
        f"{labels['break_even']}: {break_even_price(order):.2f}",
        f"{labels['max_ad']}: {max_ad_cost_per_shipped_order(order):.2f}",
    ]
    if result.warnings:
        lines.append(f"{labels['warnings']}:")
        lines.extend(f"- {warning}" for warning in result.warnings)
    return "\n".join(lines)


def render_markdown(order: OrderInput) -> str:
    result = analyze(order)
    rows = [
        ("Collected from customer", result.collected_from_customer),
        ("COD fee kept by courier", result.cod_fee),
        ("Profit if delivered", result.delivered_profit),
        ("Profit if returned", result.return_loss),
        ("Expected profit per shipped order",
         result.expected_profit_per_shipped_order),
        ("Expected profit per 100 shipped orders",
         result.expected_profit_per_100_shipped),
        ("Margin (% of selling price)", result.margin_percent_of_price),
        ("Break-even selling price", break_even_price(order)),
        ("Max ad cost per shipped order (break-even)",
         max_ad_cost_per_shipped_order(order)),
    ]
    lines = [
        "# COD Profit Guard analysis",
        "",
        f"Health: **{result.health}**",
        "",
        "| Metric | Value |",
        "| --- | ---: |",
    ]
    lines.extend(f"| {name} | {value:.2f} |" for name, value in rows)
    if result.warnings:
        lines.extend(["", "## Warnings", ""])
        lines.extend(f"- {warning}" for warning in result.warnings)
    return "\n".join(lines) + "\n"


_NUMERIC_COLUMNS = (
    "selling_price",
    "product_cost",
    "courier_delivery_cost",
    "packaging_cost",
    "delivery_charge_customer",
    "cod_fee_percent",
    "return_rate_percent",
    "return_courier_cost",
    "damaged_loss_per_return",
    "ad_cost_per_shipped_order",
    "other_cost_per_shipped_order",
)
_REQUIRED_COLUMNS = ("selling_price", "product_cost", "courier_delivery_cost")


def analyze_csv(text: str) -> list[dict]:
    """Analyze one product per CSV row.

    Required columns: selling_price, product_cost, courier_delivery_cost.
    Optional: name plus any other OrderInput field. Empty cells use the
    model defaults.
    """
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None:
        raise ValueError("CSV has no header row")
    missing = [c for c in _REQUIRED_COLUMNS if c not in reader.fieldnames]
    if missing:
        raise ValueError(f"CSV missing required columns: {', '.join(missing)}")

    results = []
    for index, row in enumerate(reader, start=2):
        kwargs = {}
        for column in _NUMERIC_COLUMNS:
            raw = (row.get(column) or "").strip()
            if raw:
                try:
                    kwargs[column] = float(raw)
                except ValueError as exc:
                    raise ValueError(
                        f"row {index}: {column} is not a number: {raw!r}"
                    ) from exc
        order = OrderInput(**kwargs)
        result = analyze(order)
        results.append(
            {
                "name": (row.get("name") or f"row-{index}").strip(),
                "expected_profit_per_shipped_order": round(
                    result.expected_profit_per_shipped_order, 2
                ),
                "delivered_profit": round(result.delivered_profit, 2),
                "return_loss": round(result.return_loss, 2),
                "margin_percent_of_price": round(
                    result.margin_percent_of_price, 2
                ),
                "health": result.health,
                "break_even_price": round(break_even_price(order), 2),
            }
        )
    return results
