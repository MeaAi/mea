# PUMP14 Sample-22 — independent validation of conjunction alert

## Objective
Validate the post-hoc Sample-21 conjunction hypothesis on new symbols: combine the fixed 12h rush-baseline alert (A) AND the fixed 6h taker-buy alert (B). No threshold changes.

## Parent label source and selection
Source: PUMP-02 parent artifact 15701271584, `pump02_event_controls.json`. Required filters: event and control rows `h=24h`, `th=0.2`; event year 2026 and `watch=true`; at least five linked controls. Exclude all symbols previously used in PUMP14, including Sample-21 QA and corrected samples. Eligible population after exclusions: 196 event rows / 158 symbols. Sort symbols by hourly coverage rows, split into four equal-count strata, choose one event per stratum by SHA-256 `PUMP14S22`; choose five controls by `PUMP14S22C`. Feature values not used.

## Frozen sample
| Stratum | Symbol | Coverage rows | Event anchor UTC | Five control anchors UTC |
|---:|---|---:|---|---|
| 1 | TRIAUSDT | 6,420 | 2026-04-21 23:00 | 2026-06-03 01:00; 2026-06-03 17:00; 2026-06-05 11:00; 2026-06-02 23:00; 2026-06-07 01:00 |
| 2 | DOLOUSDT | 13,173 | 2026-02-20 02:00 | 2026-03-11 15:00; 2026-03-12 13:00; 2026-03-03 22:00; 2026-02-02 08:00; 2026-03-17 04:00 |
| 3 | GRASSUSDT | 17,337 | 2026-02-25 16:00 | 2026-01-29 15:00; 2026-01-31 17:00; 2026-02-01 02:00; 2026-01-29 14:00; 2026-02-01 05:00 |
| 4 | NMRUSDT | 24,840 | 2026-04-02 17:00 | 2026-06-02 15:00; 2026-06-20 17:00; 2026-06-20 11:00; 2026-06-03 15:00; 2026-06-19 12:00 |

## Fixed alert definitions
- A: 12h lead, trailing-12h rush-imbalance percentile against six non-overlapping prior-12h baseline windows over 72h >=0.8333.
- B: 6h lead, trailing-12h taker-buy imbalance >=-0.05.
- **Primary Sample-22 hypothesis: A AND B** (both must alert).
- A and B standalone rates and A OR B are secondary reporting only.
- All thresholds are unchanged from Sample-21 discovery; no tuning.

## Validation/reporting
Same PUMP-02 1h event label semantics, minute onset and prior-hour exclusion, control alignment, no forward fill, exact HEAD audit and 50 MB hard cap. One symbol per workflow run. Require at least three valid event episodes for aggregate decision. Report event recall, 5-control false-alert rate, balanced matched precision, invalid labels, and onset lead. No live alert or order.
