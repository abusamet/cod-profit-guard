# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Abu Samet Ibna Haque
"""Inverse pricing: what price (or ad budget) makes the maths work?"""

from __future__ import annotations

from dataclasses import replace

from .economics import expected_profit, return_profit
from .models import OrderInput


def _solve_price(order: OrderInput, target_expected_profit: float) -> float:
    """Selling price at which expected profit equals the target.

    Expected profit is linear in price, so this is exact, not iterative.
    """
    r = order.return_rate
    if r >= 1:
        raise ValueError("no price works when every parcel is returned")
    fixed = (
        order.product_cost
        + order.packaging_cost
        + order.courier_delivery_cost
        + order.ad_cost_per_shipped_order
        + order.other_cost_per_shipped_order
    )
    # expected = (1-r) * [(P + D)(1-c) - fixed] + r * return_profit
    needed_collected_after_fee = fixed + (
        target_expected_profit - r * return_profit(order)
    ) / (1 - r)
    price = needed_collected_after_fee / (1 - order.cod_fee_rate)
    return price - order.delivery_charge_customer


def break_even_price(order: OrderInput) -> float:
    """Minimum selling price for expected profit of exactly zero."""
    return _solve_price(order, 0.0)


def recommended_price(order: OrderInput, target_expected_profit: float) -> float:
    """Selling price that yields the target expected profit per shipped order."""
    if target_expected_profit < 0:
        raise ValueError("target_expected_profit must be >= 0")
    return _solve_price(order, target_expected_profit)


def max_ad_cost_per_shipped_order(
    order: OrderInput, target_expected_profit: float = 0.0
) -> float:
    """Highest ad cost per shipped order that still hits the target.

    Ad spend is paid on every shipped order, delivered or returned, so
    expected profit falls one-for-one with it. A negative result means
    the target is unreachable even with free ads.
    """
    return (
        order.ad_cost_per_shipped_order
        + expected_profit(order)
        - target_expected_profit
    )


def return_rate_scenarios(
    order: OrderInput, rates_percent: list[float]
) -> list[dict]:
    """Expected profit at several return rates, everything else fixed."""
    scenarios = []
    for rate in rates_percent:
        variant = replace(order, return_rate_percent=rate)
        scenarios.append(
            {
                "return_rate_percent": rate,
                "expected_profit_per_shipped_order": round(
                    expected_profit(variant), 2
                ),
            }
        )
    return scenarios


def price_scenarios(order: OrderInput, prices: list[float]) -> list[dict]:
    """Expected profit at several selling prices, everything else fixed."""
    scenarios = []
    for price in prices:
        variant = replace(order, selling_price=price)
        scenarios.append(
            {
                "selling_price": price,
                "expected_profit_per_shipped_order": round(
                    expected_profit(variant), 2
                ),
            }
        )
    return scenarios
