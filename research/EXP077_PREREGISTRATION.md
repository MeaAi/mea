# EXP-077 — MEAFLOW72 5m adverse-mark drawdown remeasurement

- Isolated branch: `research/exp077-meaflow72-5m-drawdown`, created directly from protected MEAFLOW-72 SHA `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Purpose: remeasure the frozen MEAFLOW72 portfolio on the same 5-minute adverse-mark sampling interval used by EXP-076, so its reported 5m drawdown can be compared fairly.
- No strategy changes: 7d funding lookback, 7d rebalance/regime-change rebalance, 20% cross-sectional tails, 1x, 100 USDT, BTC trailing 30d completed-hour mark regime; bull both, bear short-only, sideways/unknown flat; 5bp fee and 2bp slippage per side.
- Period: 2026-08-03 00:00 UTC through 2026-11-01 00:00 UTC exclusive. July data is downloaded only for 30d regime and 7d funding warm-up.
- Data: official Binance Vision monthly USD-M fundingRate and 5m markPriceKlines for the same 13-symbol MEAFLOW72 universe. Hourly regime bars are aggregated from complete sets of twelve 5m mark bars.
- Two runs are required from identical data/code: (1) 1h adverse mark control to check reproduction of the frozen 90d comparator; (2) 5m adverse mark measurement. The 5m run updates equity at every 5m close and adverse DD at every 5m low/high.
- Data integrity gate: all 13 symbols must have every expected 5m bar in the 90-day scoring window; no interpolation. Any missing archive or missing bar aborts the run.
- Interpretation: compare EXP-076 candidates only to the MEAFLOW72 5m result. Do not compare 5m candidate DD directly to the old hourly baseline. If the hourly control does not closely reproduce 119.845984 USDT / +19.845984% / -8.8677%, diagnose simulator/data differences before using the 5m comparison.
- No parameter search, no promotion, no changes to protected branch or archived MEAFLOW-52.
