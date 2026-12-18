# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Abu Samet Ibna Haque
"""Core COD unit-economics maths.

The key idea: a cash-on-delivery order has two outcomes. A delivered
parcel earns the collected cash minus every cost; a returned parcel
earns nothing and still burns packaging, courier both ways, and the ad
spend that produced the order. Expected profit per *shipped* order is
the probability-weighted blend of the two.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

from .models import OrderInput


@dataclass(frozen=True)
class Analysis:
    collected_from_customer: float
    cod_fee: float
    delivered_profit: float
    return_loss: float  # negative number: profit of a returned parcel
    expected_profit_per_shipped_order: float
    expected_profit_per_100_shipped: float
    margin_percent_of_price: float
    health: str  # critical | risky | watch | healthy
    warnings: tuple[str, ...]

    def to_dict(self) -> dict:
        data = asdict(self)
        data["warnings"] = list(self.warnings)
        return {key: _round(value) for key, value in data.items()}


def _round(value):
    if isinstance(value, float):
        return round(value, 2)
    return value


def _fixed_delivered_cost(order: OrderInput) -> float:
    return (
        order.product_cost
        + order.packaging_cost
        + order.courier_delivery_cost
        + order.ad_cost_per_shipped_order
        + order.other_cost_per_shipped_order
    )


def delivered_profit(order: OrderInput) -> float:
    collected = order.selling_price + order.delivery_charge_customer
    cod_fee = collected * order.cod_fee_rate
    return collected - cod_fee - _fixed_delivered_cost(order)


def return_profit(order: OrderInput) -> float:
    """Profit (negative) when the parcel comes back unsold."""
    return -(
        order.packaging_cost
        + order.courier_delivery_cost
        + order.effective_return_courier_cost
        + order.damaged_loss_per_return
        + order.ad_cost_per_shipped_order
        + order.other_cost_per_shipped_order
    )


def expected_profit(order: OrderInput) -> float:
    r = order.return_rate
    return (1 - r) * delivered_profit(order) + r * return_profit(order)


def health_rating(expected: float, margin_percent: float) -> str:
    if expected <= 0:
        return "critical"
    if margin_percent < 5:
        return "risky"
    if margin_percent < 12:
        return "watch"
    return "healthy"


def analyze(order: OrderInput) -> Analysis:
    collected = order.selling_price + order.delivery_charge_customer
    cod_fee = collected * order.cod_fee_rate
    delivered = delivered_profit(order)
    returned = return_profit(order)
    expected = expected_profit(order)
    margin = expected / order.selling_price * 100

    warnings: list[str] = []
    if expected <= 0:
        warnings.append(
            "Expected profit per shipped order is zero or negative: "
            "this price loses money once returns are counted."
        )
    if delivered > 0 and expected < delivered * 0.5:
        warnings.append(
            "Returns and fees erase more than half of the delivered-order profit."
        )
    if order.delivery_charge_customer < order.courier_delivery_cost:
        warnings.append(
            "The delivery charge shown to the customer does not cover the "
            "courier cost; the difference comes out of product margin."
        )
    if order.return_rate_percent >= 25:
        warnings.append(
            "Return rate is 25% or higher: order confirmation quality, "
            "not price, is probably the biggest lever."
        )
    if order.ad_cost_per_shipped_order == 0:
        warnings.append(
            "Ad cost per shipped order is 0; if you run ads, add it or "
            "profit will be overstated."
        )

    return Analysis(
        collected_from_customer=collected,
        cod_fee=cod_fee,
        delivered_profit=delivered,
        return_loss=returned,
        expected_profit_per_shipped_order=expected,
        expected_profit_per_100_shipped=expected * 100,
        margin_percent_of_price=margin,
        health=health_rating(expected, margin),
        warnings=tuple(warnings),
    )
