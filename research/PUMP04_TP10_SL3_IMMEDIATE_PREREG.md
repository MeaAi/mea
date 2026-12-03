# PUMP-04 — TP10 / SL3 immediate-at-signal-close execution test

Status: FROZEN — awaiting historical run
Branch: `research/pump04-tp10-sl3-immediate`
Parent research branch: `research/pump02-universe-controls`
Protected MEAFLOW72 main SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`

## Frozen parameters
- Same unchanged PUMP-01 watch rule and full historical Binance USD-M USDT 1h archive universe as PUMP-03.
- Starting equity: 100 USDT.
- Long entry immediately when the hourly signal becomes observable at the signal candle close. Modeled entry is signal candle close plus 10 bps adverse slippage.
- TP: +10% price move from actual modeled entry fill.
- SL: -3% price move from actual modeled entry fill.
- Leverage: 3x isolated-margin assumption.
- Margin allocation: 70% of current account equity per accepted trade; notional = margin × 3.
- One global open position; skip all signals while it is open; no pyramiding.
- Fees: 5 bps taker fee per side. Slippage: 10 bps adverse per side.
- Evaluate TP/SL from the next hourly candle onward; exclude signal candle's pre-entry high/low.
- Same-candle TP/SL ambiguity resolves SL first; gap-through exits use candle open plus adverse slippage.
- No funding, liquidation engine, maintenance-margin tiers, market impact or partial fills.
- No time stop; close at TP/SL or final available close for that symbol.

This is a PUMP-01 execution-parameter experiment only. It does not modify or promote MEAFLOW72. Historical hourly OHLC simulation is not live execution evidence.
