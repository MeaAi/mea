# PUMP42C — 3-day H4 aggTrades test (2026-12-06)

## Scope and data controls
- Frozen PUMP32 candidate anchors: 35 rows, 15 event / 20 control, 18 symbols.
- Distinct lookback variant: 3 completed UTC days for per-symbol trade-quantity quantiles (P50/P80/P95), plus the decision-day partial archive to supply the decision-time trailing 6-hour observation window.
- HEAD audit: 121 unique symbol/day archives, 121/121 HTTP 200, no missing archive.
- Estimated and actual compressed bytes: 76,066,529 (76.067 MB), below the 100,000,000-byte cap.
- All 121/121 archives passed Binance SHA-256 sidecar validation and ZIP CRC integrity checks. Downloaded ZIPs were ephemeral and deleted after parsing; raw ZIPs were not retained.
- Feature coverage: 35/35 valid (15 event, 20 control); 0 invalid.
- Feature definitions: P50/P80/P95 quantity bands from the prior 3 completed UTC days; band counts/hour, quote-notional shares in trailing 6h, small+medium quote share, and band inter-arrival coefficient of variation (CV). Only trades with timestamps strictly earlier than decision_time were used in the feature window.

## Exploratory event/control comparison
No thresholds, feature weights, composite score, or live scanner changes were made. Mann–Whitney AUC is reported as descriptive rank separation (event values higher than control); p-values are two-sided and exploratory.

| Feature | Event median | Control median | AUC | p |
|---|---:|---:|---:|---:|
| small count/hour | 814.67 | 655.92 | 0.593 | 0.3593 |
| medium count/hour | 691.83 | 487.58 | 0.523 | 0.8285 |
| small quote share | 0.0300 | 0.0269 | 0.563 | 0.5375 |
| medium quote share | 0.1554 | 0.1504 | 0.523 | 0.8285 |
| small+medium quote share | 0.2008 | 0.1908 | 0.543 | 0.6769 |
| small inter-arrival CV | 1.6655 | 1.5321 | 0.653 | 0.1294 |
| medium inter-arrival CV | 1.7509 | 1.8203 | 0.467 | 0.7515 |
| large inter-arrival CV | 1.9935 | 2.0227 | 0.467 | 0.7515 |
| extreme inter-arrival CV | 1.9326 | 2.1299 | 0.497 | 0.9867 |

## Stability check by source sample
Results are not consistent across PUMP24–PUMP27. For example, small-count/hour AUC by sample: PUMP24 0.833, PUMP25 0.467, PUMP26 0.533, PUMP27 0.333. Small+medium quote-share AUC: PUMP24 0.167, PUMP25 0.733, PUMP26 0.400, PUMP27 0.944. This variability means no stable universal direction is established.

## Decision
**H4 3-day variant: exploratory test completed, no promotion.** Small inter-arrival CV has the highest descriptive AUC (0.653), but p=0.1294, sample is only 15 events / 20 controls, and chronological sample slices disagree. Other features are weaker or inconsistent. This is insufficient evidence to add any feature to PUMP32 or rank live candidates.

This is a development-only diagnostic on the same PUMP24–PUMP27 development anchors. It is not independent OOS and does not satisfy the PUMP39 promotion gate (at least 30 independent OOS events plus 150 controls, symbol/event purging, positive lift across chronological slices, and top-5 precision >=1.5x base rate).

## Preservation
- PUMP32 live scanner unchanged.
- PUMP38/PUMP40 remain no-promotion.
- Closed holdouts untouched.
- Default branch and MEAFLOW72 untouched.
- No orders, trading, or alerts added.

## Reproducibility
- Workflow run: 47664213789.
- Artifact: pump42c-h4-3day-features-and-qa, ID 15994062122.
- Artifact SHA-256: b2524f1dcf7945e8ee017398ed23fcde3b53e7ae24e6457e41f1cb61b698b233.
- Scripts: research/pump42c_h4_3day_head_audit.py and research/pump42c_h4_3day_extract.py.
