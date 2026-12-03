# PUMP-05 intrabar signal, TP +10% price, SL -60% ROE (3x)

## Status
Pre-registered before implementation/run. Separate research branch; does not alter MEAFLOW72, PUMP-03, or PUMP-04.

## Frozen interpretation
- Starting account equity: 100 USDT.
- Preserve PUMP-01's four signal conditions and first false-to-true episode logic.
- Evaluate conditions during a developing hourly candle using 1-minute Binance USD-M futures klines; do not wait for the hourly candle close.
- Signal is only known after a 1-minute candle closes. Enter at the next 1-minute candle open (with adverse entry slippage). This is the earliest causal entry available from 1-minute OHLC data and should normally remain inside the same hourly candle. Do not use signal-minute pre-entry high/low for exits.
- Long only, 3x leverage, isolated-margin approximation.
- Use 70% of current equity as isolated margin per trade; notional = margin × 3.
- TP remains +10% underlying price move from actual modeled entry fill.
- SL is -60% nominal ROE at 3x, converted to -20% underlying price move from actual modeled entry fill (ROE = price return × leverage, before fees/funding). Fees and slippage can make realized account/margin loss differ from exactly 60%.
- One global open position; skip signals while open; no pyramiding.
- Taker fee 5 bps per side; adverse slippage 10 bps per side.
- Same 1-minute candle touches TP and SL: SL first. Gap through a level: use candle open with adverse slippage.
- No funding, liquidation engine/maintenance tiers, partial fills, market-impact model, or time stop. Close at TP/SL or end of symbol archive.
- Development: 2024–2025. OOS: Jan–Oct 2026.
- Report signal count, executed/skipped trades, net return, hourly adverse-mark max DD, wins, PF, TP/SL/data-end counts, development/OOS separately, data coverage and failures.

## Data and validity
Hourly OHLC cannot establish when within an hour the conditions first become true. Use 1-minute data to evaluate intrahour state. The exact signal uses only information available by the 1-minute candle close; entry is next minute open. If the next minute is outside the same hour, that signal does not qualify as same-hour entry and must be counted separately rather than silently filled.
