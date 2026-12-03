# PUMP-08 — Daily aggTrades archive HEAD audit

Date: 2026-12-04  
Branch: `research/pump07-early-accumulation`  
Workflow run: [47205470487](https://github.com/MeaAi/mea/actions/runs/47205470487)  
Artifact: `pump08-daily-aggtrades-size-audit`, ID `15777320126`  
Audit commit: `78feebef91ab9ab437b4dfa3cb3da5784d07e1b5`

## Result

The daily aggTrades HEAD-only audit completed successfully.

| Check | Result |
|---|---:|
| Symbols | 16 |
| Anchors | 64 |
| Lookback | 78 days |
| Unique symbol-days | 3,483 |
| Daily aggTrades ZIP + CHECKSUM pairs checked | 3,483 |
| Both archive and CHECKSUM HTTP 200 | 3,483/3,483 |
| Missing / unknown pairs | 0 |
| Market archives downloaded | 0 |

Advertised compressed daily aggTrades total: **6,644,288,766 bytes (6.644 GB decimal)**.

Adding the separately audited monthly 1m klines archives (208,231,067 bytes) gives an estimated combined compressed download of **6,852,519,833 bytes (6.853 GB decimal)**.

Compared with monthly aggTrades archives (8,141,142,769 bytes), daily archives save 1,496,854,003 bytes (~18.4%), but still require 3,483 daily archive requests and checksum checks.

## Decision

**ACCESSIBILITY PASS; EXTRACTION DEFERRED.**

The daily archive approach is available for every required symbol-day, but it does not reduce the data volume enough to justify launching a long extraction workflow without further optimization. The HEAD audit itself took about 30 minutes, and a full extraction would require thousands of downloads and parsing operations. The current workflow's 45-minute job limit is not a credible end-to-end budget for that workload.

Do not download the 6.853 GB dataset yet. Next investigate a bounded two-stage design that retains the preregistered 16-symbol / 64-anchor sample and the exact P95 definition, but avoids downloading all raw aggTrades for every lookback day. Any alternative must still compute the exact prior-30-completed-UTC-day symbol-specific P95 threshold and the exact 6/12/24/48h P95 notional share; approximations must be labeled and cannot replace the primary feature. If no exact low-volume route exists, ask the user before a multi-GB extraction.

## Integrity

- Sample selection unchanged; no feature values used for sample selection.
- P95 remains primary; P99 secondary diagnostic only.
- 2025 development / 2026 chronological OOS remains frozen.
- No market ZIP downloaded; this is metadata-only.
- No predictive result measured.
- MEAFLOW72 untouched.
