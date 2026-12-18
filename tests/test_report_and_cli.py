# SPDX-License-Identifier: MIT
import json

import pytest

from cod_profit_guard import OrderInput, analyze_csv, render_markdown, render_text
from cod_profit_guard.cli import main

ORDER = OrderInput(
    selling_price=1200,
    product_cost=600,
    courier_delivery_cost=130,
    packaging_cost=30,
    delivery_charge_customer=130,
    return_rate_percent=15,
    ad_cost_per_shipped_order=80,
)

ANALYZE_ARGS = [
    "analyze", "--price", "1200", "--cost", "600", "--courier", "130",
    "--packaging", "30", "--delivery-charge", "130",
    "--return-rate", "15", "--ad-cost", "80",
]


def test_render_text_english():
    text = render_text(ORDER)
    assert "Expected profit per shipped order" in text
    assert "Break-even selling price" in text


def test_render_text_bangla():
    text = render_text(ORDER, lang="bn")
    assert "প্রত্যাশিত লাভ" in text


def test_render_text_rejects_unknown_language():
    with pytest.raises(ValueError):
        render_text(ORDER, lang="fr")


def test_render_markdown_has_table():
    markdown = render_markdown(ORDER)
    assert "| Metric | Value |" in markdown
    assert "Health:" in markdown


def test_analyze_csv_happy_path():
    csv_text = (
        "name,selling_price,product_cost,courier_delivery_cost,"
        "delivery_charge_customer,return_rate_percent\n"
        "Fictional Tee,1200,600,130,130,15\n"
        "Fictional Mug,650,300,70,70,10\n"
    )
    results = analyze_csv(csv_text)
    assert [r["name"] for r in results] == ["Fictional Tee", "Fictional Mug"]
    assert all("break_even_price" in r for r in results)


def test_analyze_csv_missing_required_column():
    with pytest.raises(ValueError, match="missing required columns"):
        analyze_csv("name,selling_price\nTee,1200\n")


def test_analyze_csv_bad_number_names_the_row():
    csv_text = (
        "selling_price,product_cost,courier_delivery_cost\n"
        "1200,600,fast\n"
    )
    with pytest.raises(ValueError, match="row 2"):
        analyze_csv(csv_text)


def test_cli_analyze_json(capsys):
    assert main(ANALYZE_ARGS + ["--format", "json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["health"] in {"watch", "healthy"}
    assert payload["break_even_price"] > 0


def test_cli_analyze_text_bangla(capsys):
    assert main(ANALYZE_ARGS + ["--lang", "bn"]) == 0
    assert "বিশ্লেষণ" in capsys.readouterr().out


def test_cli_price(capsys):
    args = ["price"] + ANALYZE_ARGS[1:] + ["--target-profit", "200"]
    assert main(args) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["recommended_price"] > payload["break_even_price"]


def test_cli_scenarios(capsys):
    args = ["scenarios"] + ANALYZE_ARGS[1:] + ["--prices", "1000,1200"]
    assert main(args) == 0
    payload = json.loads(capsys.readouterr().out)
    assert len(payload["return_rate_scenarios"]) == 6
    assert len(payload["price_scenarios"]) == 2


def test_cli_batch(tmp_path, capsys):
    csv_file = tmp_path / "products.csv"
    csv_file.write_text(
        "name,selling_price,product_cost,courier_delivery_cost\n"
        "Fictional Tee,1200,600,130\n",
        encoding="utf-8",
    )
    assert main(["batch", str(csv_file), "--format", "json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload[0]["name"] == "Fictional Tee"


def test_cli_invalid_input_returns_2(capsys):
    args = ["analyze", "--price", "-5", "--cost", "600", "--courier", "130"]
    assert main(args) == 2
    assert "error:" in capsys.readouterr().err
