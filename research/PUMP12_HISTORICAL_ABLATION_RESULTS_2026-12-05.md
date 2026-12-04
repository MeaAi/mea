# PUMP-12 — frozen-rule component ablation (2026-12-05)

Branch: `research/pump07-early-accumulation`  
Status: **EXPLORATORY HISTORICAL ABLATION; NO PROMOTION**  
MEAFLOW72: untouched

## 1. Question

Does the 15% drawdown gate materially improve the P95 volume trigger, and does the recovery-return gate add useful selectivity?

This is a component ablation of already inspected PUMP-10 data. It is not a new OOS validation, threshold sweep, or change to the PUMP-12 prospective registration. The two registered PUMP-12 rules remain frozen.

## 2. Data and method

- Reused existing GitHub Actions artifact `15884941676` (`pump10-continuous-panel-qa-baseline`), downloaded artifact size approximately 9.5 MB.
- Feature file: 3,798,555 hourly rows for FUSDT, ZEREBROUSDT, PORTALUSDT and LPTUSDT.
- No new market ZIP archive was downloaded.
- Outcome: future maximum high reaches +20% within 48h, excluding the signal hour; contiguous positive hours form episodes.
- Signal cooldown: 24h per symbol.
- Matching: an episode is hit only by a strictly preceding alert within 48h; an alert can match at most one episode. For each episode, the most recent unused eligible preceding alert is assigned.
- Compared four fixed conditions, without changing thresholds:
  1. `volume_p95_only`: trailing 6h quote volume >= prior 720h rolling P95.
  2. `decline15_only`: close <= 85% of trailing 7d high.
  3. PUMP-12 Rule 1: conditions 1 AND 2.
  4. PUMP-12 Rule 2: Rule 1 AND trailing 6h return in [-2%, +5%].
- The replay implementation reproduces the previously registered PUMP-10 2025 and 2026 metrics for Rules 1 and 2.

## 3. Results

### 2026 historical period

| Condition | Alerts | Episodes | Episodes hit | Episode recall | Alert precision | Unmatched alerts | Unmatched / coin-day | Median lead |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| P95 volume only | 169 | 147 | 36 | 24.49% | 21.30% | 133 | 0.0992 | 14.5h |
| 15% drawdown only | 500 | 147 | 69 | 46.94% | 13.80% | 431 | 0.3216 | 11h |
| **Rule 1: drawdown + P95** | **65** | **147** | **17** | **11.56%** | **26.15%** | **48** | **0.0358** | **20h** |
| **Rule 2: Rule 1 + recovery** | **38** | **147** | **10** | **6.80%** | **26.32%** | **28** | **0.0209** | **29h** |

### 2025 exploratory period

| Condition | Alerts | Episodes hit / total | Episode recall | Alert precision | Unmatched alerts | Median lead |
|---|---:|---:|---:|---:|---:|---:|
| P95 volume only | 146 | 46 / 206 | 22.33% | 31.51% | 100 | 15h |
| 15% drawdown only | 769 | 132 / 206 | 64.08% | 17.17% | 637 | 14.5h |
| Rule 1 | 75 | 27 / 206 | 13.11% | 36.00% | 48 | 14h |
| Rule 2 | 44 | 12 / 206 | 5.83% | 27.27% | 32 | 9h |

## 4. Interpretation

- The 15% drawdown gate sharply reduces alert volume and false-alert burden, and improves precision versus P95 volume alone (2026: 21.30% to 26.15%). However, it also cuts episode recall from 24.49% to 11.56%. It filters aggressively and misses more than it recovers.
- Rule 2 reduces unmatched alerts further and has a longer median lead in this historical sample, but recall falls to 6.80%. This is not evidence that the recovery condition is generally superior; the result is sample-dependent.
- Drawdown-only produces the highest recall but an excessive alert burden and low precision. It is not a viable alert rule on this sample.
- The component comparison exposes the central trade-off: lower alert frequency and somewhat higher precision are purchased with substantially lower event coverage.

## 5. Decision

**NO PROMOTION.** Neither PUMP-12 rule is validated as a useful early-warning signal. Rule 1 is the less restrictive of the two registered candidates; Rule 2 is more selective but misses even more positive episodes. The P95-only ablation is a diagnostic baseline, not a replacement candidate.

The 2026 period was previously inspected and is not untouched confirmatory OOS. These numbers must not be described as prospective results or used to retune the registered rules.

The prospective PUMP-12 period remains fixed at 2026-12-06 00:00 UTC through 2027-06-03 23:00 UTC. No automatic collector or live alert has been established by this ablation. A separate, tested data-collection pipeline is still required before calling the prospective shadow test operational.

No new market ZIP downloaded; no raw data/artifact deleted; no threshold changed; no live alert enabled. MEAFLOW72 untouched.

## 6. Reproduction

Script: `research/pump12_historical_ablation.py`

Input artifact: `15884941676`; run the script against its `pump10_hourly_features.csv` file. The script emits per-year metrics and per-symbol breakdowns in JSON.
