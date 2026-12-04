# PUMP-10 event-level evaluation plan (2026-12-04)

## Purpose
Replace the first-pass hourly-label alert scoring with a fixed event-level diagnostic. This is a metric-definition follow-up, not a new signal family or threshold optimization.

## Frozen data and rules
- Reuse only artifact `15884941676` (hourly feature CSV and QA summary); no market ZIP download.
- Four-symbol continuous panel, 2025 exploratory / 2026 temporal holdout.
- Reuse the six PUMP-10 rules and 24h per-symbol alert cooldown exactly as in the baseline report. No threshold changes.
- Primary horizon: 48h; 24h secondary.
- Positive target hours are the existing labels: future maximum high >= +20% from hourly close within the horizon, current bar excluded.

## Event and alert matching (fixed before calculation)
1. Within each symbol and split, sort hourly rows by timestamp.
2. Define a label episode as a maximal contiguous run of positive target hours. No gap-merging or threshold tuning.
3. A rule alert is an early hit for an episode only if it occurs strictly before the episode's first positive hour and no more than the target horizon before that onset.
4. Match each episode to the most recent eligible preceding alert; each alert can match at most one episode. Episodes without a matched alert are missed.
5. Alerts not matched to any episode are unmatched alerts. Report episode recall (matched episodes / episodes), matched-alert precision (matched alerts / all alerts), unmatched alerts per coin-day, and lead-time median/IQR.
6. Report counts and per-symbol results. Do not treat overlapping hourly positive labels as independent events; event episodes are the unit.

## Limitations and decision rule
- Contiguous positive-label runs are a mechanical episode definition, not curated market-event ground truth. Long runs can represent persistent price regimes; report run-length distribution and inspect extremes.
- 2026 is not untouched confirmatory OOS. Results are exploratory/diagnostic only.
- No promotion based on these metrics alone. If episode definition is unstable or long runs dominate, record INCONCLUSIVE and design a separate independently curated event study rather than changing rules in this run.
- MEAFLOW72 untouched; no artifacts deleted.
