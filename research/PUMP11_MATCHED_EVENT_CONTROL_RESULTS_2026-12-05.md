# PUMP-11 Matched Event/Control Comparison — 2026-12-05

## Decision and scope

**INCONCLUSIVE for early-warning validation; positive descriptive separation.** The pre-registered Binance Telegram announcement windows show materially stronger 6h/12h activity acceleration than matched non-announcement windows. This is evidence of a difference in this curated sample, not proof of a deployable pump detector, natural-pump prediction, or actionable lead time.

- Event input: the verified PUMP-11 Telegram event feature artifact from workflow [47436949350](https://github.com/MeaAi/mea/actions/runs/47436949350), 333 event anchors / 314 symbol-event dates.
- Controls: 314 matched symbol-control dates, same symbol, weekday, and source UTC announcement time; candidates ±14 to ±91 days; known announcements within ±7 days excluded; no reused control dates and selected controls at least 7 days apart.
- The 314 event symbol-date units in the complete event sample were matched 314/314. Four additional YOYOWBTC source units outside the complete event sample had no control because their event windows were missing.
- Control download workflow [47440212138](https://github.com/MeaAi/mea/actions/runs/47440212138), success. Artifact `15897711881` (`pump11-control-raw-sha256-verified`, 25,972,455 bytes; expires 2027-01-03).
- Downloaded and SHA-256/ZIP/CSV validated: 1,256/1,256 daily archives; 0 failed. Verified raw ZIP payload: 26,479,679 bytes (26.480 MB decimal). 1,802,728 minute rows; 5,912 theoretical minute slots absent; 3,901 intra-file gap minutes. Missing bars were not filled.
- Same frozen feature functions and half-open windows [anchor-horizon, anchor) were applied to controls. Control timestamp was the event's same UTC time-of-day on its matched control date. No post-event data entered the control features.

## Main results

Medians are over event/control anchor rows (333 rows; repeated symbol-event dates can contribute more than one announcement hour).

| Feature | Event median | Control median | Event rows >=2x | Control rows >=2x |
|---|---:|---:|---:|---:|
| Quote-volume acceleration, last 6h / preceding 6h | **2.28x** | **1.13x** | 179/332 (53.9%) | 89/333 (26.7%) |
| Trade-count acceleration, last 6h / preceding 6h | **2.01x** | **1.17x** | 168/332 (50.6%) | 74/333 (22.2%) |
| Quote-volume acceleration, last 12h / preceding 12h | **1.89x** | **1.16x** | 161/333 (48.3%) | 81/333 (24.3%) |
| Trade-count acceleration, last 12h / preceding 12h | **1.58x** | **1.07x** | 134/333 (40.2%) | 72/333 (21.6%) |

Additional medians:
- Taker-buy quote share, last 6h: event 53.4%, control 46.7%.
- Taker-buy quote share, last 24h: event 50.1%, control 46.7%.
- Price return, last 6h: event +4.37%, control -0.14%.
- Price return, last 24h: event +5.26%, control 0.00%.
- Realized volatility, last 6h: event 6.72%, control 4.52%.
- Realized volatility, last 24h: event 10.49%, control 8.72%.

## Matched-date and symbol-cluster robustness

To avoid treating multiple announcement hours on one symbol-date as independent, each symbol-event date was first reduced to the median of its announcement rows. Differences were then paired against the corresponding control date. A 5,000-replicate bootstrap resampled the 84 symbol clusters (not individual announcement rows).

| Feature | Event > control dates | Median paired difference | 95% symbol-cluster bootstrap interval |
|---|---:|---:|---:|
| Quote-volume acceleration, 6h | 215/313 (68.7%) | +0.825x | [+0.563, +1.197] |
| Trade-count acceleration, 6h | 222/313 (70.9%) | +0.659x | [+0.493, +0.900] |
| Quote-volume acceleration, 12h | 219/314 (69.7%) | +0.702x | [+0.458, +0.955] |
| Trade-count acceleration, 12h | 218/314 (69.4%) | +0.489x | [+0.318, +0.626] |

These are exploratory bootstrap intervals for descriptive paired differences, not a prospective model's confidence intervals or a substitute for an untouched OOS evaluation.

## Interpretation

1. The event/control contrast is not just a generic same-weekday/same-time activity pattern: the event windows have distinctly higher median 6h and 12h volume/trade acceleration in this matched sample.
2. Price had already risen in event windows (median +4.37% over 6h and +5.26% over 24h). Therefore, the activity acceleration may be a reaction to a move already underway, coordinated group activity, or an announcement-related precursor. This study does not isolate which mechanism is responsible.
3. The comparison does **not** establish 6h/12h actionable lead time. Telegram announcement time is not verified natural-pump onset; the dataset labels coordinated announcements.
4. The matched controls are selected non-announcement dates, not an exhaustive coin-time negative population. Do not convert these distributions into precision, recall, false alarms per coin-day, PR-AUC, or expected trading returns.
5. Repeated symbols and event dependence remain. The symbol-cluster bootstrap is a robustness description, not full chronological OOS validation.
6. No thresholds were optimized, no model trained, and no P95/P99 threshold was inferred from this four-day-per-window sample.

## Decision and next gate

**PASS** for the narrow descriptive hypothesis that pre-announcement Binance activity acceleration is higher than matched same-symbol/day/time non-announcement windows in this dataset.

**INCONCLUSIVE** for the actual PUMP objective: a reliable early-warning detector for large natural upside moves. Do not promote this feature into a live signal yet.

Next: freeze this comparison; design a separate natural-pump / mechanically labelled forward-return dataset with broad coin-time controls, chronological train/validation/test periods, symbol-cluster purging, and a pre-registered lead-time target. First test whether acceleration remains predictive after controlling for already-realized price movement. Do not tune thresholds on this PUMP-11 sample.

MEAFLOW72 remains untouched. Raw artifacts and prior data were not deleted.
