# Automation workflow: weekly COD margin check

A repeatable workflow for a seller (or an AI agent acting for one) to catch
products that quietly lose money once returns are counted.

## Inputs

- A CSV like `examples/products.csv`: one row per product with the current
  price, product cost, courier cost, delivery charge, COD fee percent,
  last month's real return rate, and ad cost per shipped order.
- Update the return rate monthly from courier statements:
  `returned parcels / shipped parcels × 100`.

## Steps

1. Run the batch analysis:

   ```bash
   python -m cod_profit_guard batch products.csv --format json > report.json
   ```

2. Flag every product whose `health` is `critical` or `risky`.
3. For each flagged product, run the price solver with a target profit
   (for example 15% of the current price):

   ```bash
   python -m cod_profit_guard price --price <P> --cost <C> --courier <K> \
     --delivery-charge <D> --return-rate <R> --ad-cost <A> \
     --target-profit <T>
   ```

4. Decide per product: raise price to the recommended level, cut ad spend
   below `max_ad_cost_per_shipped_order`, fix the delivery charge so it
   covers the courier cost, or drop the product.
5. Re-run the batch after changes and confirm no product is `critical`
   before the next ad campaign.
6. Schedule steps 1–2 weekly (cron, Task Scheduler, or an agent routine)
   and alert the seller only when a product changes health band.

## Guardrails

- Sample data must stay fictional; never commit a real seller's CSV.
- Courier rates and COD fees change — re-check them against the current
  contract before acting on a recommendation.
- This workflow advises on pricing only; it does not place orders, message
  customers, or change ad accounts.
