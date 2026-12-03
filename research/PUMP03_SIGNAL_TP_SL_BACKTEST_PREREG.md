# PUMP-03 — Signal TP / fixed SL leveraged execution backtest

Status: SPECIFICATION RECORDED — TP DEFINITION REQUIRED BEFORE EXECUTION
Branch: `research/pump02-universe-controls`
Protected MEAFLOW72 main SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`
This is a research-only simulation. Do not modify MEAFLOW72 main, MEAFLOW-52 archive, Fixed13 archive, or prior experiment branches.

## User-requested execution parameters (2026-12-03)
- Starting account equity: 100 USDT.
- Margin allocated per new trade: 70% of current available account equity (initially 70 USDT).
- Leverage: 3x isolated position assumption; initial position notional = allocated margin × 3 (initially 210 USDT).
- Stop-loss: adverse price move of 3% from entry, in the trade direction.
- Take-profit: use the TP level explicitly produced by the signal. The existing PUMP-01 watch rule currently has no explicit TP field/price. Do not silently substitute an event-label threshold or invent a target. The exact TP source/meaning must be confirmed before the backtest.
- No overlapping positions per symbol; simultaneous positions across different symbols and the account-level 70%-of-equity allocation rule must be specified/implemented deterministically. If total required margin exceeds available equity, skip the later signal and log the reason.
- No live orders or deployment.

## Data and execution assumptions
- Use the verified Binance Vision USD-M 1h historical candles already used in PUMP-02 / PUMP-02 signal-MAE.
- Signal timestamp: first hourly candle close where the unchanged PUMP-01 watch rule transitions false -> true.
- Entry: next hourly candle open after the signal is observable (not the signal candle close and never a retrospective low).
- Evaluate TP and SL using subsequent candle OHLC. If TP and SL are both touched within the same 1h candle and intrabar ordering is unavailable, apply conservative SL-first ordering and report ambiguous-bar count.
- Close any position at the end of available data; report such forced exits separately.
- Include taker fees on entry and exit, plus a documented slippage assumption; funding must be included if reliable historical funding data can be retrieved, otherwise explicitly report it as omitted and do not label results fully net.
- Account PnL = price PnL on leveraged notional less costs; account equity updates after each closed trade. Margin is collateral, not an additional PnL multiplier.
- Report both price return and account-equity return; hourly adverse-mark account drawdown must be calculated from marked-to-market equity, including unrealized losses.
- Report trade count, skipped signals, win rate, TP/SL/timeout exits, gross/net PnL, final equity, max adverse-mark drawdown, profit factor, exposure, and chronological development/OOS results.
- This is not a MEAFLOW72 test and cannot be promoted to main strategy.

## Gate before running
The user must clarify what “signal TP” means for PUMP-01. Its recorded watch rule contains no take-profit price or target field. Possible event labels (+20%, +50%, +100%, +200%) are study labels, not signal-generated TP orders; they must not be substituted without explicit confirmation.
