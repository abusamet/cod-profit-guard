# SPDX-License-Identifier: MIT
from dataclasses import replace

import pytest

from cod_profit_guard import (
    OrderInput,
    break_even_price,
    expected_profit,
    max_ad_cost_per_shipped_order,
    price_scenarios,
    recommended_price,
    return_rate_scenarios,
)


def base_order(**overrides):
    values = dict(
        selling_price=1200,
        product_cost=600,
        courier_delivery_cost=130,
        packaging_cost=30,
        delivery_charge_customer=130,
        cod_fee_percent=1,
        return_rate_percent=15,
        ad_cost_per_shipped_order=80,
    )
    values.update(overrides)
    return OrderInput(**values)


def test_break_even_price_yields_zero_expected_profit():
    order = base_order()
    price = break_even_price(order)
    assert expected_profit(replace(order, selling_price=price)) == pytest.approx(
        0, abs=1e-6
    )
    assert price < order.selling_price  # base order is profitable


def test_recommended_price_hits_target():
    order = base_order()
    price = recommended_price(order, 200)
    assert expected_profit(replace(order, selling_price=price)) == pytest.approx(
        200, abs=1e-6
    )


def test_recommended_price_rejects_negative_target():
    with pytest.raises(ValueError):
        recommended_price(base_order(), -1)


def test_break_even_impossible_at_full_returns():
    with pytest.raises(ValueError):
        break_even_price(base_order(return_rate_percent=100))


def test_higher_return_rate_raises_break_even_price():
    low = break_even_price(base_order(return_rate_percent=5))
    high = break_even_price(base_order(return_rate_percent=30))
    assert high > low


def test_max_ad_cost_moves_expected_profit_one_for_one():
    order = base_order()
    limit = max_ad_cost_per_shipped_order(order, target_expected_profit=100)
    variant = replace(order, ad_cost_per_shipped_order=limit)
    assert expected_profit(variant) == pytest.approx(100, abs=1e-6)


def test_max_ad_cost_negative_when_target_unreachable():
    order = base_order(selling_price=650)
    assert max_ad_cost_per_shipped_order(order, 500) < 0


def test_return_rate_scenarios_are_monotonic():
    scenarios = return_rate_scenarios(base_order(), [0, 10, 20, 30])
    profits = [s["expected_profit_per_shipped_order"] for s in scenarios]
    assert profits == sorted(profits, reverse=True)


def test_price_scenarios_are_monotonic():
    scenarios = price_scenarios(base_order(), [900, 1100, 1300])
    profits = [s["expected_profit_per_shipped_order"] for s in scenarios]
    assert profits == sorted(profits)
