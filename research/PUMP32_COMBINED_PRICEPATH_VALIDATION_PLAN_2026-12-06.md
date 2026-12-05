# PUMP32 — combined relative momentum + 18h recovery validation (2026-12-06)

## Status
PREREGISTERED independent 2025 symbol holdout. No PUMP32 feature values have been evaluated.

## Development-only candidate
On PUMP24–PUMP27 development data (24 events / 120 controls), compared the base rule and two individually evaluated price-path filters. The new conjunction was selected from development data only:
- Base: `return_12h >= +1.15%`.
- Relative momentum: `return_3h < 0.5 * return_12h`.
- Recovery: `recovery_18h_from_low >= 3.0%`, where recovery = last trade price <= decision / minimum trade price in trailing 18h - 1.
- Primary PUMP32 candidate: BASE AND RELATIVE MOMENTUM AND RECOVERY.

Development metrics:
- Base: 17/24 event hits (70.8%), 34/120 controls (28.3%).
- Relative-only: 15/24 (62.5%), 23/120 (19.2%).
- Recovery-only at 4.0%: 16/24 (66.7%), 20/120 (16.7%).
- Combined at 3.0% recovery: 15/24 (62.5%), 20/120 (16.7%), matched precision 42.9%.
This combined rule retained 15/17 base event hits and removed 14/34 base control alerts. The 3.0% threshold is frozen from PUMP24–PUMP27. PUMP30/PUMP31 results were not used to select the threshold.

## Frozen PUMP32 rule
At exactly 360 minutes before minute-level event onset:
`return_12h >= 0.0115 AND return_3h < 0.5 * return_12h AND recovery_18h_from_low >= 0.03`.
No other filters or threshold changes.

## Frozen sample
Parent artifact `15701271584`; 2025 event population, filters `h=24h`, `th=0.2`, `watch=true`, >=5 linked controls. Exclude all symbols used in PUMP14/PUMP23–PUMP31 samples and QA. Feature-blind SHA-256 selection, four events per coverage quartile (16 events / 80 controls). Exact anchors in `research/PUMP32_SAMPLE_MANIFEST_2026-12-06.json`.
- Q1: OPENUSDT, VELVETUSDT, ARIAUSDT, CUDISUSDT.
- Q2: ARCUSDT, BROCCOLIF3BUSDT, VVVUSDT, EPTUSDT.
- Q3: ACXUSDT, 1000WHYUSDT, AI16ZUSDT, SWELLUSDT.
- Q4: MEWUSDT, FXSUSDT, TNSRUSDT, MAVUSDT.
Invalid labels excluded; no signal-based replacement. Require at least 12 valid event episodes.

## Data / feature gate
Binance USD-M Futures daily aggTrades, offsets -1/0/+1; HEAD-before-GET; 50 MB per-symbol and 250 MB total cap. Verify bytes, ZIP CRC and SHA-256. Calculate 18h recovery from raw trades; require first/last trade gaps <=10 minutes, no forward fill. Raw archives remain in Actions artifact, not repository.

## Acceptance criteria
At least 12 valid events and 60 controls; candidate event recall >=60%; control FPR <=20%; no coverage quartile FPR >40% when >=2 valid events remain. Report base and candidate, per-quartile/per-symbol, invalid labels/data gaps, archive size, matched precision caveat.
No live alerts/orders. MEAFLOW unchanged.
