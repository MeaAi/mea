# PUMP-11 Matched Non-Event Control Window Plan — 2026-12-05

## Purpose

Estimate whether the pre-announcement activity acceleration observed in the descriptive PUMP-11 event sample is unusual relative to non-announcement times for the same Binance Spot symbol. This stage is metadata-only: it selects candidate control dates and measures archive availability/bytes. It does not download market ZIP bodies.

## Event/control unit

- Event unit: one unique Binance `SYMBOLBTC` + UTC event date. If multiple Telegram groups/hours announce the same symbol on the same date, they share one control date; each event hour is retained for later feature extraction.
- Expected event units: 314 complete symbol-event dates from the prior event study.
- A control date must be the same weekday and uses the same UTC event hour(s) as its matched event date.
- Candidate offsets: ±14, ±21, …, ±90 calendar days. This preserves weekday and avoids immediate event contamination.
- Exclude candidate dates within 7 days of any known Binance announcement date for that symbol.
- Do not reuse a control date for another event of the same symbol, and keep selected control dates at least 7 days apart for that symbol.
- Deterministic candidate ordering: increasing absolute offset; alternate before/after preference by sorted event-unit index. If a candidate's four-day archive window is unavailable, continue to the next candidate. Selection depends only on archive metadata, never price/volume outcomes.

## Control window and metadata scope

For each candidate control date, inspect daily Binance Spot 1m `SYMBOLBTC` archives and `.CHECKSUM` endpoints for UTC dates control-2, control-1, control, control+1. This matches the event window's 48h pre-period and 24h post-period.

Only HTTP HEAD metadata is requested. Record archive Content-Length, checksum endpoint status, and missing/error counts. Do not fetch ZIP bodies. Report unique selected control dates, matched event units, requested partitions, available partitions, compressed-byte estimate, and excluded events.

## Later comparison

If coverage and byte size are acceptable, use a separate controlled download of only selected control windows. Then extract the same frozen features and compare event/control distributions by paired symbol and UTC clock. No threshold tuning or model fitting until the matched comparison is complete. Event rows and controls are not independent when symbols repeat; uncertainty must cluster by symbol and nearby windows.

## Limitations

These controls are matched non-announcement windows, not independently verified “no pump” periods. They can contain spontaneous price surges. The Telegram event set is coordinated announcements, not natural-pump ground truth. Control matching alone does not establish causality or a live early-warning model.
