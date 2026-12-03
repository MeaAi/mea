# PUMP-08 — HEAD-only archive size audit

Date: 2026-12-04  
Branch: `research/pump07-early-accumulation`  
Workflow run: [47202575341](https://github.com/MeaAi/mea/actions/runs/47202575341)  
Artifact: `pump08-p95-size-audit`, ID `15772482878`  
Audit commit: `bf9016eb5ef5c7ad29cd980d5ed8f1702ebe77e6`

## Result

The HEAD-only audit completed successfully.

| Check | Result |
|---|---:|
| Symbols | 16 |
| Event anchors | 32 |
| Control anchors | 32 |
| Total anchors | 64 |
| Unique symbol-month partitions | 140 |
| Archive + CHECKSUM pairs checked | 280 |
| Pairs with HTTP 200 for both endpoints | 280/280 |
| Missing / unknown pairs | 0 |
| Market archives downloaded | 0 |

Total advertised compressed archive size: **8,349,373,836 bytes (8.349 GB decimal)**.

By archive type:
- aggTrades: **8,141,142,769 bytes (8.141 GB; 97.5%)**
- 1m klines: **208,231,067 bytes (0.208 GB; 2.5%)**

Largest symbol contributions:
- 1000PEPEUSDT: 2.586 GB
- PIPPINUSDT: 0.812 GB
- WLDUSDT: 0.730 GB
- FUSDT: 0.584 GB
- ZEREBROUSDT: 0.550 GB

## Decision

**ACCESSIBILITY PASS; EXTRACTION NOT APPROVED YET.**

All monthly archive/checksum endpoints exist, but 8.349 GB compressed is a substantial download, and almost all of it is full-month aggTrades data. The audit did not download any market data and does not establish that extraction will fit the runner's disk/time budget.

Before downloading, test a daily-archive design limited to the exact per-anchor 78-day history. This should avoid downloading unrelated days contained in full monthly archives. The daily design must preserve the same frozen 64 anchors, previous-30-completed-UTC-day P95 threshold calculation, 48-hour anchor-exclusive feature windows, symbol-local chronological rolling state, checksum validation, and missing-day QA. It must not use feature values to alter the sample.

If daily archives are unavailable or do not materially reduce total bytes, return to the user with the measured cost before any multi-GB extraction.

## Research integrity

- P95 notional share remains the sole primary feature.
- P99 remains secondary diagnostic only.
- 2025 remains development; 2026 remains chronological OOS.
- No predictive result has been measured in PUMP-08 yet.
- MEAFLOW72 was not modified.
