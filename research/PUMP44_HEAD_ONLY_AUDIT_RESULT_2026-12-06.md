# PUMP44 — HEAD-only Binance Vision archive audit result

Date: 2026-12-06  
Branch: `research/pump14-microstructure-sample`  
Status: **AUDIT COMPLETE / FULL 16-SYMBOL FRAME BLOCKED / NO ZIP DOWNLOAD**

## Scope and method

- Frozen prospective frame: 16 symbols from PUMP08's feature-blind, four-stratum hourly-coverage sample; no symbol substitutions.
- Requested dates: 2026-12-03, 2026-12-04, 2026-12-05 (three completed UTC days) plus 2026-12-06 (same-day partial).
- 64 daily archive URLs were checked using HTTP HEAD only. The corresponding 64 `.CHECKSUM` sidecar URLs were also checked using HEAD.
- No ZIP body was requested or downloaded. The hard compressed-size cap remained 100,000,000 bytes.

## Results

| Measure | Result |
|---|---:|
| Symbols | 16 |
| Expected archive/date pairs | 64 |
| Archive HTTP 200 | 42/64 |
| Checksum HTTP 200 | 42/64 |
| Missing/unavailable pairs | 22/64 |
| Known archive bytes (only HTTP 200 with positive Content-Length) | 86,216,595 |
| Known archive size | 86.217 MB decimal |
| ZIP body bytes downloaded | **0** |
| Workflow | 47668484360 — success |

All 22 unavailable pairs returned HTTP 404 for both archive and checksum sidecar:

1. **2026-12-06 same-day partial:** all 16 symbols returned 404. Binance Vision's daily archive endpoint did not expose a partial daily ZIP at audit time. Therefore the protocol's request for a same-day partial daily archive is not a viable assumption; the trailing six-hour pre-decision window needs a separate timestamped aggTrades collection method, not a daily archive.
2. **2026-12-03 to 2026-12-05:** ZKJUSDT and MITOUSDT returned 404 for all three completed days (6 pairs). These two frozen-frame symbols have no archive coverage in this requested window. They are marked unavailable; no replacement symbols were selected.

For the remaining 14 symbols, all three completed-day archive/checksum pairs were available (42/42). Their known aggregate size is 86,216,595 bytes, below the 100 MB cap. This does **not** authorize downloading: the frozen 16-symbol frame is incomplete, and the same-day partial source design must first be corrected.

## Interpretation and decision

- This is a **data availability / protocol feasibility result**, not a test of the small-trade inter-arrival feature and not evidence for or against its predictive value.
- Full PUMP44 frame gate: **FAIL / BLOCKED** because 2/16 symbols lack the required three-day archive coverage and the daily archive endpoint does not provide the requested current-day partial archive.
- No ZIP downloads, no feature extraction, no prospective observation period started, no OOS performance test.
- No symbol substitutions. No relaxation of the 100,000,000-byte cap.
- No scanner changes, alerts, orders, or trading. Default branch and MEAFLOW72 untouched.

## Required correction before any collection

1. Keep the 16-symbol frame frozen and explicitly record ZKJUSDT/MITOUSDT as unavailable; do not replace them. The prospective dataset must carry symbol-level missingness.
2. Redefine trailing six-hour data acquisition as a timestamp-bounded aggTrades REST/stream collection before decision time. Daily archives are only for the three completed-day quantity-band history.
3. Re-audit the corrected scope and estimate transfer volume before downloading. Do not start collection until the corrected source and coverage rules are validated.
4. Preserve PUMP39 promotion gates: at least 30 independent OOS events and 150 controls; chronological split and symbol/event purging; Top-5 precision at least 1.5x candidate base rate; positive lift in every chronological slice; false alerts per coin-day.
5. PUMP42C's 35 development anchors remain excluded from prospective OOS evidence.

## Reproducibility

- Workflow run: [47668484360](https://github.com/MeaAi/mea/actions/runs/47668484360)
- Artifact: `pump44-head-only-audit`, ID `15995706226`
- Artifact SHA-256: `4f2d39c742eee494767454e0f596040c5d41525467e469679018a4cc978aa374`
- Audit script: `research/pump44_prospective_head_audit.py`
- Workflow: `.github/workflows/pump44-prospective-head-audit.yml`
- Script commit: `1d8c6a53498e8ee01bab2d4f9f09947dde2f5623`
- Workflow commit: `d36894937db6d1abde47825a1e9f9f72f8977ce0`
