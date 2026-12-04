# PUMP-09 Stage 0 HEAD-only archive inventory results — 2026-12-04

## Status and integrity

- Workflow: [Run 47408268472](https://github.com/MeaAi/mea/actions/runs/47408268472), completed successfully.
- Branch: `research/pump07-early-accumulation`; commit: `41f761435f6ede0758b773913d474de3796973de`.
- Source manifest: `research/PUMP08_SAMPLE_MANIFEST.json`.
- Pre-registered feasibility sample: FUSDT (stratum 1), ZEREBROUSDT (2), PORTALUSDT (3), LPTUSDT (4); 16 anchors.
- 737 unique archive/checksum pairs were checked using HTTP HEAD metadata.
- Result artifact: `pump09-stage0-archive-inventory`, artifact ID `15880646110`, compressed size **46,067 bytes**; SHA-256 from GitHub artifact metadata: `39d8658bac32b66bd2ccbbd79f48ba8acc9e59a7847ec841f6649436f9254506`.
- Inventory JSON reports `downloaded_market_zip_count = 0`. No market ZIP body was downloaded. The only downloaded file was the 46 KB metadata report artifact.

## HEAD Content-Length totals

Total known archive bytes across the sampled source families: **22,297,006 bytes (~22.30 MB decimal)**. These are estimated ZIP sizes, not downloaded data.

| Source family | Archive/checksum pairs | HTTP 200 pairs | Missing/unknown | Known ZIP bytes |
|---|---:|---:|---:|---:|
| USD-M metrics | 461 | 461 | 0 | 5,153,425 |
| USD-M 1m klines | 48 | 48 | 0 | 2,402,908 |
| Mark-price 1m klines | 48 | 48 | 0 | 1,155,879 |
| Index-price 1m klines | 48 | 48 | 0 | 1,119,530 |
| Premium-index 1m klines | 48 | 48 | 0 | 1,093,778 |
| Spot 1m klines (daily) | 48 | 33 | 15 | 1,213,478 |
| Spot klines (monthly) | 13 | 10 | 3 | 10,122,632 |
| Funding rate (monthly) | 23 | 23 | 0 | 35,376 |
| **Total** | **737** | **719** | **18** | **22,297,006** |

The 18 unavailable pairs are all Spot: 15 daily files (FUSDT 2025-10-08/09/10; ZEREBROUSDT 2025-06-07/08/09/20/21/22, 2026-07-17/18/19, 2026-09-02/03/04) and 3 monthly files (ZEREBROUSDT 2025-06, 2026-07, 2026-09). Their archive and checksum endpoints both returned HTTP 404. This is an availability gap, not evidence of zero trading or a valid zero value. Per the user's partial-coverage rule, Spot-derived features must exclude these missing intervals; Futures-only features do not depend on Spot.

## Interpretation / next decision

1. **Lowest-cost causal candidate:** sampled USD-M 1m klines are available for all 48 daily pairs at an estimated **2.40 MB**. This supports only the sampled windows, not a broad continuous coin-day false-alarm evaluation. Existing retained event-window data should be reused before downloading even this small amount.
2. **Potential basis/context inputs:** mark + index + premium klines together are about **3.37 MB** in this sample, all 144 pairs available. They are not required for a first kline-only pass; add only if a preregistered feature needs them.
3. **Metrics:** 461/461 pairs are reachable, estimated **5.15 MB**, but this is availability only. It does not resolve the previously documented 2026 timestamp discontinuity, column semantics, or first-publication/point-in-time availability. Metrics/OI/long-short features remain BLOCKED for causal prediction until a tiny separately approved ZIP inspection establishes these facts.
4. **Spot:** daily Spot sample is partially available; monthly total includes 3 missing ZEREBRO months. Do not require Spot for Futures-only experiments and do not impute missing Spot.
5. **Funding:** only 35 KB estimated, but historical settlement rows do not establish when values first became available. Keep blocked as a pre-settlement predictor pending point-in-time validation.

## Decision

**PASS — metadata inventory completed; NO market-data download.** The sample confirms source availability and approximate byte costs only. It does not verify ZIP member schemas or establish predictive value.

No new market ZIP has been downloaded or extracted. No existing artifact was deleted. MEAFLOW72 main strategy and branch remain untouched.

## Next gated action

Reuse the already-retained PUMP-07 kline/event-window data first. If a genuinely new continuous coin-day kline panel is still required, prepare a separately preregistered, minimal Futures-kline-only scope and exact HEAD byte estimate; do not add metrics, funding, Spot, mark/index/premium by default. Any ZIP download/schema inspection requires a distinct explicit approval and must preserve raw timestamps, checksums, and availability metadata.
