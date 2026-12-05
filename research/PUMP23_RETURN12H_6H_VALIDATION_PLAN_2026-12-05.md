# PUMP23 — trailing-12h return early-warning validation

## Objective
Validate a new price-momentum candidate independently. PUMP14's order-flow thresholds and their conjunction failed or were too noisy. A new feature emerged from a time-separated analysis:
- At 6h before PUMP-02 event onset, trailing-12h return threshold **>= +1.15%**.
- Threshold selected only on Sample-19/20 discovery (7 event windows, 7 matched controls): 6/7 events alerted (85.7% recall), 2/7 controls alerted (28.6% false-alert rate).
- Applied unchanged to Sample-21/22 holdout (8 events, 40 matched controls): 7/8 events alerted (87.5% recall), 8/40 controls alerted (20% false-alert rate). Matched-sample precision 7/(7+8)=46.7%. AUC: discovery 0.755; holdout 0.897.
- At 12h lead the same discovery-derived rule produced 60% holdout control FPR; at 3h lead it produced 37.5% FPR. Thus 6h is the only tested horizon with a reasonable recall/FPR balance.
These are small samples and matched-control rates, not natural-market deployment precision.

## Frozen rule
At decision time exactly 6h before the minute-level event onset:
`trailing_12h_return >= 0.0115` (>= +1.15%).
No other feature or threshold may be added to the primary rule. Order-flow A/B and conjunction are secondary descriptive comparisons only.

## Parent label source and sample selection
Parent artifact 15701271584, `pump02_event_controls.json`. Required event and control filters: `h=24h`, `th=0.2`; event year 2026 and `watch=true`; at least five linked controls. Exclude all PUMP14 symbols used in Samples 14–22 and QA. Eligible population: 190 event rows / 154 symbols. Sort symbols by hourly coverage rows, split into four equal-count strata, select one event per stratum using SHA-256 `PUMP14S23`; select five linked controls using `PUMP14S23C`. No feature values used.

## Frozen sample
| Stratum | Symbol | Coverage rows | Event anchor UTC | Five control anchors UTC |
|---:|---|---:|---|---|
| 1 | LIGHTUSDT | 9,589 | 2026-05-08 00:00 | 2026-05-27 00:00; 2026-05-27 02:00; 2026-05-28 04:00; 2026-05-27 01:00; 2026-06-01 14:00 |
| 2 | PTBUSDT | 10,164 | 2026-05-09 13:00 | 2026-06-15 11:00; 2026-04-27 05:00; 2026-06-24 16:00; 2026-06-08 10:00; 2026-06-14 13:00 |
| 3 | SYSUSDT | 19,284 | 2026-04-06 08:00 | 2026-05-02 02:00; 2026-04-27 10:00; 2026-04-26 19:00; 2026-04-19 02:00; 2026-04-27 06:00 |
| 4 | SKLUSDT | 24,840 | 2026-03-31 11:00 | 2026-01-18 19:00; 2026-01-18 16:00; 2026-01-18 20:00; 2026-01-18 17:00; 2026-01-18 18:00 |

## Validation/reporting
Use exact PUMP-02 1h label semantics, minute onset and prior-hour exclusion, 5 matched controls per event, same offset alignment, no forward fill, 50 MB archive HEAD gate. One symbol per run. Require >=3 valid event episodes for aggregate decision. Report event recall, control FPR, matched-sample precision, invalid labels and onset lead. No live alert or order.
