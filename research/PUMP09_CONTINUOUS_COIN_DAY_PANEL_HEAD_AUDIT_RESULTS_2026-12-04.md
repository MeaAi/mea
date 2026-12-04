# PUMP-09 Continuous Coin-Day Panel HEAD Audit Results — 2026-12-04

## Decision summary

**PASS for metadata availability and byte sizing only; INCONCLUSIVE for data validity and prediction.** The frozen four-symbol feasibility cohort has 2,639 of 2,808 expected daily archive/checksum pairs available (93.98%). HEAD Content-Length totals 127,939,362 bytes (127.94 MB decimal). No market ZIP body was downloaded.

## Frozen scope

- Source: Binance Vision USD-M Futures daily 1m klines.
- Symbols: FUSDT, ZEREBROUSDT, PORTALUSDT, LPTUSDT.
- UTC dates: 2025-01-01 through 2026-12-03 inclusive (702 calendar days per symbol).
- Maximum: 2,808 daily ZIPs plus 2,808 .CHECKSUM endpoints.
- Method: HTTP HEAD on each ZIP and corresponding checksum URL; no response bodies requested.

## Aggregate result

| Metric | Result |
|---|---:|
| Expected archive/checksum pairs | 2,808 |
| Available pairs (ZIP and checksum both HTTP 200) | 2,639 |
| Missing pairs (ZIP and checksum both HTTP 404) | 169 |
| Availability | 93.98% |
| Known ZIP Content-Length total | 127,939,362 bytes (127.94 MB) |
| Downloaded market ZIP bodies | 0 |

## Per-symbol coverage

| Symbol | Available days | Missing days | Coverage | Longest continuous available run | Run dates | ZIP bytes |
|---|---:|---:|---:|---:|---|---:|
| FUSDT | 534/534 post-listing dates | 0 post-listing gaps | 100% | 534 days | 2025-06-18–2026-12-03 | 26,556,402 |
| ZEREBROUSDT | 701/701 post-listing dates | 0 post-listing gaps | 100% | 701 days | 2025-01-02–2026-12-03 | 35,739,102 |
| PORTALUSDT | 702/702 | 0 | 100.000% | 702 days | 2025-01-01–2026-12-03 | 35,413,458 |
| LPTUSDT | 702/702 | 0 | 100.000% | 702 days | 2025-01-01–2026-12-03 | 30,230,400 |

Pre-listing dates with no expected trading data:
- FUSDT: 2025-01-01 through 2025-06-17 (168 days); Binance launch 2025-06-18 12:45 UTC.
- ZEREBROUSDT: 2025-01-01 (1 day); Binance launch 2025-01-02 14:00 UTC.
- PORTALUSDT and LPTUSDT: no missing dates in the requested 2025-01-01–2026-12-03 panel.

Post-listing archive availability is 100% for all four symbols: zero missing daily archive/checksum pairs after each contract's launch date.

For each missing date, both the archive URL and its .CHECKSUM URL returned HTTP 404. Binance's official announcements verify that FUSDT launched on 2025-06-18 at 12:45 UTC ([FUSDT announcement](https://www.binance.com/en/support/announcement/detail/9801625522154e098d73b8245ad70646)) and ZEREBROUSDT launched on 2025-01-02 at 14:00 UTC ([ZEREBRO announcement](https://www.binance.com/en/support/announcement/detail/2e58ae9924344fbf878fcd559bfdec81)). Therefore, all 169 missing dates are pre-listing dates, not missing trading history. The first daily archives (FUSDT 2025-06-18 and ZEREBROUSDT 2025-01-02) are present but contain only the post-launch portion of their UTC days; neither is a full 24-hour session. After each contract's launch date, every expected daily archive through 2026-12-03 is available.

## Interpretation and limits

1. **Byte estimate is now measured at the HTTP metadata level.** The 127.94 MB sum is the total Content-Length reported for available daily ZIPs, not an estimate extrapolated from the Stage 0 sample.
2. **This is not data QA.** ZIP contents were not downloaded or opened. CSV schema, timestamp units, candle continuity, duplicate/missing minutes, and daily file integrity remain unverified.
3. **No silent imputation.** Missing archives are unavailable. Do not fill missing days or candles with zeros.
4. **Feasibility cohort only.** Four representatives do not establish coverage or false-alert performance across the 911-symbol universe.
5. **No predictive result.** This audit did not calculate features, train a model, tune thresholds, or test alerts.

## Decision and next gate

- Metadata availability/size gate: **PASS** for the four-symbol feasibility cohort.
- Historical minute-data validity gate: **NOT TESTED**.
- Predictive/false-alert validation gate: **NOT TESTED**.
- Download decision: **not authorized by this audit**. No market ZIPs were downloaded. A separate explicit approval is required before any ZIP body download.
- Before requesting a download, verify FUSDT's historical listing date and decide whether its pre-2025-06-18 absence should remain outside the panel. Keep the other three symbols intact; do not substitute symbols based on observed prediction performance.
- If download is later approved, download only the frozen available ZIPs, verify checksums, inspect schema/timestamps/minute continuity, and report actual compressed bytes before proceeding to feature construction.

## Reproducibility

- Workflow: [PUMP-09 continuous panel HEAD audit](https://github.com/MeaAi/mea/actions/runs/47409368842)
- Run ID: 47409368842; job ID: 145308433050.
- Branch: research/pump07-early-accumulation.
- Workflow commit: 8b9b67b2b556cb1d4ad9435ea63d3e983aa32716.
- Actions artifact: 15881596115, 168,008 bytes; expires 2027-01-03.
- Artifact SHA-256: 6906a8ed237c1fbc3af778c9a32799af2217c48ee9d9c227342ce287a0aba437.

**MEAFLOW72:** untouched. No existing artifact or raw data was deleted.
