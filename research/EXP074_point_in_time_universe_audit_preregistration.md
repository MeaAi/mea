# EXP-074 — Point-in-time USD-M universe and archive-continuity audit

## Purpose
Upgrade EXP-065's 923-symbol archive-presence inventory before any wider-universe strategy test. This is a data-quality audit only; no performance simulation and no changes to MEAFLOW72 or MEAFLOW-52.

## Protected baseline
- MEAFLOW72 SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Branch is isolated from the completed EXP-073 research lineage.
- Protected main and archived MEAFLOW-52 must remain unchanged.

## Scope and method
- Enumerate USD-M monthly archive prefixes for daily klines, hourly klines, and fundingRate from Binance Vision's public S3 index.
- Restrict to USDT-quoted symbols; exclude dated delivery contracts and malformed directory names.
- For each symbol and data type, record every observed YYYY-MM archive, first/last observed month, missing months between first and last, and whether the three data types overlap in at least one month.
- Derive a conservative *archive-first-observed month* eligibility proxy. This is not an official historical listing timestamp and must not be described as one.
- Preserve symbols with partial or missing data; do not silently drop them.
- Report inventory coverage by month and symbol, plus errors and explicit limitations.
- Deterministic sorted symbol/month output.

## Acceptance gates
1. At least 95% of enumerated symbol prefixes successfully inspected.
2. No duplicate symbols or duplicate month keys.
3. Every reported month is valid YYYY-MM and lies within the audit's declared time range.
4. Missing-month intervals are explicitly surfaced; a symbol is not called continuous if any month is absent.
5. No strategy backtest is permitted from this audit alone. Before a wider-universe backtest, validate actual bar counts/timestamps for the selected period and obtain a defensible historical contract-status source. Archive-first-observed month remains only a conservative proxy.

## Known limitations
- Binance Vision archive presence does not prove exchangeInfo trading status, exact listing/delisting timestamps, or that a contract was continuously tradable.
- Monthly archive continuity does not prove intramonth candle continuity or valid OHLCV values.
- USD-M contract type and quote asset must be checked; USDT suffix alone is a coarse directory filter.
- Historical delisted contracts may be represented in archives, but missing archives do not prove the contract was not listed.
- This audit is not performance evidence and has no final-equity, return, or drawdown result.

## Status
Registered on `research/exp074-point-in-time-universe-audit`. Performance simulation: NOT RUN.
