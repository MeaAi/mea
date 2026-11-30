# EXP-088 — 3x SL60 with TP10 vs TP15 (COMPLETED; RESEARCH ONLY)

- Branch: `research/exp088-3x-sl60-tp10-tp15-full-history`; isolated research branch. Protected MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.
- Workflow: [46495185615](https://github.com/MeaAi/mea/actions/runs/46495185615), successful; job `142118056974`; artifact ID `15414021273`; artifact ZIP SHA256 `878959914a4b88de4517974c1ee16eb70119355d3149afe73da7bfaeccb5f06f`.
- Period: 2023-01-01 through 2026-11-01 exclusive (1,400 days); December 2022 warmup. Initial equity 100 USDT; fixed 13-symbol universe; 3x leverage; 5 bp one-way commission + 2 bp one-way slippage.
- Policy: bull both directions, bear short-only, sideways hold, unknown flat; BTC trailing 30-day mark-price return thresholds ±5%.
- Execution: hourly mark-price OHLC; liquidation stress check first; SL adverse extreme; TP favorable extreme; SL wins same-candle conflict. SL/TP thresholds are ROE percentages of initial position margin.
- Results (final equity / net return / hourly adverse-mark max DD / SL exits / TP exits / liquidation):

| Variant | Final USDT | Net return | Max DD | SL exits | TP exits | Liquidated |
|---|---:|---:|---:|---:|---:|---|
| 3x baseline, no SL/TP | 60.089564 | -39.9104% | -97.9772% | 0 | 0 | No |
| 3x SL60 + TP10 | 2249.651595 | +2149.6516% | -68.9805% | 17 | 399 | No |
| 3x SL60 + TP15 | 1592.613358 | +1492.6134% | -72.9984% | 24 | 309 | No |

## Matched comparison and disposition
- SL60+TP10 vs same-3x baseline: final equity +2189.562031 USDT; return improvement +2189.5620 percentage points; max-DD improvement 28.9967 percentage points. Dual gate passes.
- SL60+TP15 vs same-3x baseline: final equity +1532.523794 USDT; return improvement +1532.5238 percentage points; max-DD improvement 24.9788 percentage points. Dual gate passes.
- TP10 outperforms TP15 by 657.038237 USDT in final equity and has 4.0179 percentage points less-negative max DD.
- Regime net contributions:
  - TP10: bull +393.181449 USDT; bear +3491.931262; sideways -1735.461115; unknown 0.
  - TP15: bull +248.131139 USDT; bear +2344.709465; sideways -1100.227245; unknown 0.
- Disposition: research-only; do not promote. Despite the relative dual-gate pass, absolute max DD remains very severe (-68.98% TP10; -73.00% TP15), and much of the apparent return is bear-regime dependent while sideways contributions are strongly negative.
- Limitations: hourly OHLC cannot reconstruct intrabar order/gaps; static 0.5% maintenance-margin and 1% liquidation-fee assumptions are not Binance symbol-specific brackets or its exact liquidation engine; cross-portfolio margin is approximate; fixed universe may contain survivorship/listing-history bias; full-period result is in-sample. Require independent accounting/margin audit and chronological out-of-sample/rolling validation.
