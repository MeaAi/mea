# EXP-078 — 2x SL30 TP10 vs TP15

- Branch: `research/exp078-2x-sl30-tp10-tp15`
- Parent protected strategy SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`
- Isolated research copy; neither MEAFLOW-72 nor archived MEAFLOW-52 is modified.
- Capital: 100 USDT; leverage: 2x.
- Period: 90 scoring days, 2026-08-03 00:00 UTC through 2026-11-01 00:00 UTC exclusive; July 2026 archives supply warm-up history for the trailing 30-day BTC regime and 7-day funding lookback.
- Universe: frozen 13 symbols from MEAFLOW-72.
- Strategy: same 7-day funding lookback, 7-day rebalance, bottom/top 20% cross-sectional funding ranks, trailing 30-day BTC regime; bull both sides, bear short-only, sideways hold, unknown flat.
- Configurations: 2x baseline; 2x SL30 only; 2x SL30+TP10; 2x SL30+TP15.
- SL/TP thresholds are ROE percentages of position initial margin, not underlying asset price percentages.
- Costs: 5 bp commission + 2 bp slippage per side.
- Execution: hourly mark OHLC; liquidation stress first; adverse extreme for SL; favorable extreme for TP; SL precedence if both hit in same hourly candle.
- Strict acceptance: each combined candidate must improve both net return and max adverse-mark drawdown versus the same 2x baseline.
- Results are in-sample and provisional; no promotion without accounting audit and chronological out-of-sample validation.
- Simulator uses static margin/liquidation proxies and is not Binance's exact liquidation engine.
