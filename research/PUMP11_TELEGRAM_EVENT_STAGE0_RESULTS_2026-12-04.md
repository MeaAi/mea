# PUMP-11 Telegram Event Benchmark — Stage 0 Archive Metadata Results

Date: 2026-12-04  
Branch: `research/pump07-early-accumulation`  
Workflow: [47424416743](https://github.com/MeaAi/mea/actions/runs/47424416743) — completed successfully  
Artifact: `15888633615` (`pump11-telegram-event-stage0`), 12,377 bytes; expires 2027-01-03.

## Outcome

This was a HEAD-only metadata audit of Binance Vision Spot 1-minute `SYMBOLBTC` monthly archive ZIPs and matching `.CHECKSUM` files. **No market-data ZIP body was downloaded.**

- Binance announcement rows: 520
- Deduplicated announcement anchors: 338
- Distinct Binance symbols: 85
- Unique symbol-month partitions requested: 289
- Archive + checksum pairs available: 285 / 289
- Missing/error pairs: 4 / 289
- Total Content-Length of available ZIPs: **185,266,927 bytes = 185.267 MB decimal (~176.6 MiB)**
- Market ZIP downloads performed: 0

Missing archive/checksum pairs (both returned HTTP 404):
- YOYOWBTC / 2018-05
- YOYOWBTC / 2019-08
- YOYOWBTC / 2020-05
- YOYOWBTC / 2020-11

## Source-count correction

The source audit's earlier phrase “37 unique SYMBOLBTC/month partitions” was inaccurate. The 37 figure is the number of distinct calendar months; the correct count of unique symbol-month partitions is **289**. This correction does not change the 338 deduplicated event anchors.

## Decision

Stage 0 passed as a metadata/coverage audit, but the required archive payload is about **185.27 MB**, larger than the earlier rough expectation. This is only the total compressed archive size; extracted data and intermediate files will need additional temporary disk space. The four missing YOYOW months should be excluded from any analysis and documented, not imputed.

**No download, extraction, feature calculation, or event test is authorized/performed by this Stage 0 result.** Next step is to decide whether to download the 285 available archives (~185.27 MB) or narrow the sample first. Because this source represents coordinated Telegram pump announcements—not spontaneous natural pumps—and event-only windows cannot measure false alerts per coin-day, it is a research benchmark rather than a live-signal validation set.

MEAFLOW72 remains untouched. No raw data or prior artifacts were deleted.
