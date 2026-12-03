# PUMP-08 — P95 notional-pay validation plan

**Status:** PRE-REGISTERED DESIGN — no new sample selected, no archive download, and no predictive test run.
**Date:** 2026-12-03
**Branch:** `research/pump07-early-accumulation`
**Parent evidence:** PUMP-07 resource-bounded pilot; 8 matched event-control pairs, 4 symbols, 2025–2026.
**Isolation:** MEAFLOW72 and its main branch remain untouched.

## 1. Research question

Does the share of aggregate-trade quote notional contributed by individual trades at or above a symbol-specific, past-only rolling P95 size threshold rise before independently labelled upside events, beyond what can be explained by general market activity?

P95 notional share is the primary candidate feature. P99 is retained only as a secondary diagnostic comparator; it is not a co-primary signal and will not drive sample selection or tuning.

## 2. Fixed feature definition

For each symbol and UTC minute:

- Estimate the P95 threshold of individual aggTrade quote notional using only the previous 30 completed UTC calendar days.
- Mark an individual trade as P95-tail when its quote notional is greater than or equal to that threshold.
- Compute minute P95-tail notional as the sum of quote notional for those trades.
- Compute minute P95-tail share as P95-tail notional divided by total aggTrade quote notional for that minute. If the denominator is zero, the share is unavailable, not zero.
- For a 6/12/24/48-hour window, calculate the ratio of summed P95-tail notional to summed total aggTrade quote notional across the window. Do not average minute-level percentages.
- Preserve the existing 30-day prior-only threshold logic, UTC calendar semantics, warm-up readiness flag, and documented histogram approximation. No future observations may affect a threshold.

P99 tail share and total quote volume/trade count are diagnostic comparators only.

## 3. Sample selection and leakage controls

- Reuse the recovered PUMP-02 event/control labels; do not regenerate labels or use PUMP-07 feature values to select symbols, events, or controls.
- Use the 24h +20% event label as the primary outcome, with its existing matched control timestamp.
- Select symbols from predeclared PUMP-02 coverage/liquidity strata and years using a deterministic seed. Selection rules and the final manifest must be committed before feature extraction.
- Prefer a broader set of symbols and event-control pairs than the prior 4-symbol/8-pair pilot. Exact sample size is not fixed until a label-only candidate inventory and HEAD-only archive-size audit are complete.
- The original 8-symbol manifest and 4-symbol resource-bounded manifest are immutable historical samples. Do not overwrite either.
- If a resource cap requires narrowing, narrow only using predeclared coverage and archive-byte rules, never by feature values or observed event-window results. Record every exclusion and missing archive explicitly.
- Keep 2025 as the development/training period and 2026 as the chronological out-of-sample holdout where label coverage permits. Do not tune on 2026.
- Purge overlapping event/label windows and ensure controls do not overlap event windows in a way that leaks outcome information.
- All timestamps are UTC. Missing or warm-up feature periods remain unavailable and are excluded with coverage reported.

## 4. Primary and secondary evaluation

Primary comparison:
- Within each matched symbol/event-control pair, compare 6/12/24/48-hour P95 notional shares.
- Report paired direction counts, paired effect sizes, medians and uncertainty intervals.
- Treat the four horizons as correlated measurements from the same anchors, not four independent experiments.

Activity-confounding checks:
- Report total quote notional, trade count and realized volatility over the identical windows.
- Test whether P95-tail share retains an event/control association after conditioning on these activity measures and the matched symbol/time stratum.
- Include a volume-only baseline. If the P95 feature adds no out-of-sample information beyond activity variables, reject the incremental-signal hypothesis.

Operational metrics:
- Precision, recall, PR-AUC, false alerts per coin-day and lead-time distribution are required only if the selected data extraction provides continuous, timestamp-complete coin-day coverage and a frozen alert rule.
- The alert threshold/rule must be learned on 2025 development data only and frozen before 2026 evaluation. Do not derive a threshold from the 8-pair pilot.
- If only event/control windows are available, report the paired case-control analysis only; do not claim universe-level precision, recall, PR-AUC or false-alert rates from a sampled case-control set.

Secondary diagnostics:
- P99 tail share, buy/sell decomposition and raw tail counts may be shown to explain the feature, but cannot replace the P95 primary endpoint after results are seen.

## 5. Data and compute gates

1. Recover and parse PUMP-02 labels; build a label-only candidate inventory.
2. Predeclare symbol/event/control selection and write an immutable manifest.
3. Enumerate every required symbol-day for both event and control windows. The exact minimum calendar coverage is a 32-day date offset plus the anchor UTC date (33 dates inclusive): the 48h pre-anchor feature window plus the prior 30 completed UTC days needed to calculate each minute's P95 threshold. Do not fetch an additional 78 days.
4. Run HEAD-only archive and CHECKSUM availability/byte audit. Do not download market data before this gate passes.
5. Reuse the existing chronological, resource-bounded extractor. Preserve per-symbol rolling state across months and keep raw ZIPs ephemeral.
6. QA every scored window for 2,880 contiguous 1-minute rows, threshold readiness and timestamp alignment. If continuous coin-day evaluation is planned, add explicit continuous coverage QA before any predictive metric is calculated.
7. Retain only compact feature outputs, manifest, QA and report. Do not upload duplicate raw archives or delete existing artifacts without approval.

## 6. Decision rules

- **PASS for further research:** P95 tail share shows a consistent matched OOS association in 2026 and adds information beyond volume/trade-count/volatility baselines, with adequate coverage and uncertainty reported.
- **FAIL:** the P95 effect disappears after activity adjustment, reverses in OOS, or is not stable across symbol/liquidity strata.
- **INCONCLUSIVE:** sample size, missing coverage, uncertainty or data availability prevents a reliable decision.
- A PASS is not proof of a tradable strategy and does not authorize transfer into MEAFLOW72.

## 7. Current state and next action

No new labels have been sampled, no new archive has been downloaded, and no PUMP-08 predictive test has run. The next action is a label-only inventory of the recovered PUMP-02 artifact, followed by a deterministic stratified manifest and HEAD-only size audit. Existing PUMP-07 results remain unchanged.


## 8. Data-window correction (2026-12-04)

The initial manifest used a conservative 78-day date offset, inherited from the earlier PUMP-07 extraction envelope. That is not required by the frozen PUMP-08 feature definition. For each anchor, the scored feature window is the 48 hours immediately before the anchor. The earliest minute in that window requires a P95 threshold from the previous 30 completed UTC calendar days. Therefore the exact required UTC archive-date span is the anchor date minus 32 days through the anchor date, inclusive (33 dates). The manifest's `lookback_days` is corrected from 78 to 32; this changes only raw-data coverage, not symbols, event/control timestamps, selection seed, labels, feature definition, or evaluation split. This correction is made before any market data download or feature inspection.

The prior 78-day daily HEAD audit is a superset of the corrected requirement. Filtering its recorded per-day Content-Length values to the exact 33-date windows yields 1,813 unique symbol-days, 3.142 GB aggTrades, and 3.350 GB including the separately audited monthly 1m klines. This is a metadata-only estimate; no market ZIP was downloaded. A fresh HEAD-only workflow is still run against the corrected manifest to independently verify the exact reduced set.
