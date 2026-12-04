# PUMP-09 continuous coin-day panel — minimal Futures-kline feasibility plan

Date: 2026-12-04  
Branch: `research/pump07-early-accumulation`  
Status: **PLAN ONLY — HEAD audit is next; no market data downloaded**  
MEAFLOW72: untouched

## Objective

Move beyond hand-picked event/control windows and estimate false alerts per coin-day using a continuous time series. This is an exploratory four-symbol panel, not a claim of universe-wide coverage or confirmatory out-of-sample validation.

## Frozen minimal scope

- Source: Binance USD-M Futures daily 1m klines only.
- Symbols: `FUSDT`, `ZEREBROUSDT`, `PORTALUSDT`, `LPTUSDT` — one pre-registered symbol from each of the four PUMP-08 coverage strata, selected before examining candidate feature values.
- UTC dates: 2025-01-01 through 2026-12-03 inclusive (702 calendar days).
- Maximum expected archive count: 4 × 702 = **2,808 daily ZIPs**, plus 2,808 checksum metadata endpoints.
- No Spot, metrics/OI, funding, aggTrades, mark/index/premium or order-book data in this stage.
- No model training, feature-threshold tuning, signal test, or trading simulation is part of the archive inventory.

## Approximate byte budget (not a download authorization)

The completed Stage 0 sample found 48 USD-M 1m kline ZIPs totalling 2,402,908 bytes, an observed mean of about 50,061 bytes/file. Linear extrapolation to 2,808 files gives approximately **140.6 MB decimal** of compressed ZIPs. This is a rough planning estimate only; activity and listing dates can materially change it. The new HEAD-only audit must report exact Content-Length totals for available files and count missing/unknown files before any download is considered.

HEAD metadata requests do not transfer ZIP bodies. The audit output itself should be a compact JSON artifact.

## Missingness and coverage rules

1. A 404 is recorded as unavailable, never converted into a zero-volume/zero-return row.
2. Distinguish confirmed pre-listing intervals from unexplained archive gaps only if a reliable historical listing date can be established; otherwise label them simply unavailable.
3. Report available coin-days per symbol, total available days, longest continuous run, gaps, and exact archive byte totals.
4. A 1m archive is not considered validated merely because HEAD returns 200. Schema, timestamp unit, row count, duplicates and minute continuity require a separately approved ZIP inspection.
5. Continuous coverage in four symbols supports only a four-symbol exploratory false-alert rate; it cannot be generalized to the 911-symbol universe.
6. Previously inspected 2025/2026 event/control anchors are exploratory, not untouched OOS. No confirmatory claim is permitted from this panel.

## Decision gate

- First run only HEAD + CHECKSUM metadata for the frozen 2,808-file scope.
- If the measured total is materially above the ~140.6 MB estimate, or coverage is poor, stop and redesign before downloading.
- If coverage and bytes are acceptable, report exact size and coverage to the user. Download/extraction still requires a separate explicit approval.
- Reuse retained artifacts where they overlap; do not create another duplicate raw-data artifact. Keep raw archives ephemeral after checksum validation if a later approved extraction occurs.

## Expected usefulness and limitation

This is the smallest credible next step for measuring within-symbol false alerts over both event and non-event days without adding questionable metrics/funding timestamps. Four symbols are enough for pipeline feasibility and basic within-sample diagnostics, but not enough for a robust cross-sectional pump detector. Expansion to the full 16-symbol pre-registered sample should be considered only after the four-symbol panel demonstrates clean coverage and low operational cost.

No market ZIP was downloaded, no artifact deleted, and no previous rejected hypothesis is being rerun.
