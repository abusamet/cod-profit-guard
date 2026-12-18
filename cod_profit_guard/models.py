# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Abu Samet Ibna Haque
"""Typed input model for COD order economics."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class OrderInput:
    """All money values are in the same currency unit (e.g. BDT taka).

    ``return_courier_cost`` defaults to ``courier_delivery_cost`` when left
    as ``None`` (the parcel travels back at the same rate it went out).
    ``damaged_loss_per_return`` is the average product value lost on a
    returned parcel (0 when returned goods are always resellable).
    """

    selling_price: float
    product_cost: float
    courier_delivery_cost: float
    packaging_cost: float = 0.0
    delivery_charge_customer: float = 0.0
    cod_fee_percent: float = 1.0
    return_rate_percent: float = 15.0
    return_courier_cost: float | None = None
    damaged_loss_per_return: float = 0.0
    ad_cost_per_shipped_order: float = 0.0
    other_cost_per_shipped_order: float = 0.0

    def __post_init__(self) -> None:
        money_fields = (
            "selling_price",
            "product_cost",
            "courier_delivery_cost",
            "packaging_cost",
            "delivery_charge_customer",
            "damaged_loss_per_return",
            "ad_cost_per_shipped_order",
            "other_cost_per_shipped_order",
        )
        for name in money_fields:
            value = getattr(self, name)
            if value < 0:
                raise ValueError(f"{name} must be >= 0, got {value}")
        if self.selling_price == 0:
            raise ValueError("selling_price must be > 0")
        if self.return_courier_cost is not None and self.return_courier_cost < 0:
            raise ValueError("return_courier_cost must be >= 0")
        if not 0 <= self.cod_fee_percent < 100:
            raise ValueError("cod_fee_percent must be in [0, 100)")
        if not 0 <= self.return_rate_percent <= 100:
            raise ValueError("return_rate_percent must be in [0, 100]")

    @property
    def effective_return_courier_cost(self) -> float:
        if self.return_courier_cost is None:
            return self.courier_delivery_cost
        return self.return_courier_cost

    @property
    def return_rate(self) -> float:
        return self.return_rate_percent / 100.0

    @property
    def cod_fee_rate(self) -> float:
        return self.cod_fee_percent / 100.0
