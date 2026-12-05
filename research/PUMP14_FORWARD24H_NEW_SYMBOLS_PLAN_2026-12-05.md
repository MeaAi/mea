# PUMP14 new-symbol forward-24h microstructure validation plan — 2026-12-05

## Purpose

Test whether the PUMP14 burstiness-acceleration feature generalizes beyond FUS/LPT/PORTAL/ZEREBRO and predicts a mechanically defined +20% high within the next 24 hours. This is a new microstructure test, not a rerun of PUMP-08 P95.

## Frozen sample

Use four previously selected PUMP-08 matched event/control pairs from four new symbols. Selection comes from the pre-existing PUMP-08 manifest, not from PUMP14 feature values.

| Symbol | Event anchor UTC | Matched control UTC |
|---|---|---|
| ZKJUSDT | 2025-11-02 12:00 | 2025-11-25 11:00 |
| ALICEUSDT | 2025-11-08 15:00 | 2025-12-03 14:00 |
| GPSUSDT | 2025-09-06 06:00 | 2025-09-22 06:00 |
| HIVEUSDT | 2025-07-03 00:00 | 2025-08-10 23:00 |

32 daily USD-M Futures aggTrades archives are required (event/control dates, offsets -1, 0, +1, +2). First run HEAD-only; download only if every URL is HTTP 200 and total Content-Length <=50,000,000 bytes.

## Time and target semantics

- The event/control timestamp is the hourly candle close.
- Reference price is the last observed 1m close strictly before the anchor.
- Event target: first 1m high >=1.20 × reference close in [anchor, anchor +24h].
- To exclude already-underway moves, no such crossing may have occurred in [anchor -60m, anchor).
- Control validity: no such crossing in [control -60m, control +24h].
- If either event or its control fails, drop the entire matched pair.
- Record the actual minute onset and elapsed time from anchor; do not substitute the hourly timestamp for the minute onset.
- Missing minutes remain missing; no forward-fill or zero-fill.

## Frozen feature

For any decision time d, calculate:
- rush_quote_share_3h = (aggressive quote volume in same-millisecond, same-aggressor clusters with >=2 aggTrade rows) / total quote volume over [d-3h, d).
- rush_quote_share_12h defined identically over [d-12h, d).
- burstiness_acceleration = rush_quote_share_3h - rush_quote_share_12h.

The same-ms cluster is a proxy only; Binance aggTrades do not expose original order IDs. Do not call it verified order flow.

## Decision times and outcomes

- Primary decision: anchor time (0 minutes before the forward-24h label window).
- Secondary decision: 60 minutes before anchor.
- Primary metric: paired event-minus-control difference in burstiness_acceleration. Report median difference and number of positive matched pairs.
- No threshold optimization. The previously observed +3 percentage-point threshold may be shown only as exploratory, not tuned.
- Report actual onset lead time from both decision times, event/control validity, per-symbol values, and missing-data coverage.

## Decision gate

This four-pair sample is exploratory. A result of >=3/4 positive pairs and median paired difference >0 at the primary anchor time is a reason to continue with a larger sample, not sufficient for production. If fewer than three pairs survive validation, report INCONCLUSIVE and select a larger independent sample without changing the feature.

## Prohibited

- No P95/P99 threshold testing or reuse of the failed PUMP-08 P95 rule.
- No use of post-anchor data in features.
- No feature/threshold tuning on this sample.
- No live alerts or orders.
- MEAFLOW72, PUMP12 and PUMP13 remain untouched.
