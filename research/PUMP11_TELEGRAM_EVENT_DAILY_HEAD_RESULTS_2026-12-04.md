# PUMP-11 Daily Archive Metadata Audit Results (2026-12-04)

Branch: `research/pump07-early-accumulation`  
Workflow: [47426036620](https://github.com/MeaAi/mea/actions/runs/47426036620) — success  
Artifact: `15891936656` (`pump11-daily-head-audit`), 48,076 bytes; expires 2027-01-03.

## Scope
HEAD-only metadata checks for Binance Vision Spot 1-minute daily `SYMBOLBTC` archives and matching `.CHECKSUM` files. For each deduplicated Binance announcement anchor, the fixed UTC day set is event date -2, -1, 0, +1. This covers a 48-hour pre-event feature window plus a 24-hour post-event response window. No market ZIP body was downloaded.

## Results

- Binance announcement rows: 520
- Deduplicated event anchors: 338
- Unique symbol-event dates: 318
- Unique daily pair/date partitions requested: 1,267
- Archive + checksum pairs available: 1,251
- Missing/error pairs: 16 (all HTTP 404, archive and checksum)
- Sum of available daily ZIP Content-Length: **28,456,972 bytes = 28.457 MB decimal (~27.14 MiB)**
- Monthly archive metadata total from prior Stage 0: 185,266,927 bytes = 185.267 MB
- Daily archives reduce the estimated compressed data volume by **84.64%** vs monthly archives.
- Market ZIP bodies downloaded: **0**

All 16 missing partitions are for YOYOWBTC, across the four dates surrounding each of the previously identified missing periods: 2018-05-10..13, 2019-08-06..09, 2020-05-12..15, and 2020-10-30..2020-11-02. Do not impute them or replace the symbol after observing outcomes; affected event windows should be marked incomplete/excluded under the pre-registered rule.

## Decision
Daily archives are substantially more efficient for the fixed event windows. The 28.457 MB estimate is compressed archive size only; extracted data and temporary files require additional space. This is a metadata PASS, not a signal-performance result.

**No data download, extraction, feature computation, or event test has been started.** Downloading the 1,251 available archives (~28.46 MB) requires separate approval. This benchmark remains limited to coordinated Telegram pump announcements and cannot by itself measure false alerts per coin-day or generalize to natural pumps.

MEAFLOW72 untouched; no prior data or artifacts deleted.
