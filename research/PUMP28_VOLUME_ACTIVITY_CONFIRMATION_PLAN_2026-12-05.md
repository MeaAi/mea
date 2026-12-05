# PUMP28 — volume-activity confirmation holdout

## Purpose
Independently test whether a simple activity-acceleration confirmation reduces the false-alert rate of the frozen PUMP23 return candidate. No live alert or order.

## Frozen rule
Decision time: exactly 6 hours before minute-level event onset (controls aligned to the same onset offset).
- Base signal: trailing-12h return >= +1.15%.
- Confirmation: activity acceleration >= 1.0, where activity acceleration = 4 × quote_volume_3h / quote_volume_12h.
- Primary alert: BASE AND CONFIRMATION.
- Base-only alert is a secondary comparator. No threshold changes, no feature-based replacement, no selection on PUMP28 results.

The >=1.0 confirmation was examined on PUMP27 (8 episodes) and then applied unchanged to the full PUMP24–PUMP27 development set (24 episodes). It reduced event recall from 17/24 to 13/24 and control FPR from 34/120 to 19/120. This is a trade-off, not a proven improvement; PUMP28 is the independent holdout.

## Parent source and selection
PUMP-02 event/control artifact 15701271584, `pump02_event_controls.json`.
Filters: event and controls h=24h, th=0.2; event year 2026, watch=true; at least five linked controls. Exclude symbols already used in PUMP_MASTER_LOG as of selection. 99 symbols excluded. Remaining eligible events were stratified by hourly-coverage rows into four equal-count quartiles. Two event symbols per quartile were chosen by SHA-256 `PUMP28|symbol|event_ts`; five linked controls per event were chosen by SHA-256 `PUMP28C|symbol|event_ts|control_ts`. No feature values used.

## Frozen event/control sample (UTC)
| Quartile | Symbol | Coverage rows | Event anchor | Five control anchors |
|---|---|---:|---|---|
| Q1 | KITEUSDT | 8,822 | 2026-07-13 07:00 | 2026-08-05 21:00; 2026-08-05 20:00; 2026-07-23 06:00; 2026-07-23 08:00; 2026-07-23 07:00 |
| Q1 | GENIUSUSDT | 4,773 | 2026-06-19 15:00 | 2026-06-30 05:00; 2026-06-10 10:00; 2026-06-30 04:00; 2026-06-11 12:00; 2026-06-30 13:00 |
| Q2 | AINUSDT | 11,486 | 2026-06-25 16:00 | 2026-04-03 22:00; 2026-05-28 04:00; 2026-05-28 14:00; 2026-05-28 12:00; 2026-05-28 10:00 |
| Q2 | ICNTUSDT | 11,651 | 2026-08-01 03:00 | 2026-07-06 15:00; 2026-09-30 08:00; 2026-07-07 11:00; 2026-08-22 05:00; 2026-07-07 13:00 |
| Q3 | DUSDT | 15,854 | 2026-02-19 19:00 | 2026-03-14 13:00; 2026-03-08 07:00; 2026-03-14 14:00; 2026-03-14 09:00; 2026-03-18 11:00 |
| Q3 | RPLUSDT | 18,780 | 2026-01-01 17:00 | 2026-03-30 05:00; 2026-03-31 18:00; 2026-03-23 11:00; 2026-03-05 08:00; 2026-01-31 14:00 |
| Q4 | FETUSDT | 24,840 | 2026-03-13 04:00 | 2026-01-30 15:00; 2026-01-30 18:00; 2026-01-25 19:00; 2026-02-03 19:00; 2026-01-30 01:00 |
| Q4 | SUPERUSDT | 24,840 | 2026-04-06 11:00 | 2026-05-05 00:00; 2026-06-21 10:00; 2026-06-21 01:00; 2026-06-21 17:00; 2026-06-21 16:00 |

## Validation
One symbol per run, five controls, exact PUMP-02 event-hour semantics, prior-hour exclusion, minute-level onset, no forward fill. Archive offsets -1,0,+1; audit exact compressed bytes and hard stop at 50 MB before download. Invalid event/control pairs excluded with reasons; replacements only by the next feature-blind hash rank within the same coverage quartile. Require at least 3 valid event episodes for aggregate interpretation. Report base-only and combined event recall, control FPR, matched-sample precision, event onset lead, and all invalid/data-cap cases. The 1:5 matched precision is not natural-market deployment precision.
