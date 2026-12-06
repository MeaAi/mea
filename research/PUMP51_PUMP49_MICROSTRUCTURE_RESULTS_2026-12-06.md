# PUMP51 — PUMP49 aggTrades microstructure benchmark results (2026-12-06)

Branch: `research/pump14-microstructure-sample`  
Workflow run: [47677881937](https://github.com/MeaAi/mea/actions/runs/47677881937)  
Artifact: `15999112809` (`pump51-pump49-microstructure-results`, 101,301 bytes)  
Status: **DEVELOPMENT BENCHMARK COMPLETE / NO PROMOTION**

## Data integrity and sample
- Frozen PUMP24–PUMP27 development sample: 144 anchors = 24 events + 120 controls, 24 symbols.
- Required archive set: 128 Binance USD-M daily aggTrades ZIPs, all HEAD 200 with known content length.
- HEAD-estimated total: 90,688,921 bytes (90.689 MB). Actual downloaded total matched exactly.
- All 128 archives passed Binance `.CHECKSUM` SHA-256 sidecar validation and ZIP CRC validation.
- Raw ZIPs were deleted after parsing; only compact feature CSV, metrics and verification manifest were uploaded.
- No PUMP32/PUMP33/PUMP34 holdout data was opened.

## Frozen evaluation
- Leave-one-symbol-out cross-validation (24 symbol groups); all rows for a symbol were held out together.
- Random Forest: 200 trees, max_depth=5, original imbalanced sample, no class balancing, no hyperparameter or threshold tuning.
- Configurations: 30s chunks / 60m window; 25s / 7h; separate fast 5s / 35m literature variant; each microstructure set also combined with the four existing price/market features.
- Same-ms + same-aggressor grouping with >=2 aggTrade rows is only a rush-trade proxy, not original-order reconstruction.
- Probability threshold 0.5 is a diagnostic convention only. The matched sample's 16.7% event share is design-induced and is not a live probability threshold.

## Results

| Model/configuration | ROC-AUC | PR-AUC (AP) | Precision @0.5 | Recall @0.5 | Control FPR | Top-10 precision |
|---|---:|---:|---:|---:|---:|---:|
| Existing price baseline | **0.7427** | **0.3683** | 0.4615 | 0.2500 | 0.0583 | **0.40** |
| Rush microstructure 30s / 60m | 0.5660 | 0.1946 | 0.1667 | 0.0417 | 0.0417 | 0.20 |
| Rush microstructure 25s / 7h | 0.5434 | 0.1993 | 0.1111 | 0.0417 | 0.0667 | 0.10 |
| Rush microstructure 5s / 35m | 0.5208 | 0.2433 | 0.6667 | 0.0833 | 0.0083 | 0.20 |
| 30s / 60m + price | 0.6955 | 0.2874 | 0.1429 | 0.0417 | 0.0500 | 0.30 |
| 25s / 7h + price | 0.6969 | 0.2715 | 0.2308 | 0.1250 | 0.0833 | 0.10 |
| 5s / 35m + price | 0.6830 | 0.2914 | 0.0000 | 0.0000 | 0.0417 | 0.30 |

- The 5s/35m microstructure-only model flagged only 3 rows at 0.5 (2 event, 1 control); its ROC-AUC was 0.5208 and top-20 precision only 0.10. The high point precision is therefore a tiny alert-count effect, not robust ranking evidence.
- Existing PUMP32 deterministic rule on the same 144 development rows: 35 candidates, 15 event / 20 control; precision 42.86%, recall 62.50%, control FPR 16.67%. This is a fixed rule result, not a directly equivalent CV model comparison.
- All microstructure-only configurations underperformed the price-only baseline on both ROC-AUC and PR-AUC. Adding microstructure features to price features also reduced both metrics versus price-only.

## Decision
**PUMP49 RUSH-ORDER MICROSTRUCTURE DOES NOT ADD VALUE ON THIS DEVELOPMENT SAMPLE / NO PROMOTION.** The literature's published F1/precision/recall values were achieved on different, verified scheduled P&D datasets and do not transfer to this natural +20%/48h matched sample. Do not tune thresholds on these same 144 rows to rescue the result. Do not repeat same-ms grouping as a new hypothesis.

This is not independent out-of-sample evidence: PUMP24–PUMP27 development anchors were already used in prior PUMP32/PUMP36/PUMP38/PUMP40 work. Results are exploratory and do not justify live scanner changes. A separate future chronological, symbol/event-purged sample is required for any promotion claim.

## State
- PUMP49 benchmark completed; candidate not promoted.
- No threshold sweep, hyperparameter tuning, or holdout access.
- No raw archive retained in GitHub; no raw ZIPs in result artifact.
- No live alert, scanner or order changes. MEAFLOW72/default branch unchanged.
