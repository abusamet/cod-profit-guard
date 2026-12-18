# SPDX-License-Identifier: MIT
import pytest

from cod_profit_guard import OrderInput, analyze, delivered_profit, return_profit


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


def test_delivered_profit_counts_cod_fee_on_collected_amount():
    # collected 1330, COD fee 13.30, costs 600+30+130+80=840
    assert delivered_profit(base_order()) == pytest.approx(1330 - 13.3 - 840)


def test_return_profit_is_negative_and_burns_both_way_courier():
    # packaging 30 + courier out 130 + courier back 130 + ad 80
    assert return_profit(base_order()) == pytest.approx(-370)


def test_return_courier_defaults_to_delivery_cost():
    order = base_order(return_courier_cost=None)
    assert order.effective_return_courier_cost == 130


def test_free_return_courier_is_respected():
    order = base_order(return_courier_cost=0)
    assert return_profit(order) == pytest.approx(-240)


def test_expected_profit_weights_both_outcomes():
    result = analyze(base_order())
    expected = 0.85 * 476.7 + 0.15 * -370
    assert result.expected_profit_per_shipped_order == pytest.approx(expected)
    assert result.expected_profit_per_100_shipped == pytest.approx(expected * 100)


def test_zero_return_rate_means_expected_equals_delivered():
    result = analyze(base_order(return_rate_percent=0))
    assert result.expected_profit_per_shipped_order == pytest.approx(
        result.delivered_profit
    )


def test_full_return_rate_means_expected_equals_return_loss():
    result = analyze(base_order(return_rate_percent=100))
    assert result.expected_profit_per_shipped_order == pytest.approx(
        result.return_loss
    )
    assert result.health == "critical"


def test_health_bands():
    assert analyze(base_order()).health in {"watch", "healthy"}
    losing = analyze(base_order(selling_price=700))
    assert losing.expected_profit_per_shipped_order < 0
    assert losing.health == "critical"


def test_warnings_flag_underpriced_delivery_and_zero_ad_cost():
    result = analyze(base_order(delivery_charge_customer=60,
                                ad_cost_per_shipped_order=0))
    joined = " ".join(result.warnings)
    assert "does not cover the courier cost" in joined
    assert "Ad cost" in joined


def test_high_return_rate_warning():
    result = analyze(base_order(return_rate_percent=30))
    assert any("25%" in w for w in result.warnings)


def test_damaged_loss_reduces_return_profit():
    order = base_order(damaged_loss_per_return=100)
    assert return_profit(order) == pytest.approx(-470)


@pytest.mark.parametrize(
    "overrides",
    [
        {"selling_price": 0},
        {"selling_price": -5},
        {"product_cost": -1},
        {"cod_fee_percent": 100},
        {"cod_fee_percent": -1},
        {"return_rate_percent": 101},
        {"return_rate_percent": -1},
        {"return_courier_cost": -10},
    ],
)
def test_invalid_inputs_raise(overrides):
    with pytest.raises(ValueError):
        base_order(**overrides)


def test_to_dict_rounds_and_lists_warnings():
    data = analyze(base_order()).to_dict()
    assert isinstance(data["warnings"], list)
    assert data["collected_from_customer"] == 1330.0
