# PUMP30 — 3h/12h relative momentum confirmation (2026-12-06)

## Status
PREREGISTERED independent validation. No PUMP30 signal features have been evaluated.

## Development-only feature discovery
Using the existing PUMP24–PUMP27 development snapshots (24 events / 120 matched controls; no PUMP29 feature values), evaluated the frozen PUMP23 base alert at 6h lead:
- Base: trailing-12h return >= +1.15%.
- Candidate: BASE AND `return_3h < 0.5 * return_12h`.

The relative 3h/12h condition represents short-horizon momentum deceleration / consolidation, not a volume or order-flow filter. It was selected from development data only. PUMP29 remains closed and was not used to select this rule.

Development metrics:
| Rule | Event hits | Control alerts | Recall | Control FPR | Matched precision |
|---|---:|---:|---:|---:|---:|
| Base | 17/24 | 34/120 | 70.8% | 28.3% | 33.3% |
| Base + relative 3h filter | 15/24 | 23/120 | 62.5% | 19.2% | 39.5% |

Candidate retained 15/17 base event hits and removed 11/34 base control alerts. Results by source batch show heterogeneity: PUMP24 4/4 events, 3/20 controls; PUMP25 3/4, 6/20; PUMP26 5/8, 8/40; PUMP27 3/8, 6/40. This is promising but development-selected and not deployment evidence. The candidate must be frozen and tested once on PUMP30.

## Frozen PUMP30 rules
Decision time exactly 360 minutes before minute-level event onset:
- Base comparator: `return_12h >= 0.0115`.
- Primary candidate: `return_12h >= 0.0115 AND return_3h < 0.5 * return_12h`.
No other confirmation, threshold, feature, or lead-time change. PUMP30 will not compare additional candidate thresholds.

## Frozen sample
Parent artifact `15701271584`, `pump02-event-controls.json`; filters `h=24h`, `th=0.2`, event year 2026, `watch=true`, >=5 linked controls. Exclude symbols used in previous PUMP14/PUMP23–PUMP29 samples and QA. Feature-blind SHA-256 event/control ranking; three event symbols per hourly-coverage quartile (12 total), five controls per event (60 total). Exact anchors in `research/PUMP30_SAMPLE_MANIFEST_2026-12-06.json`.
- Q1: FLOCKUSDT, GUAUSDT, 龙虾USDT.
- Q2: SQDUSDT, SPKUSDT, HEMIUSDT.
- Q3: BANUSDT, FHEUSDT, ORCAUSDT.
- Q4: ONTUSDT, STORJUSDT, HIPPOUSDT.
No replacement based on signal values. Invalid labels are excluded under the parent rule; if fewer than 10 valid events remain, report inconclusive rather than reselecting on outcome.

## Data gate
Binance USD-M Futures daily aggTrades, offsets -1/0/+1; HEAD before GET; 50 MB per-symbol and 250 MB global compressed cap. Verify exact bytes, ZIP CRC, SHA-256. Raw data remains in Actions artifacts, not committed to the repository.

## Acceptance criteria
- At least 10 valid event episodes.
- Candidate event recall >=60%.
- Candidate control FPR <=20%.
- No coverage quartile control FPR >40% (where at least two valid events remain in that quartile).
- Report base comparator and candidate separately, per-symbol/quartile results, invalid labels, archive sizes, and matched precision caveat.
No live alerts or orders. MEAFLOW unchanged.


## PUMP24–PUMP27 feature development (completed before PUMP30 freeze)

Existing Actions artifacts were reused: 24 per-episode archives, total download size 211,745,067 bytes (211.745 MB); only `snapshots.csv` and `pair_validation.csv` were extracted for analysis. 24 valid events / 120 matched controls; only 360-minute decision rows; invalid labels excluded; events deduplicated once per episode.

Exploratory price-path comparisons (development data only):
- Base 12h return >= +1.15%: 17/24 event hits, 34/120 control alerts.
- Base AND `return_3h >= 0`: 11/24 events, 26/120 controls; rejected (recall too low).
- Base AND `return_3h < 0`: 6/24 events, 8/120 controls; rejected (recall too low).
- Base AND `return_3h < 0.5 * return_12h`: 15/24 events, 23/120 controls; selected for PUMP30. This retained 15/17 base event hits and removed 11/34 base control alerts. Matched precision 39.5% versus 33.3% base.

Batch heterogeneity: PUMP24 4/4 events, 3/20 controls; PUMP25 3/4, 6/20; PUMP26 5/8, 8/40; PUMP27 3/8, 6/40. PUMP27 event recall is lower, so PUMP30 must report per-quartile and per-symbol results; development performance alone is not acceptance.


## Final PUMP30 result

Run `47574140831`, artifact `15955990634`: 10 valid events / 50 controls after two prior-hour-invalid event labels were excluded. Base: 7/10 events, 16/50 controls (32.0% FPR). Candidate BASE AND `return_3h < 0.5*return_12h`: 7/10 events (70.0%), 11/50 controls (22.0% FPR), matched precision 38.9%. FPR acceptance <=20% missed by 2 pp; not live-approved. Quartile candidate controls: Q1 1/10, Q2 4/10, Q3 5/15, Q4 1/15. PUMP30 closed; no threshold tuning.
