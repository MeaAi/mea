# PUMP-09 H5 — existing-window jump-clustering diagnostic

Date: 2026-12-04  
Branch: `research/pump07-early-accumulation`  
Status: **PREREGISTERED EXPLORATORY DIAGNOSTIC — no new market data download**  
Data source: retained PUMP-07 compact artifact `15772106813` only  
Main strategy: **MEAFLOW72 untouched**

## 1. Purpose and scope

Use the already-retained 1-minute OHLC windows to determine whether short-horizon price jumps cluster or accelerate before labelled upward events more than before matched control anchors.

This is a narrow descriptive diagnostic, not a deployable alert model. The available sample is only 4 symbols, 8 matched event/control pairs, 16 anchors and 48 hours per anchor (46,080 rows). It has no continuous coin-day denominator, so false alerts per coin-day, universe-wide precision/recall and live alert frequency cannot be estimated.

## 2. Hard exclusions

- Do not re-run or rename PUMP-08 P95 notional-share (formal FAIL).
- Do not use OFI, OBI, simple taker imbalance, fixed-whale buckets or other excluded flow families.
- Do not tune thresholds against the event/control labels.
- Do not use any candle whose close is after the forecast timestamp.
- Do not treat a jump inside the target outcome interval as a prior warning.
- Do not claim 6–48h predictive value from a feature measured only 1–6h before the anchor.

## 3. Frozen feature definitions

Calculate 1-minute log returns from consecutive closes. For each forecast anchor, compute features only from completed candles strictly before the anchor.

Primary descriptive features:
1. **Jump count:** number of 1m returns in the scoring window whose absolute value exceeds 3 × the rolling robust scale. Robust scale = 1.4826 × median absolute deviation of the preceding 6 completed hours of 1m returns; require at least 180 valid prior returns. If insufficient history exists, mark the feature missing; do not substitute a global threshold.
2. **Jump intensity:** jump count divided by valid minutes in the scoring window.
3. **Acceleration:** jump intensity in the final 60 minutes divided by jump intensity in the preceding 5 hours. If the denominator is zero, store null and separately retain the numerator; do not add an arbitrary epsilon.
4. **Directional asymmetry:** positive-jump count minus negative-jump count, divided by total jump count; null when no jumps occur.
5. **Absolute-return concentration:** fraction of total absolute 1m return contributed by jump minutes; null if total absolute return is zero.

Scoring windows: 1h (secondary), 6h (primary descriptive comparison), 12h and 24h (context only). The 48h source window is retained for lookback and QA; it is not itself a 48h forecast feature unless all rolling lookbacks are strictly prior to each scored interval.

## 4. Comparison design

- Preserve the original 8 event/control matched pairs and symbol identities.
- Compare event versus its matched control within each symbol/pair; do not pool raw values across symbols without within-symbol normalization.
- Report every pair, median paired difference, event-higher count and exact two-sided sign-test p-value as descriptive only.
- Show missingness and valid-pair count for every feature/horizon.
- No model fitting, threshold search, feature selection, or multiple-testing claim.
- Treat the 6h jump-intensity comparison as the single primary descriptive endpoint; all other features/horizons are secondary and hypothesis-generating.

## 5. QA gates

Before computing outcomes:
- Verify each window has exactly 2,880 unique 1m timestamps and no missing minute.
- Verify close prices are positive and returns are finite.
- Verify event/control pair IDs, symbol, anchor timestamp and label match the retained manifest.
- Verify the 6h and 1h windows end strictly before the anchor.
- Verify rolling robust scales use only trailing data and have no forward leakage.
- Reconcile the number of rows and anchors to the retained QA report (16 anchors, 46,080 rows).

If any gate fails, stop and report the defect; do not silently repair or fill data.

## 6. Interpretation rules

- A positive descriptive difference is not proof of predictive value; sample size is very small and the data are selected event/control windows.
- A null or negative result means this particular jump-clustering descriptor is not supported in this limited sample; it does not rule out all price-based features.
- Even a positive result cannot be promoted to a live alert without a separately approved continuous coin-day panel, frozen out-of-sample validation, and false-alert/lead-time evaluation.

## 7. Execution boundary

This plan authorizes only reuse of the already-retained compact artifact. It does not authorize downloading/extracting any new Binance market ZIP, opening the 856 MB raw+features artifact, or changing MEAFLOW72. If the compact artifact is unavailable or cannot be checksum-verified, stop and report that rather than substituting another dataset.
