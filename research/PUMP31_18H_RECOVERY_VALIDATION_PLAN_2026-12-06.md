# PUMP31 — 18h recovery-from-low confirmation (2026-12-06)

## Status
PREREGISTERED independent 2025 validation. No PUMP31 feature values have been evaluated.

## Development-only feature discovery
Using PUMP24–PUMP27 development episodes and existing daily aggTrades artifacts, reconstructed the trailing 18h price range at the 6h-lead decision time. Feature definition:
`recovery_18h_from_low = decision_price / minimum_trade_price_in_trailing_18h - 1`.
Decision price is the last trade at or before the decision timestamp; no forward fill. The feature describes rebound from the local 18h low.

Base signal: `return_12h >= +1.15%` at 6h lead.
Candidate: BASE AND `recovery_18h_from_low >= 4.0%`.

Development metrics (24 events / 120 controls):
- Base: 17/24 event hits (70.8%), 34/120 controls (28.3%), matched precision 33.3%.
- Candidate: 16/24 event hits (66.7%), 20/120 controls (16.7%), matched precision 44.4%.
- The 4.0% recovery threshold retained 16/17 base event hits and removed 14/34 base control alerts. The 4.0% cutoff was selected only from PUMP24–PUMP27; PUMP29/PUMP30 recovery values have not been inspected.

Batch results (candidate event hits / base-hit events; candidate control alerts / base control alerts):
- PUMP24: 4/4; 3/5.
- PUMP25: 3/3; 3/8.
- PUMP26: 4/5; 4/9.
- PUMP27: 5/5; 10/12.
This is development-selected and shows batch heterogeneity, especially PUMP27's high control rate. PUMP31 must independently validate it.

## Frozen PUMP31 rule
At exactly 360 minutes before minute-level event onset:
- Base comparator: `return_12h >= 0.0115`.
- Primary candidate: `return_12h >= 0.0115 AND recovery_18h_from_low >= 0.04`.
No additional feature, threshold, or lead-time changes.

## Frozen sample
Parent artifact `15701271584`; 2025 event population, filters `h=24h`, `th=0.2`, `watch=true`, >=5 linked controls. Exclude all symbols used in previous PUMP14/PUMP23–PUMP30 samples/QA. Select four event symbols per hourly-coverage quartile (16 events total) using SHA-256 `PUMP31|symbol|event_ts`; select five controls per event using `PUMP31C|symbol|event_ts|control_ts`. Exact anchors are in `research/PUMP31_SAMPLE_MANIFEST_2026-12-06.json`.
- Q1: ZBTUSDT, FHEUSDT, DOODUSDT, DMCUSDT.
- Q2: REDUSDT, BIOUSDT, COOKIEUSDT, SHELLUSDT.
- Q3: BANUSDT, GRIFFAINUSDT, DFUSDT, SPXUSDT.
- Q4: NEIROUSDT, GOATUSDT, ARUSDT, MYROUSDT.
No signal-based replacements. Invalid labels are excluded; if fewer than 12 valid events remain, report inconclusive.

## Data / feature quality gate
Binance USD-M Futures daily aggTrades; HEAD before GET; 50 MB per-symbol and 250 MB total cap; offsets -1/0/+1. Verify byte counts, ZIP CRC and SHA-256. For each valid event/control decision, compute trailing 18h low and last trade <= decision time from raw trades. Require first and last trade gaps <=10 minutes; otherwise mark feature unavailable and exclude that window from candidate denominators. No forward fill.

## Acceptance criteria
- At least 12 valid event episodes and 60 valid controls.
- Candidate event recall >=60%.
- Candidate control FPR <=20%.
- No coverage quartile control FPR >40% when >=2 valid events remain.
- Report base comparator, candidate, per-symbol/quartile, label and feature exclusions, archive sizes, and matched precision caveat.
No live alerts/orders. MEAFLOW unchanged.


## Final PUMP31 result

Run `47574940232`, artifact `15956126056`: 12 valid events / 60 controls after four prior-crossing event labels were excluded. Base: 10/12 event hits, 18/60 control alerts (30.0% FPR). Candidate `BASE AND recovery_18h_from_low>=4.0%`: 10/12 event hits (83.3%), 13/60 controls (21.7% FPR), matched precision 43.5%. FPR gate <=20% missed by 1.7 pp; not live-approved. Q2 control FPR was 70%, violating quartile robustness. PUMP31 closed; no threshold tuning.
