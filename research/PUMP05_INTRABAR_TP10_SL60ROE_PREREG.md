# PUMP-05 hourly-close entry, TP +10% price, SL -60% ROE (3x)

## Status
Updated preregistration after the user's execution-timing and target clarification. Separate research branch; does not alter MEAFLOW72, PUMP-03, or PUMP-04. The branch name contains the legacy "intrabar" label; this experiment is NOT intrabar-entry.

## Frozen execution and risk rules
- Starting account equity: 100 USDT.
- Preserve PUMP-01's four signal conditions and first false-to-true episode logic on completed 1-hour candles.
- Signal is confirmed only at the hourly candle close. Enter at the next hourly candle open, with adverse entry slippage; never fill retrospectively at the signal candle close.
- Long only, 3x leverage, isolated-margin approximation.
- Use 70% of current equity as isolated margin per trade; notional = margin × 3.
- Take profit: +10% underlying price move from modeled entry fill.
- Stop loss: -60% nominal ROE at 3x, equivalent to -20% underlying price move from modeled entry fill (ROE = price return × leverage before fees/funding). Fees and slippage mean realized account loss will not be exactly 60% ROE.
- One global open position; skip signals while open; no pyramiding.
- Taker fee 5 bps per side; adverse slippage 10 bps per side.
- If TP and SL are both touched in the same hourly candle, resolve SL first. If a candle opens beyond a level, use the open price with adverse slippage; otherwise fill at the touched level with adverse slippage.
- No funding, liquidation engine/maintenance tiers, partial fills, market-impact model, or time stop. Close at TP/SL or end of symbol archive.
- Development: 2024–2025. OOS: Jan–Oct 2026.
- Report signal count, executed/skipped trades, net return, hourly adverse-mark max DD, wins, profit factor, TP/SL/data-end counts, development/OOS separately, data coverage and failures.

## Data and validity
- Use Binance USD-M Futures monthly 1-hour kline archives, same universe and signal formula as PUMP-01/PUMP-04.
- The entry timestamp is the next candle's open; entry candle high/low may trigger TP/SL after entry.
- Use a deterministic symbol ordering and deterministic signal tie-breaker.
- State archive gaps, missing monthly files, failed downloads, and any accounting limitations. Do not label results live-executable or liquidation-safe.
