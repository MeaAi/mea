# PUMP-11 Daily Binance Archive Download and Structural QA — 2026-12-05

## Scope

- Branch: `research/pump07-early-accumulation`
- Downloader fix commit: `61f174651014d16085acfed3f534521c2f84034e`
- Successful workflow: [47433843838](https://github.com/MeaAi/mea/actions/runs/47433843838)
- Artifact: `15894582659`, `pump11-daily-raw-sha256-verified`, 28,093,776 bytes; expires 2027-01-03.
- Market: Binance Spot 1m klines, `SYMBOLBTC`; per unique Binance event date, UTC days event-2, event-1, event, event+1.
- Event source: SystemsLab-Sapienza `pump_telegram.csv`; coordinated Telegram announcements, not natural-pump ground truth.

## Download and cryptographic integrity

| Item | Result |
|---|---:|
| Source rows | 1,110 |
| Binance announcement rows | 520 |
| Deduplicated Binance anchors | 338 |
| Unique symbol-event dates | 318 |
| Requested daily partitions | 1,267 |
| SHA-256 + ZIP CRC + CSV-member verified | 1,251 |
| Expected HTTP 404 | 16 |
| Other download/checksum/ZIP errors | 0 |
| Sum of verified raw ZIP bytes | 28,456,972 (28.457 MB decimal) |
| Uploaded artifact ZIP bytes | 28,093,776 |

All 1,251 available daily archives were retained in the artifact. The 16 missing partitions are exclusively YOYOWBTC: 2018-05-10..13, 2019-08-06..09, 2020-05-12..15 and 2020-10-30..2020-11-02. They match the prior HEAD-only audit. The downloader now treats HTTP 404 as an expected missing partition, does not retry it, and continues; other errors still fail the workflow.

## Local structural QA of the downloaded artifact

The artifact was downloaded and inspected. It contains 1,251 raw daily ZIPs plus `partition_manifest.csv` and `download_summary.json`.

- All 1,251 nested ZIPs opened successfully; each contained exactly one CSV member.
- Every CSV parsed as 12-column Binance Spot kline data.
- Total parsed minute-kline rows: **1,794,616**.
- All open timestamps were UTC-minute aligned, strictly increasing within each file, and inside the requested UTC date.
- No invalid OHLC relationships were found.
- No negative base-volume, quote-volume, or taker-buy volume values were found.
- 1,223/1,251 files contain 1,440 rows. The remaining files contain fewer rows; 28 files have at least one multi-minute timestamp gap. Across all files, 6,824 of the theoretical 1,801,440 minute slots have no row. Binance spot klines can omit intervals with no trades; these are retained as absent observations and must not be silently interpreted as zero-price candles. The maximum observed intra-file timestamp gap was 601 minutes.

## Event-window coverage

The 16 missing YOYOWBTC days affect five deduplicated Binance announcement anchors across four symbol-event dates:

- YOYOW, 2018-05-12 18:00 and 18:02 UTC
- YOYOW, 2019-08-08 16:00 UTC
- YOYOW, 2020-05-14 16:00 UTC
- YOYOW, 2020-11-01 18:00 UTC

Those five anchors are excluded from any complete-window event analysis. The remaining **333/338 anchors (98.52%)**, covering **314 symbol-event dates**, have all four requested daily partitions available. No missing bars or windows are imputed, and no replacement symbols/events are selected.

## Decision

- **PASS:** download, SHA-256, ZIP integrity, CSV schema, timestamp alignment, and OHLCV sanity checks for all available archives.
- **PASS with explicit exclusions:** 333 Binance announcement anchors have complete four-day archive coverage.
- **INCONCLUSIVE:** predictive value. No early-warning feature or model has been tested here.
- Important limitation: this is a coordinated announcement benchmark. Announcement time is not guaranteed to equal the market pump's true onset; this benchmark alone cannot establish natural-pump recall or false alerts per coin-day.

## Next research gate

Before any predictive claim, freeze a small descriptive event-study specification using only pre-announcement observations. Respect absent no-trade minutes, exclude the five YOYOW anchors, and prevent same-symbol nearby announcements from leaking across train/test partitions. Do not tune thresholds on the same event sample. A separate control-window source/sample is required to estimate false-alert rates.

MEAFLOW72 remains untouched. No raw archive or existing artifact was deleted.
