# PUMP14 Sample-21 — fixed-threshold event/control test

## Objective
Convert the 72h-normalized rush-flow and 6h taker-buy features into explicit candidate alerts, then measure event recall and matched-control false-alert rate on unseen symbols. This is a shadow research test only; no live alerts or orders.

## Source and selection
Parent dataset: PUMP-02 event/control artifact 15701271584, `pump02_event_controls.json` (911-symbol coverage; 2026 labels). Eligible events are 2026 `watch=true` events with at least five linked matched controls. Previously used PUMP14 symbols were excluded. Eligible symbols were sorted by hourly coverage rows and split into four equal-count coverage strata. One symbol/event was selected per stratum using SHA-256 ordering with seed label `PUMP14S21`; five linked controls were selected per event using `PUMP14S21C`. Feature values were not used.

## Frozen sample
All timestamps UTC; each event is repeated against five independent matched control windows.

| Symbol | Coverage rows | Event anchor | Control anchors |
|---|---:|---|---|
| SKRUSDT | 6,782 | 2026-04-24 03:00 | 2026-06-04 00:00; 2026-04-10 18:00; 2026-05-19 00:00; 2026-04-07 05:00; 2026-05-13 00:00 |
| TUTUSDT | 14,175 | 2026-03-23 05:00 | 2026-01-31 14:00; 2026-01-30 18:00; 2026-01-31 17:00; 2026-01-29 15:00; 2026-02-14 14:00 |
| POPCATUSDT | 19,211 | 2026-01-02 14:00 | 2026-01-31 18:00; 2026-01-31 17:00; 2026-01-31 14:00; 2026-01-31 19:00; 2026-03-15 15:00 |
| ENJUSDT | 24,840 | 2026-01-06 03:00 | 2026-02-03 13:00; 2026-02-12 07:00; 2026-02-12 10:00; 2026-02-10 18:00; 2026-02-21 09:00 |

## Frozen candidate alert thresholds (selected on discovery samples 19–20 only)
- **A / 12h lead:** 72h baseline percentile of trailing-12h rush imbalance >= 0.8333 (top two of six non-overlapping baseline windows).
- **B / 6h lead:** trailing-12h taker-buy imbalance >= -0.05.
- **A OR B:** secondary combined alert, both thresholds unchanged.
- No further tuning on sample 21. Primary evaluation is event-level recall and control-window false-alert rate. Report precision only for the deliberately 1:5 matched sample and clearly label it as sample-balanced, not natural-market deployment precision.

## Label and validation
Use the existing PUMP-02 first +20% high-crossing label semantics, prior-hour exclusion, exact minute onset, control alignment to event onset offset, no forward fill, and 72h baseline computed strictly before each decision. Invalid event/control windows are excluded with reasons. At least three valid event episodes required for any aggregate decision. Archive HEAD audit and 50 MB cap remain mandatory; one symbol per workflow run.

## Reporting
For each event and each of its five controls, report A, B and A-OR-B alert flags; event recall; control false-alert rate; balanced precision; valid/invalid windows; actual onset lead. No production promotion based on this single sample.

## Label-only replacement queue for invalid event-hour episodes

The original TUT, POPCAT and ENJ event labels failed minute-level validation. Replacements are selected from the next SHA-256-ranked eligible symbol/event in the same coverage stratum, excluding every previously used symbol. The frozen thresholds remain unchanged.

| Stratum | Replacement symbol | Event anchor | Five control anchors |
|---:|---|---|---|
| 1 | MUSDT | 2026-01-01 13:00 | 2026-01-12 10:00; 2026-01-10 15:00; 2026-01-10 13:00; 2026-01-10 14:00; 2026-01-12 11:00 |
| 2 | ZKUSDT | 2026-02-01 02:00 | 2026-01-19 00:00; 2026-01-13 12:00; 2026-03-23 11:00; 2026-01-13 13:00; 2026-03-17 11:00 |
| 3 | PYTHUSDT | 2026-02-14 08:00 | 2026-01-27 16:00; 2026-01-28 12:00; 2026-01-27 13:00; 2026-01-27 15:00; 2026-01-29 15:00 |

Next fallback candidates, if needed: UBUSUSDT? No — exact symbol is UBUSDT, event 2026-09-19 23:00; USUSDT event 2026-03-11 08:00; DEEPUSDT event 2026-08-21 09:00; GRASSUSDT event 2026-02-25 16:00; SKLUSDT event 2026-03-31 11:00. All controls are preselected by the same hash rule. Label validation alone determines acceptance.

## Selection correction — authoritative PUMP-02 label filters

The first selection pass omitted the parent event filters `h=24h` and `th=0.2`. Its SKR/TUT/POPCAT/ENJ/MUSDT/DEEP attempts are retained in the log as label-selection QA, but **none count toward Sample-21's pre-registered evaluation**. The SKR threshold miss is exploratory only. This corrected selection below supersedes the original table and replacement queue.

Correct filters: event and control rows must both have `h=24h`, `th=0.2`; event rows must be 2026 `watch=true`; at least five linked controls; exclude all previously used PUMP14 symbols. Sort eligible symbols by hourly coverage rows, split into four equal-count strata, choose one event per stratum by SHA-256 `PUMP14S21FIX`, then choose five linked controls by `PUMP14S21FIXC`. No feature values used.

| Stratum | Symbol | Coverage rows | Event anchor UTC | Five control anchors UTC |
|---:|---|---:|---|---|
| 1 | UAIUSDT | 8,629 | 2026-05-21 07:00 | 2026-06-01 01:00; 2026-06-03 02:00; 2026-06-01 03:00; 2026-06-01 00:00; 2026-06-01 04:00 |
| 2 | ALPINEUSDT | 13,047 | 2026-03-12 10:00 | 2026-03-26 11:00; 2026-03-25 17:00; 2026-01-31 14:00; 2026-02-26 18:00; 2026-03-26 15:00 |
| 3 | VINEUSDT | 15,494 | 2026-02-14 13:00 | 2026-03-12 13:00; 2026-03-13 16:00; 2026-03-13 14:00; 2026-03-12 19:00; 2026-01-31 14:00 |
| 4 | RLCUSDT | 24,840 | 2026-07-31 01:00 | 2026-07-10 16:00; 2026-07-10 18:00; 2026-07-11 00:00; 2026-07-10 19:00; 2026-07-10 21:00 |

Thresholds remain frozen: A = baseline percentile >=0.8333 at 12h; B = trailing-12h taker-buy imbalance >=-0.05 at 6h; A-OR-B is secondary. One symbol per run, 50 MB HEAD gate, no feature-based replacement.
