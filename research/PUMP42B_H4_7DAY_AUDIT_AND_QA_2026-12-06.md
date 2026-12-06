# PUMP42B 7-day H4 aggTrades audit and extraction QA (2026-12-06)

## Decision
**Do not proceed with the complete 7-day H4 extraction under the existing 100 MB data cap.** The corrected archive scope requires 121,626,295 compressed bytes (121.626 MB), so the corrected workflow stopped before downloading any of those archives.

## Prior-test comparison
This remains distinct from PUMP07/PUMP08 P95/P99 tail-share tests and PUMP14 buy/sell imbalance, trade-count, large-trade concentration, and rush-trade proxy diagnostics. The proposed H4 feature family is small/medium trade-size quantile bands plus band-specific count/notional rates and inter-arrival dispersion.

## First 7-day attempt — invalid/incomplete
- Initial HEAD scope used the seven UTC dates strictly before each decision date: 209 unique symbol/day archives, all 209/209 HTTP 200, 83,998,133 compressed bytes.
- These archives were downloaded temporarily; all 209 SHA-256 sidecar checks and ZIP CRC checks passed. Temporary ZIPs were deleted after processing; raw archives were not retained.
- The first extractor attempted to calculate a trailing 6-hour feature window but did not include the decision-date partial archive. Therefore 23/35 rows had no valid recent-6h coverage; only 12/35 rows were populated (3 event, 9 control).
- **Those 12 rows are not an admissible H4 result and must not be used for feature comparison, scoring, or promotion.** This was a scope/coverage defect, not evidence for or against H4.

## Corrected scope audit
- Corrected the required archive scope to include seven complete prior UTC days for historical quantile thresholds plus the decision-date partial archive for the trailing 6-hour observation window.
- 238 unique symbol/day archives; 238/238 HTTP 200; no missing archive.
- Corrected compressed total: **121,626,295 bytes (121.626 MB)**, above the 100,000,000-byte cap.
- Corrected workflow failed closed before extraction. **No corrected-scope ZIP bodies were downloaded.**
- Audit artifact: pump42b-h4-7day-head-audit, ID 15993647320.
- Corrected audit run: 47663505622; corrected extraction workflow run: 47663515520 (stopped at the cap guard).
- Earlier first-pass extraction artifact 15992994907 is retained only as QA evidence; its feature rows are explicitly invalid due to missing decision-date archive.

## Outcome
**H4 7-day feature test: NOT COMPLETED / DATA BLOCKED.** No H4 signal-quality conclusion can be drawn. No features from the invalid 12-row output are eligible for ranking or model use. PUMP32 live scanner remains unchanged; PUMP38/PUMP40 remain no-promotion; closed holdouts untouched; default branch and MEAFLOW72 untouched; no orders or alerts added.

## Next permitted route
Do not download 121.6 MB without explicit approval to raise the cap. A shorter lookback (for example 3 completed UTC days plus decision-day partial archive) would be a separate hypothesis and requires its own HEAD-only size audit and explicit documentation. Do not relabel it as the 7-day test.
