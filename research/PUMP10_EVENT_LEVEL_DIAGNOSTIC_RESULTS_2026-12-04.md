# PUMP-10 event-level diagnostic results (2026-12-04)

## Execution
- Plan preregistered: [PUMP10_EVENT_LEVEL_EVALUATION_PLAN_2026-12-04.md](PUMP10_EVENT_LEVEL_EVALUATION_PLAN_2026-12-04.md).
- Reused artifact `15884941676`; no new market ZIP download.
- Six frozen rules, 24h per-symbol cooldown, 24h and 48h horizons; no threshold tuning.
- Episodes are maximal contiguous runs of the existing future +20% label. An alert counts as an early hit only if strictly before episode onset and within horizon. Each alert is assigned to at most one episode.

## 2026 temporal holdout — 48h
| Rule | Alerts | Episodes | Episodes hit | Episode recall | Matched-alert precision | Unmatched alerts / coin-day | Median lead |
|---|---:|---:|---:|---:|---:|---:|---:|
| volume_p95 | 169 | 147 | 36 | 24.5% | 21.3% | 0.099 | 14.5h |
| decline15 | 500 | 147 | 69 | 46.9% | 13.8% | 0.322 | 11h |
| decline30 | 556 | 147 | 57 | 38.8% | 10.3% | 0.372 | 13h |
| decline15_volume_p95 | 65 | 147 | 17 | 11.6% | 26.2% | 0.0358 | 20h |
| decline30_volume_p95 | 46 | 147 | 8 | 5.4% | 17.4% | 0.0284 | 18h |
| decline15_recovery_volume | 38 | 147 | 10 | 6.8% | 26.3% | 0.0209 | 29h |

## 2026 temporal holdout — 24h
| Rule | Alerts | Episodes | Episodes hit | Episode recall | Matched-alert precision | Unmatched alerts / coin-day |
|---|---:|---:|---:|---:|---:|---:|
| volume_p95 | 169 | 116 | 30 | 25.9% | 17.8% | 0.103 |
| decline15 | 501 | 116 | 54 | 46.6% | 10.8% | 0.333 |
| decline30 | 557 | 116 | 37 | 31.9% | 6.6% | 0.387 |
| decline15_volume_p95 | 65 | 116 | 14 | 12.1% | 21.5% | 0.0379 |
| decline30_volume_p95 | 46 | 116 | 6 | 5.2% | 13.0% | 0.0298 |
| decline15_recovery_volume | 38 | 116 | 6 | 5.2% | 15.8% | 0.0238 |

## 2025 exploratory — 48h highlights
- `decline15_volume_p95`: 27/206 episodes hit (13.1% recall), matched-alert precision 36.0%; 48 unmatched alerts.
- `decline15_recovery_volume`: 12/206 episodes hit (5.8% recall), matched-alert precision 27.3%; 32 unmatched alerts.
- Plain decline15 hits more episodes (132/206, 64.1%) but has only 17.2% matched-alert precision and 0.494 unmatched alerts/coin-day.

## Episode-definition diagnostics
- 2026 label episodes: 116 at 24h and 147 at 48h; median run length 6.5h and 5h respectively.
- Longest positive-label runs: 65h (24h label) and 113h (48h label). This confirms the episode definition can combine sustained regimes, not just isolated pump events.
- These are mechanical label episodes, not independently curated market-event ground truth. 2026 remains non-confirmatory because prior anchors were examined.

## Decision
- Combined decline+volume/recovery rules improve matched-alert precision and reduce unmatched alert rate, but event recall is very low (about 5–12% in 2026). They miss most mechanical label episodes.
- Plain drawdown rules catch more episodes but create excessive unmatched alerts and poor precision.
- **No rule meets a useful early-warning balance in this diagnostic. PUMP-10 remains exploratory; no live-signal promotion.**
- The contiguous-label episode definition is itself limited by long runs. Do not tune the same rules against these episodes. Next valid step, if continuing, is a separately preregistered and independently curated pump-event definition / event study or a new truly untouched forward period.
- MEAFLOW72 untouched; no artifact deleted.
