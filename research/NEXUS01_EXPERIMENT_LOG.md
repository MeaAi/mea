# NEXUS-01 independent strategy experiment log

## EXP-NX01-001 — volatility-compression breakout v1

- Status: first backtest executed and rejected; corrected execution-cost/minimum-order version is queued for a second run. First-run commit: `9654514fcceed1a627217a3d1da09d30b80097d1`; Actions run `46940817687`; artifact `15639952678`.
- Branch: `research/nexus01-breakout-v1`; created from the completed research ledger head `b791cc32b2cd6b695c7b6da6926b4e5b07a1e10f`. No MEAFLOW72, MEAFLOW-52 or Fixed13 branch is used as the strategy base.
- Strategy is independently specified: 5-minute volatility compression (Bollinger bandwidth in trailing 288 bars at/below its rolling 20th percentile), then close breaks prior 20-bar high/low, volume exceeds prior 20-bar mean by 1.5x, and direction agrees with completed 1-hour EMA50.
- Execution: signal at bar close, entry at next available 5-minute open; one portfolio position at a time; ATR14 initial stop at 2x ATR; trailing stop at 2.5x ATR; no averaging down; risk budget 1% equity per trade; notional capped at 3x equity.
- Markets: BTCUSDT, ETHUSDT, SOLUSDT USD-M perpetuals; Binance Vision monthly 5m klines, Jan 2024 through Oct 2026 (exclusive end 2026-11-01).
- Costs: 5 bp taker commission and 2 bp slippage each way; historical funding cash flows are now fetched from Binance USD-M funding history. At entry, quantity is rounded down to the live MARKET_LOT_SIZE/LOT_SIZE step and orders below live minQty/MIN_NOTIONAL are skipped; the run records exchange filters and skip count. Initial equity 100 USDT.
- Validation: chronological development period 2024-2025; untouched 2026 period reported separately. No parameter optimization in this first run.
- Intended output: `research-results/nexus01_breakout_v1.json`; GitHub Actions artifact `nexus01-breakout-v1` (not produced because no run started).
- EXP-NX01-001 first-run result (100 USDT, 2024-01-01 to 2026-10-31): final equity `0.00000098 USDT`; net return `-99.999999%`; max drawdown `-99.999999%`; 4,909 trades; win rate `22.306%`; profit factor `0.5359`; best month `-20.1949%`; worst month `-56.5041%`; no month reached 10x. Rejected. The first run used 5 bp taker fee + 2 bp slippage each way, but did NOT include historical funding or live exchange minQty/minNotional rules. It is not a fully realistic exchange-executable result.
- Corrected implementation commit `25e5ceb928ec29fac86543af130e4817d2741bec`: fetches USD-M exchange filters and historical funding, rounds quantity down to market lot step, skips below-minimum orders, includes funding cash flows, and reports 2026 OOS equity/return/DD. This corrected version has not yet been run.
- Required report: final equity, net return, 5-minute adverse-mark max drawdown, trade count, win rate, profit factor, monthly returns, best/worst month, 2026 OOS trade count/results.
- Acceptance: a high return alone is insufficient. Reject if accounting/data integrity fails, OOS collapses, or drawdown/liquidation risk is unacceptable. 10x monthly is an aspirational research target, not a promised or assumed outcome.
- Model limitations: 5m OHLC cannot resolve intrabar ordering; stop fill is approximated at stop price plus adverse slippage; no exact Binance liquidation engine; single-position simulation. No live deployment or promotion.
