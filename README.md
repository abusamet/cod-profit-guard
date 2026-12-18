<p align="center">
  <img src="assets/banner.svg" alt="COD Profit Guard" width="100%">
</p>

<h1 align="center">COD Profit Guard</h1>

<p align="center"><strong>True cash-on-delivery profit per shipped order — courier, COD fee, returns and ad cost included.</strong></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-c9a227.svg" alt="License: MIT"></a>
  <a href="https://github.com/abusamet/cod-profit-guard/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/abusamet/cod-profit-guard/ci.yml?branch=main&label=CI" alt="CI"></a>
  <img src="https://img.shields.io/badge/Version-0.1.0-12294d.svg" alt="Version 0.1.0">
  <img src="https://img.shields.io/badge/Python-3.10%2B-12294d.svg" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/PRs-Welcome-c9a227.svg" alt="PRs Welcome">
</p>

## Why This Exists

A COD seller who buys at ৳600 and sells at ৳1,200 often counts ৳600 profit.
That number ignores the courier charge, the COD fee the courier keeps, the
packaging, the ad spend behind the order — and the parcels that come back,
which earn nothing and still burn courier charges both ways. In Bangladesh
F-commerce, where most orders are cash on delivery and a meaningful share of
parcels return, pricing on *delivered* orders quietly loses money.

COD Profit Guard prices on **shipped** orders instead. It blends the
delivered outcome and the returned outcome by your real return rate, then
solves backwards for the break-even price, a target-profit price, and the
maximum ad cost an order can carry.

## Key Features

- **Expected profit per shipped order** — delivered and returned outcomes
  weighted by return rate, plus profit per 100 shipped orders.
- **Exact break-even and recommended prices** — closed-form inverse solve,
  no iteration, no guessing.
- **Max ad cost per shipped order** — the ceiling before a product stops
  hitting your target profit.
- **Scenario tables** — expected profit across return rates and prices.
- **Batch CSV analysis** — audit a whole product list in one command.
- **Health rating and warnings** — `critical` / `risky` / `watch` /
  `healthy`, with the biggest leaks named (underpriced delivery charge,
  high returns, missing ad cost).
- **English and Bangla reports**, JSON and Markdown output.
- **Zero dependencies** — Python 3.10+ standard library only, library + CLI.

## Architecture

<p align="center">
  <img src="assets/architecture.svg" alt="COD Profit Guard architecture" width="100%">
</p>

Flow: `OrderInput` (validated, typed) → delivered outcome and returned
outcome → probability-weighted expected profit → health rating, warnings,
and the inverse pricing solvers. The CLI (`analyze`, `price`, `scenarios`,
`batch`) and the importable library share the same core maths in
`cod_profit_guard/economics.py` and `cod_profit_guard/pricing.py`.

## Quick Start

No installation needed — clone and run:

```bash
git clone https://github.com/abusamet/cod-profit-guard.git
cd cod-profit-guard
python -m cod_profit_guard analyze --price 1200 --cost 600 --courier 130 \
  --packaging 30 --delivery-charge 130 --return-rate 15 --ad-cost 80
```

Output:

```text
COD Profit Guard analysis
Collected from customer: 1330.00
COD fee kept by courier: 13.30
Profit if delivered: 476.70
Profit if returned: -370.00
Expected profit per shipped order: 349.70
Expected profit per 100 shipped orders: 34969.50
Margin (% of selling price): 29.14
Health: healthy
Break-even selling price: 784.44
Max ad cost per shipped order (break-even): 429.70
```

Bangla report: add `--lang bn`. Machine-readable: add `--format json`.

Find the price that earns a target profit per shipped order:

```bash
python -m cod_profit_guard price --price 1200 --cost 600 --courier 130 \
  --packaging 30 --delivery-charge 130 --return-rate 15 --ad-cost 80 \
  --target-profit 200
```

Audit a product list (sample data is fictional):

```bash
python -m cod_profit_guard batch examples/products.csv
```

```text
Fictional Cotton Tee: expected 349.70 per shipped order, health healthy, break-even price 784.44
Fictional Ceramic Mug: expected 241.00 per shipped order, health healthy, break-even price 382.22
Fictional Sneakers: expected 433.68 per shipped order, health healthy, break-even price 1888.39
```

Use it as a library:

```python
from cod_profit_guard import OrderInput, analyze, break_even_price

order = OrderInput(
    selling_price=1200, product_cost=600, courier_delivery_cost=130,
    packaging_cost=30, delivery_charge_customer=130,
    return_rate_percent=15, ad_cost_per_shipped_order=80,
)
print(analyze(order).expected_profit_per_shipped_order)  # 349.695
print(break_even_price(order))                            # 784.44...
```

Run the tests:

```bash
pip install pytest
python -m pytest -q
```

## Agentic Prompts & Automation

The `prompts/` directory ships ready-to-use material for AI agents:

- [`prompts/system_agent.md`](prompts/system_agent.md) — a system prompt
  for a COD pricing advisor agent that collects inputs, runs this tool,
  and never invents courier rates or return rates.
- [`prompts/automation_workflow.md`](prompts/automation_workflow.md) — a
  weekly margin-check workflow: batch-analyze the catalog, flag
  `critical`/`risky` products, solve target prices, re-check before ads.

## Honest Limitations

- This is a deterministic calculator, not a forecast. Results are only as
  good as your real return rate, courier contract, and ad cost inputs.
- It models one parcel at a time: no weight slabs, zone tables, VAT,
  negotiated discounts, or courier payout delays. Enter the effective
  per-parcel numbers from your own contract.
- Returned goods are assumed resellable unless you set
  `--damaged-loss`. Monthly fixed costs (rent, salaries) are not included;
  add them via `--other-cost` per shipped order if you want them counted.
- Not published on PyPI; run from a clone as shown above.

## Roadmap

- Courier zone/weight-slab presets the seller can override.
- Sensitivity report as a shareable Markdown/HTML file.
- Optional MCP server wrapper so agents can call the solvers as tools.

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).
Please keep the zero-dependency rule and add tests for new maths.

## License

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 Abu Samet Ibna Haque.
