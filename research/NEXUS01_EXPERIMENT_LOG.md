# NEXUS-01 independent strategy experiment log

## EXP-NX01-001 — volatility-compression breakout v1

- Status: implementation updated for live USD-M exchange filters and historical funding-rate cash flows; backtest NOT EXECUTED. The isolated runner trigger was attempted via the existing research pipeline, but GitHub returned no workflow run for commit `62be6c7ba63c4e9132b0d4d3c7b1d5bab9aa8730`. No performance metrics are claimed.
- Branch: `research/nexus01-breakout-v1`; created from the completed research ledger head `b791cc32b2cd6b695c7b6da6926b4e5b07a1e10f`. No MEAFLOW72, MEAFLOW-52 or Fixed13 branch is used as the strategy base.
- Strategy is independently specified: 5-minute volatility compression (Bollinger bandwidth in trailing 288 bars at/below its rolling 20th percentile), then close breaks prior 20-bar high/low, volume exceeds prior 20-bar mean by 1.5x, and direction agrees with completed 1-hour EMA50.
- Execution: signal at bar close, entry at next available 5-minute open; one portfolio position at a time; ATR14 initial stop at 2x ATR; trailing stop at 2.5x ATR; no averaging down; risk budget 1% equity per trade; notional capped at 3x equity.
- Markets: BTCUSDT, ETHUSDT, SOLUSDT USD-M perpetuals; Binance Vision monthly 5m klines, Jan 2024 through Oct 2026 (exclusive end 2026-11-01).
- Costs: 5 bp taker commission and 2 bp slippage each way; historical funding cash flows are now fetched from Binance USD-M funding history. At entry, quantity is rounded down to the live MARKET_LOT_SIZE/LOT_SIZE step and orders below live minQty/MIN_NOTIONAL are skipped; the run records exchange filters and skip count. Initial equity 100 USDT.
- Validation: chronological development period 2024-2025; untouched 2026 period reported separately. No parameter optimization in this first run.
- Intended output: `research-results/nexus01_breakout_v1.json`; GitHub Actions artifact `nexus01-breakout-v1` (not produced because no run started).
- Required report: final equity, net return, 5-minute adverse-mark max drawdown, trade count, win rate, profit factor, monthly returns, best/worst month, 2026 OOS trade count/results.
- Acceptance: a high return alone is insufficient. Reject if accounting/data integrity fails, OOS collapses, or drawdown/liquidation risk is unacceptable. 10x monthly is an aspirational research target, not a promised or assumed outcome.
- Model limitations: 5m OHLC cannot resolve intrabar ordering; stop fill is approximated at stop price plus adverse slippage; no exact Binance liquidation engine; single-position simulation. No live deployment or promotion.
