# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Abu Samet Ibna Haque
"""COD Profit Guard: true cash-on-delivery profit, returns included."""

from .economics import Analysis, analyze, delivered_profit, expected_profit, return_profit
from .models import OrderInput
from .pricing import (
    break_even_price,
    max_ad_cost_per_shipped_order,
    price_scenarios,
    recommended_price,
    return_rate_scenarios,
)
from .report import analyze_csv, render_markdown, render_text

__version__ = "0.1.0"
__all__ = [
    "Analysis",
    "OrderInput",
    "analyze",
    "analyze_csv",
    "break_even_price",
    "delivered_profit",
    "expected_profit",
    "max_ad_cost_per_shipped_order",
    "price_scenarios",
    "recommended_price",
    "render_markdown",
    "render_text",
    "return_profit",
    "return_rate_scenarios",
]
