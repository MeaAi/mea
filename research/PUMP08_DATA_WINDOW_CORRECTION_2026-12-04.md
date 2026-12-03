# PUMP-08 — Exact data-window correction and reduced cost estimate

Date: 2026-12-04  
Branch: `research/pump07-early-accumulation`  
Corrected manifest commit: `546a92e1377d30a7f0307a01e6a0cac299fc62c4`  
Validation-plan correction commit: `667668f942e5e79e06cab6bb1bd730395d209a8e`

## Why the original 78-day offset was excessive

The frozen primary feature uses:
- a 48-hour pre-anchor scoring window; and
- for every minute in that window, a P95 threshold computed from the previous 30 completed UTC calendar days.

Therefore the earliest minute in the 48-hour window needs 30 completed UTC days before it. With daily archives, the exact required date span is anchor UTC date minus 32 days through anchor UTC date, inclusive: 33 calendar dates. The initial 78-day date offset (79 dates inclusive) was inherited from a conservative PUMP-07 extraction envelope and is not required by the PUMP-08 feature definition.

This is a data-coverage correction only. Symbols, event/control timestamps, deterministic selection, labels, feature definition, 2025 development / 2026 OOS split, and P95/P99 roles are unchanged. No feature values or outcomes were used.

## Recomputed archive cost from the completed 78-day HEAD audit

The original daily audit is a superset containing every corrected required symbol-day. Filtering its recorded Content-Length values to the exact 33-date spans gives:

| Metric | Result |
|---|---:|
| Symbols | 16 |
| Anchors | 64 |
| Unique symbol-days | 1,813 |
| Daily aggTrades ZIP + CHECKSUM pairs | 1,813 |
| Daily aggTrades advertised compressed bytes | 3,141,824,590 |
| Daily aggTrades decimal GB | 3.142 |
| Monthly 1m klines advertised compressed bytes | 208,231,067 |
| Combined estimated compressed bytes | 3,350,055,657 |
| Combined decimal GB | 3.350 |
| Reduction vs 78-day daily aggTrades estimate | 52.7% |

This is a byte estimate from HEAD metadata, not downloaded data. The exact reduced daily set is being independently re-audited against the corrected manifest:
- Daily audit run: [47211255664](https://github.com/MeaAi/mea/actions/runs/47211255664)
- Monthly klines audit run: [47211255199](https://github.com/MeaAi/mea/actions/runs/47211255199)

## Decision

The original 6.853 GB estimate is superseded by the corrected ~3.350 GB estimate, pending the two fresh HEAD audit completions. No market archive has been downloaded. Do not begin extraction until both audits complete and the extractor's runtime/disk strategy is checked.

## Integrity

P95 remains the sole primary feature; P99 remains secondary diagnostic. The corrected data window is the minimum needed to calculate the frozen exact feature for all 6/12/24/48h windows. No sample selection changes. MEAFLOW72 remains untouched.
