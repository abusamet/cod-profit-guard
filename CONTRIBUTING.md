# Contributing

Thanks for helping COD sellers price honestly.

1. Fork the repo and create a feature branch.
2. Keep the zero-dependency rule: standard library only at runtime.
3. Add or update tests in `tests/` for every maths change; expected values
   must be hand-checkable, not copied from the implementation's output.
4. Run `python -m pytest -q` and the CLI smoke test from the README.
5. Open a pull request describing the seller problem your change solves.

Sample data must be obviously fictional. Never commit a real seller's
prices, courier contract, or customer data.
