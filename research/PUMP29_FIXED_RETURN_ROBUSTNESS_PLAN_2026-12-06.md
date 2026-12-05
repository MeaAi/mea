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
