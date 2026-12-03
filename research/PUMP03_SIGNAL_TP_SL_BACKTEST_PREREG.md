# PUMP-03 — Signal TP / fixed SL leveraged execution backtest

Status: PARAMETERS FROZEN — IMPLEMENTATION RUNNING
Branch: `research/pump02-universe-controls`
Protected MEAFLOW72 main SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`
Research-only; do not modify MEAFLOW72 main or protected archives.

## Frozen user-requested rules (2026-12-03)
- Starting account equity: 100 USDT.
- Long entry when the unchanged PUMP-01 watch rule first transitions false -> true.
- Entry at the next hourly candle open, after the signal is observable.
- Take-profit: +20% price move from actual entry fill.
- Stop-loss: -3% price move from actual entry fill.
- Leverage: 3x isolated-margin assumption.
- Margin allocated to each accepted trade: 70% of current account equity; notional = margin × 3.
- Portfolio constraint: one global open position at a time. Any new signal while a position is open is skipped. This operationalizes the 70%-per-trade rule without silently exceeding account equity via concurrent positions.
- No pyramiding, no live orders.

## Execution model
- Data: Binance Vision USD-M 1h klines, 2024-01 through 2026-10, full point-in-time archive universe.
- Trigger: first hourly close where unchanged PUMP-01 watch rule turns true.
- Entry: following hourly open. If the following hour is unavailable, signal is not tradable.
- Taker fee assumption: 5 bps per side.
- Slippage assumption: 10 bps per side, adverse to the position.
- TP/SL trigger levels are calculated from the actual entry fill. Exit fill includes adverse slippage.
- Long positions only (PUMP-01 is being tested as an upside-pump signal).
- OHLC ambiguity: if TP and SL are both touched in one hourly candle, assume SL first; count ambiguous bars.
- If a candle opens through SL, exit at its open less adverse slippage. If it opens through TP, exit at its open less adverse slippage.
- Account PnL is based on leveraged notional, less entry/exit fees. Margin is collateral, not multiplied again.
- Funding is omitted because this run does not yet integrate a verified historical funding-rate series. Results are therefore net of assumed fees/slippage but not funding.
- If data ends while a trade is open, force-close at final available close and report separately.
- Account equity is marked hourly while a position is open; max drawdown is calculated from marked-to-market account equity, not just closed trades.

## Reporting
Report universe coverage, signals, accepted trades, skipped-while-open signals, TP/SL/forced exits, ambiguous bars, win rate, gross/net PnL, final equity, net return, profit factor, max adverse-mark drawdown, average/median hold time, and development (2024–2025) / OOS (2026-01–2026-10) closed-trade summaries. Also report assumptions and limitations.

This is a test of PUMP-01 only, not MEAFLOW72. No result can be promoted to MEAFLOW72.
