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

## EXP-061 — matched stop-loss / take-profit / leverage grid
- Branch: `research/exp061-stop-takeprofit-leverage-grid`
- Base: isolated EXP-060 research branch; protected strategy parent remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Status: implementation committed; workflow pending.
- Matrix: 1x and 3x; same-leverage no-SL/no-TP controls; SL-only 5/10/15% ROE; TP-only 10/30% ROE; all six combined SL x TP pairs.
- Data: Binance Vision USD-M fundingRate + 1h markPriceKlines; same 13-symbol universe; Jan 2023–Oct 2026.
- Costs: 5 bp one-way commission + 2 bp one-way slippage.
- Execution: liquidation check first; SL uses adverse hourly extreme; TP uses favorable hourly extreme; SL wins if both touched in same hourly candle.
- Acceptance: compare each candidate to baseline at the same leverage; both net return and hourly adverse-mark maximum drawdown must improve.
- No candidate promotion without chronological OOS and accounting audit.
