# PUMP42 — H4 aggTrades bounded archive audit setup (2026-12-06)

## Objective
Continue the PUMP09 H4 hypothesis: test whether small/medium aggTrade size-band composition, trade-count/notional rates, and inter-arrival intensity add useful ranking information beyond PUMP32. This is distinct from prior PUMP07/PUMP08 P95/P99/large-tail tests and PUMP14 buy/sell imbalance, trade-count and large-trade concentration diagnostics. Those prior tests are excluded from repetition.

## Frozen input
- Source: `research/PUMP35_BTC_RELATIVE_DEV_ANCHORS.csv`
- Frozen PUMP32 gate: return_12h >= 1.15%; return_3h < 0.5 * return_12h; recovery_18h >= 3%.
- Expected candidate anchors: 35 (15 event, 20 control). Script fails closed if these counts differ.
- 30 completed UTC days before each candidate decision timestamp; unique symbol/day archive keys are deduplicated.
- Feature timing must end strictly before the decision timestamp. No post-decision rows may enter features.

## Bounded acquisition gate
- Added `research/pump42_h4_size_head_audit.py`.
- Added `.github/workflows/pump42-h4-size-audit.yml`.
- HEAD-only audit records HTTP status, Content-Length and URL for each required USD-M Futures daily aggTrades ZIP.
- Maximum permitted aggregate compressed download size: 100,000,000 bytes (100 MB).
- Any unavailable archive or missing size blocks download; a total above 100 MB blocks download.
- This stage downloads **zero ZIP bodies**. It is a size/coverage gate only.
- Workflow file is active on the research branch; workflow execution/result has not yet been verified in this report.

## Status and safeguards
- Status: **IMPLEMENTATION COMMITTED; ARCHIVE AUDIT PENDING; NO FEATURE TEST YET**.
- No new market data downloaded in this stage.
- No ranking score or live scanner changes.
- PUMP32/PUMP33/PUMP34 holdouts remain closed.
- PUMP38 score remains NO PROMOTION; PUMP40 robustness remains FAIL/NO PROMOTION.
- MEAFLOW72 and default/main branch untouched; no orders or trades.

## Next gate
1. Verify the PUMP42 workflow run and read its HEAD manifest.
2. If coverage is complete and total size <=100 MB, proceed with ZIP download, byte-size/SHA-256/ZIP CRC checks.
3. Compute prior-30-day per-symbol trade-size quantile bands and pre-decision band count/notional rates plus inter-arrival dispersion. Avoid reusing PUMP14 imbalance and large-tail features.
4. Evaluate only on the frozen 35 PUMP32 candidate anchors as exploratory development evidence; report event/control separation, group and symbol clustering, missingness, and candidate rank lift.
5. Do not promote to live unless a genuinely independent, chronological and symbol/event-purged OOS set meets the PUMP39 promotion protocol.
