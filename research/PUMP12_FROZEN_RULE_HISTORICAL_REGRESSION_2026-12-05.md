# PUMP-12 — frozen-rule historical regression replay (2026-12-05)

Branch: `research/pump07-early-accumulation`  
Status: **REGRESSION REPLAY PASS; PROSPECTIVE VALIDATION NOT STARTED**  
MEAFLOW72: untouched

## 1. Purpose and boundary

The user requested that PUMP-12 be tested immediately. The pre-registered 180-day prospective observation period starts at 2026-12-06 00:00 UTC and therefore has not started as of this report. Future observations cannot be tested in advance.

To verify the frozen rule definitions and event-matching implementation, the historical PUMP-10 feature artifact was downloaded and replayed independently. This is a technical regression check on an already examined historical sample. It is **not** fresh OOS evidence, a new experiment, or proof of predictive performance.

## 2. Data reused

- Existing GitHub Actions artifact: `15884941676`, `pump10-continuous-panel-qa-baseline`.
- Artifact contents: hourly feature CSV, archive manifest, QA summary, and rule metrics.
- Feature CSV: 3,798,555 hourly rows across FUSDT, ZEREBROUSDT, PORTALUSDT and LPTUSDT.
- No market ZIP archives were downloaded again.
- No feature thresholds were changed.

## 3. Frozen rules replayed

1. `decline15_volume_p95`: `drawdown_7d <= -0.15` AND trailing 6h quote volume >= prior 720h rolling 95th percentile.
2. `decline15_recovery_volume`: the first rule's drawdown and volume conditions AND trailing 6h return in [-2%, +5%].

Both use the stored past-only features and a 24-hour per-symbol cooldown. Primary target: future maximum high >= +20% within 48h, excluding the signal's current hour. Positive hours are grouped into maximal contiguous episodes. Each episode is matched to the most recent eligible alert strictly before its onset and within 48h; an alert can match at most one episode.

## 4. Independent replay results

| Split | Rule | Alerts | Episodes | Episodes hit | Episode recall | Matched-alert precision | Unmatched alerts | Unmatched / coin-day | Median lead |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2025 exploratory | decline15_volume_p95 | 75 | 206 | 27 | 13.11% | 36.00% | 48 | 0.0372 | 14h |
| 2025 exploratory | decline15_recovery_volume | 44 | 206 | 12 | 5.83% | 27.27% | 32 | 0.0248 | 9h |
| 2026 temporal holdout* | decline15_volume_p95 | 65 | 147 | 17 | 11.56% | 26.15% | 48 | 0.0358 | 20h |
| 2026 temporal holdout* | decline15_recovery_volume | 38 | 147 | 10 | 6.80% | 26.32% | 28 | 0.0209 | 29h |

*2026 is not untouched confirmatory OOS because other 2026 anchors were previously inspected.

The independently recomputed counts and metrics match the previously recorded PUMP-10 event-level report, including the 2026 alert, hit, recall, precision, unmatched-alert rate and median lead-time values.

## 5. Decision

- Technical replay: **PASS** — the two frozen rules and event-level matching reproduce the registered PUMP-10 historical results.
- Historical predictive performance: **WEAK / NOT PROMOTED** — 2026 episode recall is only 11.6% and 6.8%, while matched-alert precision is 26.2% and 26.3%. Most positive episodes are missed.
- PUMP-12 prospective test: **NOT STARTED** — it begins 2026-12-06 00:00 UTC and requires future observations.
- No threshold optimization, new signal, live alert, or trading simulation was performed.
- No new market ZIP data was downloaded and no existing artifact was deleted.

The correct interpretation is not “the signal works”; it is “the frozen implementation reproduces the old result, and that old result is not good enough to promote.” Continue the prospective shadow observation unchanged and evaluate only after its registered period ends.

MEAFLOW72 remains untouched.
