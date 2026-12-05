# PUMP29 — fixed return-signal robustness and candidate-development protocol

## Status
PREREGISTERED PLAN ONLY. No PUMP29 data has been downloaded or analyzed. PUMP28 is closed and must not be re-used for threshold development.

## Why this is next
PUMP23's fixed 6h rule (trailing-12h return >= +1.15%) looked promising on its own validation sample, but PUMP28's independent eight-event sample produced only 4/8 event hits and 13/40 control alerts. This divergence indicates sample/regime instability. PUMP28's activity confirmation is rejected; do not repeat it or optimize it on PUMP28.

## Primary question
Does the frozen PUMP23 base rule retain useful event capture and manageable matched-control alert rate on a larger, untouched set of events and controls?

## Frozen primary rule
At exactly 360 minutes before the minute-level +20% event onset:
`trailing_12h_return >= 0.0115` (>= +1.15%).
No activity confirmation, no new threshold, no additional filter in the primary analysis. Report base rule only.

## Sample protocol
- Source: parent PUMP-02 event/control artifact `15701271584`, `pump02_event_controls.json`.
- Required filters: event/control `h=24h`, `th=0.2`; event year 2026; `watch=true`; >=5 linked controls.
- Exclude every symbol used in PUMP23, PUMP28, and earlier PUMP14/PUMP24–27 samples or QA, using the registry's symbol ledger.
- Sort eligible symbols by hourly coverage rows; split into four equal-count coverage strata. Select 4 event symbols per stratum (16 total) using deterministic SHA-256 rank `PUMP29|symbol|event_ts`; choose five linked controls per event using `PUMP29C|symbol|event_ts|control_ts`.
- Selection is blind to returns, volume, order flow, and future outcome size beyond the parent event label.
- If fewer than 12 valid event episodes remain after label validation, report underpowered/inconclusive; do not substitute based on signal results. Invalid event/control sets are replaced only by next hash-ranked candidate in the same stratum, with reason recorded before feature evaluation.

## Data and quality gates
- One symbol per Actions run; use Binance USD-M Futures daily aggTrades only to preserve existing data workflow and exact archive provenance.
- Compute the exact archive-day set for each event/control plus offsets -1, 0, +1. HEAD all files first; record Content-Length. Hard cap 50,000,000 compressed bytes per symbol batch; if exceeded, stop before GET and split only by predeclared event/control groups.
- Verify GET size against HEAD, ZIP CRC, SHA-256. Keep raw data and manifests as workflow artifacts; do not commit large archives.
- Use the existing event-label validity rule: minute-level onset; exclude prior-hour +20% crossing; no forward fill; controls aligned to event onset offset.
- Evaluate only at 6h lead. No data-driven lead choice.

## Reporting and decision criteria
Report event recall, control FPR, matched precision, per-stratum and per-symbol results, invalid-label/replacement counts, archive sizes, and lead-time distribution. Matched precision is not natural-market deployment precision.
- Candidate remains research-only unless event recall >= 60%, control FPR <= 20%, and result is not dominated by one stratum/symbol.
- Any threshold/feature exploration after this validation must use development data only and be frozen before a separate holdout. PUMP29 cannot be used to tune the +1.15% threshold.
- No live alert, trade, or order. MEAFLOW remains untouched.

## Next implementation requirement
Generate and freeze the sample manifest from the parent artifact before requesting archive HEADs. The current GitHub connector cannot dispatch a workflow directly; execution must be triggered by the dedicated PUMP29 workflow after its manifest-generation step is implemented and reviewed.


## Frozen sample selection (2026-12-06)

Manifest: `research/PUMP29_SAMPLE_MANIFEST_2026-12-06.json`; parent artifact `15701271584` (`pump02-event-controls`). 16 unique event symbols / 80 controls, four coverage strata, four SHA-256-ranked events per stratum. All selected events have parent `h=24h`, `th=0.2`, `watch=true`, year 2026, and at least five eligible linked controls. Five controls per event were selected by the fixed `PUMP29C|symbol|event_ts|control_ts` SHA-256 ranking. All symbols previously mentioned in the master log were excluded from the candidate pool, plus the non-ASCII PUMP28 replacement ticker `我踏马来了USDT` explicitly.

Selected events by coverage stratum:
- Q1: USUSDT (2026-09-23 08:00 UTC), STARUSDT (2026-10-05 00:00), POWERUSDT (2026-04-06 00:00), 4USDT (2026-05-03 15:00).
- Q2: XNYUSDT (2026-01-20 01:00), ESPORTSUSDT (2026-03-25 17:00), BASUSDT (2026-01-01 05:00), NOMUSDT (2026-01-24 13:00).
- Q3: GUNUSDT (2026-07-04 10:00), JELLYJELLYUSDT (2026-02-17 03:00), ALCHUSDT (2026-02-03 23:00), AVAAIUSDT (2026-02-01 11:00).
- Q4: RONINUSDT (2026-01-14 00:00), ONEUSDT (2026-01-02 00:00), XAIUSDT (2026-01-16 15:00), THEUSDT (2026-04-18 06:00).

Implementation: added `research/pump29_runner.py` and `.github/workflows/pump29-fixed-return.yml`. Workflow retrieves parent artifact from run `47056813203`, validates manifest against the parent event/control records, HEAD-audits daily archives with -1/0/+1 day offsets, then obeys 50 MB per-symbol and 250 MB total caps before GET. If caps pass, it downloads, verifies byte size/ZIP CRC/SHA-256, runs the existing event-label validator, and evaluates only the frozen return rule. It does not use PUMP28 or any new confirmation filter. No live alerts/orders.

Initial workflow run `47572677459` was created and successfully scheduled a job; its archive gate/evaluation was still running at the time of this log update. Treat only the resulting verified artifact as a signal result.


## Archive-size replacement rule and first HEAD gate

Before any signal feature was evaluated, PUMP29 HEAD audit run `47572677459` checked 176/176 daily archives (219,527,729 bytes total; 219.528 MB). All HEAD requests succeeded. The 50 MB per-symbol gate failed only for NOMUSDT: 62,306,474 bytes. No GET/download or signal analysis occurred. The run artifact is `15954866775`.

Preregistered replacement action: remove the over-cap symbol and select the next SHA-256-ranked unused candidate in the same coverage stratum, using only the fixed archive-size criterion and no signal features. Q2 NOMUSDT was rank 4; the next eligible Q2 candidate is TRUTHUSDT (2026-02-09 12:00 UTC; event key hash begins `a3ffbff5b233`). Its five controls were selected by the existing PUMP29 control hash key. Updated frozen manifest retains 16 events / 80 controls; no feature results have been inspected.


## Invalid-label replacements (2026-12-06; feature-blind)

First evaluation artifact `15954892355` had 14 valid event episodes and 70 valid controls. Two events were excluded by the pre-existing PUMP-02 first-crossing/prior-hour rule:
- USUSDT, event label 2026-09-23 08:00 UTC, prior +20% crossing at 07:35 UTC.
- ESPORTSUSDT, event label 2026-03-25 17:00 UTC, prior +20% crossing at 16:22 UTC.

No signal feature was used to choose replacements. Following the frozen next-hash candidate rule within the same coverage stratum, replaced Q1 USUSDT with ALLOUSDT (2026-09-19 17:00 UTC; event rank hash begins `846ed4c5836e`) and Q2 ESPORTSUSDT with XPLUSDT (2026-05-29 04:00 UTC; rank hash begins `ad26b9c19026`). Five controls each were hash-ranked from the parent artifact. Updated manifest remains 16 events / 80 controls. These replacements are now frozen before their signal values are evaluated.


## Final PUMP29 result and decision (2026-12-06)

Final workflow run `47573259612`, artifact `15954918083`: 16/16 valid events, 80/80 valid controls; 180/180 archive HEAD success; 174.835 MB compressed data passed the per-symbol and global caps. All downloaded archive size, ZIP CRC and SHA-256 checks passed.

Frozen return rule: 15/16 event hits (93.75% recall), 37/80 control alerts (46.25% FPR), matched precision 28.85%. Quartiles: Q1 4/4 and 9/20 controls; Q2 4/4 and 10/20; Q3 3/4 and 3/20; Q4 4/4 and 15/20. The predeclared FPR acceptance gate <=20% failed. PUMP29 is closed and the rule is not live-approved. No threshold tuning on this holdout.

Next: use existing PUMP24–PUMP27 development artifacts to test a distinct predeclared price-path / drawdown-recovery feature, avoiding already tested activity acceleration, trade-count acceleration, taker-buy/rush imbalance, and Sample-22 conjunction. Freeze before a separate PUMP30 validation. No live alerts/orders.
