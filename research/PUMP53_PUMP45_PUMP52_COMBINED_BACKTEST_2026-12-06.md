# PUMP53 — PUMP45/PUMP32 candidate gated by PUMP52 confirmation (2026-12-06)

Status: **EXPLORATORY PROXY BACKTEST / NOT LIVE-APPROVED**

## User-requested logic
A coin qualifies as a top combined candidate only when the PUMP32 condition used by the PUMP45 scanner and the PUMP52 daily structure condition are both true at the same decision time:
- PUMP32: 12h return >= 1.15%; 3h return < 0.5 * 12h return; 18h recovery from rolling low >= 3%.
- PUMP52: completed daily close > prior 20 completed daily highs, and close > daily EMA25 and EMA200.
- Target: subsequent 48h maximum high >= +20%.
- Per-symbol 48h cooldown.

## Critical PUMP45 implementation finding
The inspected `research/pump_live_signal_scanner_target.py` does not rank candidates by score or expected return. It sorts USDT perpetual symbols alphabetically, truncates to `--max-symbols`, then emits symbols satisfying PUMP32. Its +20% target field is explicitly `event_threshold_not_forecast`, not a predicted target. It uses 1m klines and 1080 completed minutes. Thus “PUMP45 first-ranked coins” do not exist in the current implementation.

## Available-data limitation and proxy
Input: existing PUMP10 continuous panel artifact `15884941676`, 63,310 hourly rows / 4 symbols / 2,635 complete daily coin-bars. No new data downloaded.
The artifact does not contain the 1m kline history required to reproduce PUMP45 exactly. For this exploratory comparison, PUMP32 thresholds were approximated using hourly closes/lows:
- r12 = close / close 12 hourly bars earlier - 1
- r3 = close / close 3 hourly bars earlier - 1
- recovery18 = close / minimum low over 18 hourly bars - 1
The PUMP32 proxy was evaluated only at the last hourly close of each complete daily bar, aligned to PUMP52 decision time. Therefore these results are not equivalent to the real 1m PUMP45 scanner.

## Results (hourly proxy, same daily-close decision time, 48h cooldown)

| Candidate rule | Signals | +20% hits / 48h | False alerts | Precision | Recall of positive daily labels | Control FPR |
|---|---:|---:|---:|---:|---:|---:|
| PUMP32 hourly proxy alone | 462 | 47 | 415 | 10.17% | 19.67% | 17.32% |
| PUMP52 alone | 15 | 7 | 8 | 46.67% | 2.93% | 0.334% |
| **PUMP32 proxy AND PUMP52** | **9** | **4** | **5** | **44.44%** | **1.67%** | **0.209%** |
| Either rule (OR) | 469 | 51 | 418 | 10.87% | 21.34% | 17.45% |

Interpretation:
- AND confirmation reduces PUMP52's candidate count from 15 to 9, but hits fall from 7 to 4; precision is slightly lower (44.44% vs 46.67%). It does not improve PUMP52 precision on this proxy.
- Relative to the broad hourly PUMP32 proxy, AND dramatically reduces false alerts, but this mostly reflects the restrictive PUMP52 filter and a very different candidate count.
- OR adds little precision and keeps a high false-alert rate.
- PUMP52-only is currently the better of these two small-sample precision filters; the AND rule sacrifices 3 of 7 PUMP52 hits for only 3 fewer false alerts.

## Decision
**PUMP53 AND-GATE: NO IMPROVEMENT / NOT PROMOTED.** The test is exploratory only: four symbols, overlapping daily labels, same development panel used for PUMP52, and hourly PUMP32 proxy instead of PUMP45's exact 1m calculation. No thresholds tuned, no holdout opened, no live scanner changes.

Next valid test: construct synchronized 1m + daily OHLCV for a broad point-in-time universe, reproduce PUMP45 exactly at the PUMP52 daily decision timestamps, and evaluate the pre-registered AND gate on a fresh chronological event/symbol-purged sample. If a ranking is desired, define a separate ranking score and validate it; PUMP45 currently has none.

MEAFLOW72/default branch unchanged. No live alerts or orders.
