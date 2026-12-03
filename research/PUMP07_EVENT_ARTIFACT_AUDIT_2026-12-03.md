# PUMP-07 — Recovered PUMP-02 label artifact audit

Date: 2026-12-03  
Branch: research/pump07-early-accumulation  
Scope: data-label audit only; no PUMP-07 predictive test or profitability test was run.

## Artifact integrity and coverage

- GitHub Actions artifact: `pump02-event-controls`, artifact ID `15701271584`, run `47056813203`.
- Downloaded ZIP SHA-256: `259e4438b4dd3522091d2af8a6c5e03ac4a75ab2016ea59c56a6fc81a45a548d`; matches the recorded artifact digest.
- Extracted JSON: 33,108 event rows; 59,688 matched-control rows; 911 symbols audited; 17,037 monthly 1h files; zero failed files.
- Label period: 2024-01 through 2026-10.
- Event rows are mechanical future price-threshold crossings, not curated pump episodes. Control rows include the matched control timestamp in `ts` and event anchor in `event_ts`.

## Reconfirmed old PUMP-01 watch-rule OOS weakness

For 2026 OOS rows, prior-48h watch-rule incidence was lower in events than matched controls:

| Event label | Event watch incidence | Control watch incidence | Event/control ratio |
|---|---:|---:|---:|
| 24h +20% | 19.85% (797/4,015) | 37.53% (2,404/6,405) | 0.529 |
| 24h +50% | 14.50% (124/855) | 42.96% (247/575) | 0.338 |
| 24h +100% | 8.93% (20/224) | 33.98% (35/103) | 0.263 |
| 7d +20% | 16.47% (922/5,599) | 24.82% (3,060/12,331) | 0.664 |
| 7d +50% | 10.66% (150/1,407) | 30.54% (357/1,169) | 0.349 |
| 7d +100% | 4.98% (23/462) | 42.65% (87/204) | 0.117 |

These are observational incidence comparisons, not lead-time or trading results. They reconfirm that the old watch rule is a poor baseline and must not be reused as the PUMP-07 candidate.

## Implications for PUMP-07 sample construction

- Event rows cover 787 distinct symbols; controls cover 734.
- The 2026 OOS 24h +50% labels alone span 351 symbols; +100% labels span 154 symbols. A three-symbol pilot cannot support universe-wide claims.
- The new PUMP-07 hypothesis remains distinct: per-symbol, past-only p95/p99 thresholds of individual aggTrade quote notional, plus persistence/burstiness over time. This is not fixed-$100k whale share, total taker imbalance, OBI/OFI, or maker absorption.
- A valid evaluation sample must predeclare a stratified set of symbols/events and their matched controls, include every required symbol-month partition for both events and controls, and account for 30 full prior calendar days before each scored timestamp. Warm-up and missing coverage must remain excluded and reported.
- Split chronologically and purge overlapping label windows. Report coverage alongside event-level precision/recall, PR-AUC, false alerts per coin-day and lead-time distribution at 6/12/24/48h.

## Status

- PUMP-02 artifact recovery and checksum verification: PASS.
- PUMP-01 baseline OOS weakness: reconfirmed.
- PUMP-07 parser synthetic tests: PASS (GitHub Actions run 47156267863).
- PUMP-07 retained raw BTC archive QA: PASS (run 47163993610), but BTC May–June 2024 is parser QA only and contains no BTC pump events.
- PUMP-07 predictive event/control test: NOT RUN.
- PUMP-07 profitability test: NOT RUN.
