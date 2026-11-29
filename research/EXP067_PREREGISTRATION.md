# EXP-067 — Gainers/Losers 1.5x SL30 + TP10 (pre-registration)

- Branch: `research/exp067-gainers-losers-1p5x-sl30-tp10`
- Parent: corrected EXP-065 branch; MEAFLOW72 main and archived MEAFLOW-52 are untouched.
- Period: 2026-08-03 through 2026-10-31 UTC (same 90-day smoke-test window).
- Initial equity: 100 USDT.
- Signal: trailing completed 24h return; long top 10 gainers and short bottom 10 losers; daily rebalance at UTC open.
- Gross exposure: 1.5x, split 0.75x long and 0.75x short; equal weight across 10 names per side.
- Risk exits: 30% position-margin ROE stop and 10% position-margin ROE target. At 1.5x these correspond to approximately 20% adverse and 6.6667% favorable underlying price moves.
- Execution: daily OHLC threshold-touch approximation; if SL and TP are both touched in the same daily candle, SL takes precedence. Exit costs use 5 bp commission + 2 bp slippage per side.
- Funding: same corrected funding parser and source files as EXP-065. Funding is charged for funding events on the UTC day before daily OHLC exit detection; events after an intraday exit may be overstated because daily candles cannot reveal intraday ordering.
- Drawdown: daily adverse OHLC proxy, not hourly mark-price DD and not directly comparable with MEAFLOW72 hourly adverse-mark DD.
- Liquidation: existing portfolio-level 0.5% maintenance-margin / 1% liquidation-fee proxy; not Binance's symbol-specific liquidation engine.
- Decision rule: report final equity, net return, daily adverse max DD, SL/TP exits, liquidation and costs. No promotion from this in-sample smoke test; require data/accounting audit and chronological OOS. Main and archive remain unchanged.
