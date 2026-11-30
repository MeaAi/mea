# EXP-079 — 1.5x and 1x SL30 TP10 TP15

- Branch: `research/exp079-1p5x-1x-sl30-tp10-tp15`
- Isolated from EXP-078 research copy; protected MEAFLOW-72 SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Capital 100 USDT; fixed 13 MEAFLOW72 symbols; 90-day scoring period 2026-08-03 through 2026-10-31 UTC; July warm-up.
- Test leverage values: 1.5x and 1x. For each: no-SL/no-TP baseline, SL30 only, SL30+TP10, SL30+TP15.
- SL/TP are position-margin ROE percentages, not underlying price moves.
- Binance Vision USD-M fundingRate + hourly markPriceKlines; 5bp commission and 2bp slippage each side.
- Strategy unchanged: 7d funding lookback, 7d rebalance / regime-change rebalance, bottom 20% long and top 20% short funding ranks; trailing 30d BTC regime: bull both, bear short-only, sideways hold, unknown flat.
- Execution: liquidation stress first; adverse hourly mark for SL, favorable hourly mark for TP; SL precedence if both touched within one hourly candle.
- Strict gate: combined SL30+TP10 and SL30+TP15 must each increase net return and improve (less negative) max adverse-mark DD versus their same-leverage no-SL/no-TP control. SL30-only diagnostic.
- No promotion without accounting audit and chronological OOS validation.
- Simulator limitations: hourly OHLC cannot reconstruct intrabar ordering/gaps; static maintenance/liquidation proxies and cross-portfolio margin approximation; not Binance's exact liquidation engine.
