# PUMP50 — PUMP49 aggTrades artifact coverage audit (2026-12-06)

Branch: `research/pump14-microstructure-sample`  
Status: **AUDIT ONLY / INSUFFICIENT COVERAGE / NO PERFORMANCE TEST**

## Scope
Determine whether existing Actions artifacts can supply transaction-level aggTrades for the PUMP49 literature configurations (30-second chunks / 60-minute rolling window and 25-second chunks / 7-hour rolling window) over the 24-event + 120-control development sample. No holdout data may be opened and no new market ZIPs may be downloaded without a size/coverage gate.

## Inspected existing artifacts

### Artifact 15939447791 — `pump14-raw-aggtrades-and-features`
- Existing artifact ZIP size: **14,150,848 bytes (14.151 MB decimal)**.
- Downloaded only this pre-existing Actions artifact for internal file/manifest inspection; no new Binance market-data archive was requested.
- Internal manifest: **25 symbol-day partitions across 4 symbols**:
  - FUSDT: 2026-09-07–10 and 2026-12-02–04 (7 days)
  - PORTALUSDT: 2026-11-23–26 and 2026-12-02–04 (7 days)
  - ZEREBROUSDT: 2026-10-10–13 and 2026-12-02–04 (7 days)
  - LPTUSDT: 2026-12-02–04 (3 days)
- The artifact includes raw daily aggTrades ZIPs and derived 1m/5m CSVs. It is a narrow PUMP14 sample, not coverage of 144 event/control anchors. Its date partitions cannot be generalized to other symbols or dates.

### Artifact 15941269218 — `pump14-event-control-aggtrades`
- Existing artifact metadata: **51,954,xxx bytes (~51.95 MB)** (exact byte count is in GitHub Actions artifact inventory).
- Its workflow run 47541951755 and workflow source were inspected without downloading the ZIP.
- The workflow's frozen `pairs.csv` contains only four pairs (FUSDT, LPTUSDT, PORTALUSDT, ZEREBROUSDT): **4 events + 4 controls**, with daily archives around those eight timestamps. This is not the PUMP49 24-event + 120-control sample.

### Other previously audited sources
- PUMP24–PUMP27/PUMP36 compact combined development artifact contains 144 event/control anchor rows and price/market-basket features, but is not a raw aggTrades archive. It cannot reconstruct sub-minute rush-order features.
- PUMP42C's 35-anchor, three-day aggTrades sample is a separate small-quantity/inter-arrival-CV experiment. It is not a complete 144-anchor, 30-day history for PUMP49.
- The existing PUMP14 code does implement same-millisecond + same-aggressor grouping (>=2 aggTrade rows) as a rush-trade proxy, but its tested sample is narrow. Do not describe same-ms grouping itself as a novel, untested idea.

## Coverage decision
**NO EXISTING ARTIFACT VERIFIED AS COMPLETE FOR PUMP49'S 24 + 120 ANCHORS.**

The 14.151 MB PUMP14 raw artifact covers only four symbols and 25 symbol-days. The 51.95 MB PUMP14 event/control artifact's workflow manifest covers four event/control pairs. Neither supplies the complete PUMP49 sample. The 144-row PUMP24–PUMP27 development table has no raw sub-minute trades.

A separate PUMP42 H4 audit already found that a 30-completed-UTC-day history for its frozen 35 PUMP32 candidates required 811 archives / **577,699,337 bytes (577.699 MB)** and was blocked by the 100 MB download ceiling. This is a different anchor frame, so its size must not be misrepresented as the exact PUMP49 requirement; it does show why a new PUMP49 archive set must be HEAD-audited before any download.

## Decision / next gate
- PUMP49 remains **LITERATURE BENCHMARK ONLY / FEATURE TEST NOT RUN**.
- Do not download the 162.3 MB PUMP24–PUMP27 combined pricepath artifact to search for raw trades; prior metadata and compact-table audits do not establish that it contains aggTrades.
- Next permissible step: create a frozen manifest of the exact PUMP49 24 event + 120 control anchor symbol/timestamps, calculate the unique symbol-day requirements for the chosen lookback/window, then HEAD-only audit HTTP status and content length. Stop if any archive size is unknown or total exceeds the existing 100,000,000-byte ceiling. No threshold/model fit before the data gate passes.
- No new market data downloaded; no features or model trained; no holdout opened; no live alert/order/scanner change. MEAFLOW72 and default branch unchanged.
