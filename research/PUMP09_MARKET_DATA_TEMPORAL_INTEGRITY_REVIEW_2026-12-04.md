# PUMP-09 market-data temporal integrity review — 2026-12-04

Branch: `research/pump07-early-accumulation`
Scope: public-source documentation and open data-quality reports; metadata/research only. No market ZIP downloaded. MEAFLOW72 untouched.

## USD-M futures metrics: temporal semantics are not stable enough for causal features

Public issue #491 in Binance's `binance-public-data` repository reports:
- Before 2026-06-25, daily metrics rows were end-labelled; from 2026-06-25 they were observed as start-labelled, creating duplicate midnight labels with different values across adjacent daily files.
- On 2026-11-16, a follow-up reports that the convention flipped back to end-labelled, even though the timestamp label range still looked like the start-labelled format.
- The same report notes that the 5-minute taker-flow field and OI snapshots align differently across those periods. The issue remains open in the public repository at audit time.

Public issue #513 separately asks Binance to clarify field definitions, statistical populations, timestamps, first-publication availability, duplicate-row treatment, and missing-value semantics; it is also open at audit time.

These are community-reported observations, not an official Binance correction or confirmed specification. They are nevertheless sufficient to block unverified point-in-time use: a naive timestamp join or midnight de-duplication can leak up to five minutes of future data or select conflicting rows.

Sources:
- https://github.com/binance/binance-public-data/issues/491
- https://github.com/binance/binance-public-data/issues/513
- https://developers.binance.me/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data

## Funding-rate archive limitation

Binance's public-data README documents daily/monthly archive availability and the Spot timestamp-unit change, but does not document a historical USD-M metrics schema or a funding archive schema/first-publication timeline. The USD-M REST docs describe funding-rate history records with `fundingTime`, `fundingRate`, and associated mark price, but a settlement-history record alone does not prove when the final value first became observable before settlement.

Sources:
- https://github.com/binance/binance-public-data/blob/master/README.md
- https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Get-Funding-Rate-History

## Decision

| Data family | Current decision | Reason |
|---|---|---|
| USD-M metrics / OI / long-short ratios | BLOCKED for causal prediction | Timestamp convention changes, duplicate labels, unresolved field semantics and first-publication time |
| Funding-rate history | BLOCKED for pre-settlement prediction until publication timing is established | Historical settlement record does not by itself prove prior observability |
| 1m/5m klines | Eligible for limited causal price/volume research after timestamp alignment QA | Documented archive/API mapping; still requires point-in-time joins and continuous coverage |
| Spot/futures joins | Requires source-specific timestamp normalization | Binance README states Spot timestamps from 2025-01-01 are microseconds; USD-M futures examples are milliseconds |

## Smallest defensible next step

Do not download a broad metrics/funding panel. If H1/H2 is revisited, first run a narrowly scoped schema/timing check on a handful of dates bracketing the reported convention changes (including 2026-06-24/25 and 2026-11-15/16), plus one earlier anomalous-date sample. Before downloading even these samples, perform HEAD-only byte checks, record exact file paths and sizes, then request approval if any ZIP bytes are needed. Validation must compare metrics against independent 5m klines / documented REST semantics, preserve duplicate rows, and establish the earliest availability time. If that cannot be established, reject metrics as a historical predictor source.

No market ZIP downloaded, no feature test run, no artifacts deleted. The next practical path remains a compact kline-only continuous panel if its exact cost can be kept small; it must include non-event coin-days and point-in-time labels before false-alert rates can be measured.
