# Experiment ledger — MEAFLOW-72

## Protected main
- Protected parent SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`
- Main strategy and MEAFLOW-52 are not modified by EXP-060.

## EXP-060 — stop-loss ROE grid
- Branch: `research/exp060-stop-loss-roe-grid`
- Status: implementation committed; workflow result pending.
- Tests: 1x; no stop baseline vs 5%, 10%, 15%, 20%, 30% position ROE stop-loss.
- Data: Binance Vision USD-M fundingRate + 1h markPriceKlines; 13 symbols; Jan 2023–Oct 2026.
- Costs: 5 bp commission + 2 bp slippage per side.
- Acceptance: both net return and hourly adverse-mark maximum drawdown must improve.
- Do not promote any in-sample result without chronological OOS validation.
