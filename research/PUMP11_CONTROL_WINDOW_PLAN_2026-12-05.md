# PUMP-11 Matched Non-Event Control Window Plan — 2026-12-05

## Purpose

Estimate whether pre-announcement activity acceleration observed in the descriptive PUMP-11 event sample is unusual relative to non-announcement times for the same Binance Spot symbol. The HEAD-only stage selected control dates and measured archive availability/bytes; a separate bounded download now retrieves only the selected control windows.

## Event/control unit

- Event unit: one unique Binance `SYMBOLBTC` + UTC event date. If multiple Telegram groups/hours announce the same symbol on the same date, they share one control date; each event hour is retained for later feature extraction.
- Source audit enumerated 318 Binance symbol-event dates; 4 YOYOWBTC dates could not be matched because the surrounding Binance archives are unavailable. The prior complete event study contains 314 usable event units.
- A control date must be the same weekday and uses the same UTC event hour(s) as its matched event date.
- Candidate offsets: ±14, ±21, …, ±91 calendar days. This preserves weekday and avoids immediate event contamination.
- Exclude candidate dates within 7 days of any known Binance announcement date for that symbol.
- Do not reuse a control date for another event of the same symbol, and keep selected control dates at least 7 days apart for that symbol.
- Deterministic candidate ordering: increasing absolute offset; alternate before/after preference by sorted event-unit index. If a candidate's four-day archive window is unavailable, continue to the next candidate. Selection depends only on archive metadata, never price/volume outcomes.
- HEAD-only audit: 314/314 usable event units matched; 314 unique control symbol-dates; all 1,256 daily archive + CHECKSUM pairs returned HTTP 200. Estimated ZIP Content-Length total: 26,479,679 bytes (26.480 MB decimal). Four unmatched YOYOW dates remain excluded.

## Control window and data scope

For each selected control date, use daily Binance Spot 1m `SYMBOLBTC` archives for UTC dates control-2, control-1, control, control+1. This matches the event window's 48h pre-period and 24h post-period.

The HEAD audit itself requested only metadata. The bounded follow-up downloader fetches only the 1,256 selected ZIPs, verifies Binance SHA-256, ZIP CRC, single CSV member, 12-column kline shape, UTC date/minute alignment, increasing timestamps, OHLC relationships, and nonnegative volumes. Raw ZIPs are preserved as a time-limited Actions artifact, not committed to Git.

## Later comparison

Extract the same frozen features used in the event study from the selected control windows. Compare event/control distributions by paired symbol, weekday, UTC clock, and matching event-hour(s). Report matched sample size, paired differences, uncertainty clustered by symbol, missing-bar coverage, and outcome diagnostics separately. No threshold tuning or model fitting until the matched comparison is complete.

## Limitations

These controls are matched non-announcement windows, not independently verified “no pump” periods. They can contain spontaneous price surges. The Telegram event set is coordinated announcements, not natural-pump ground truth. Control matching alone does not establish causality or a live early-warning model.
