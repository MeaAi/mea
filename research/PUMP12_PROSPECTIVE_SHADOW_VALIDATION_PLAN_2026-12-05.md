# PUMP-12 — prospective frozen-rule shadow validation plan

Date: 2026-12-05  
Branch: `research/pump07-early-accumulation`  
Status: **PRE-REGISTERED PLAN ONLY — no new market data downloaded and no live alerts enabled**  
MEAFLOW72: untouched

## 1. Why this stage

PUMP-10 already provides the clearest direct answer to alert hit-rate, but it is a four-symbol exploratory panel whose 2026 period was not untouched. Its event-level diagnostic found no rule with a satisfactory recall/false-alert balance. Re-running or tuning those same rules on the same historical sample would be data reuse, not independent validation.

PUMP-11 found pre-announcement activity acceleration in a selected Telegram dataset, but Telegram announcements are not natural pump ground truth and do not establish lead-time.

The next scientifically useful step is therefore a prospective, frozen-rule shadow test. This plan does not claim that either rule is a validated signal.

## 2. Frozen cohort and observation period

- Venue/source: Binance USD-M Futures 1-minute klines.
- Symbols: `FUSDT`, `ZEREBROUSDT`, `PORTALUSDT`, `LPTUSDT`.
- Observation period: **2026-12-06 00:00 UTC through 2027-06-03 23:00 UTC**, 180 calendar days.
- Only completed 1-minute bars may be used. Features are evaluated at completed hourly closes.
- Existing historical data through 2026-12-03 may be used only for rolling warm-up state; no historical result may be used to alter rules.
- Before any market ZIP download, run a HEAD + CHECKSUM-only audit for the exact frozen dates, report available archive count and exact Content-Length, and stop for user approval if the expected transfer is not trivial. Do not download data as part of this plan.
- No symbol substitutions. Pre-listing or unavailable intervals remain unavailable, not zero-filled.

## 3. Frozen rules — no tuning

Use the exact PUMP-10 feature definitions and implementation:

1. `decline15_volume_p95`: price is at least 15% below its trailing 7-day high AND trailing 6h quote volume is at/above the prior 720-hour rolling 95th percentile of trailing 6h quote volume.
2. `decline15_recovery_volume`: `decline15` AND trailing 6h return is in [-2%, +5%] AND the same past-only `volume_p95` condition.

The rolling percentile is shifted so the current hour cannot influence its own threshold. Each rule has its own 24-hour per-symbol alert cooldown. No additional features, alternative thresholds, leverage, or trade simulation are included.

The two rules are monitored in parallel as fixed candidates; neither is promoted during the observation period.

## 4. Frozen outcome and matching definitions

- Primary target: after an alerting hourly close, the future maximum high reaches at least +20% within 48 hours. The alert's current hour is excluded from the future window.
- Positive hours are grouped into maximal contiguous positive-label episodes per symbol.
- An alert is an eligible early hit only if it occurs strictly before an episode's first positive hour and no more than 48 hours before that onset.
- Each alert may match at most one episode; each episode is matched to the most recent eligible preceding alert.
- Report per rule: total alerts, matched alerts, unmatched alerts, matched-alert precision, episodes, episodes hit, episode recall, unmatched alerts per eligible coin-day, median/IQR lead-time, and per-symbol breakdown.
- Report coverage, unavailable coin-hours, partial days, and eligible coin-days. Missing bars are never imputed.
- Also report the 24-hour target as a secondary endpoint, without changing the primary 48-hour decision.

## 5. Interpretation guardrails

- This is a four-symbol prospective shadow cohort, not universe-wide validation.
- Do not call a transient high a sustained close or a profitable trade.
- Do not use the PUMP-11 Telegram dataset as the target label.
- No interim threshold adjustment, feature change, symbol substitution, or early stopping based on performance.
- Final analysis occurs only after the fixed 180-day period. If fewer than 20 independent label episodes occur across the cohort, classify the result as **INCONCLUSIVE** rather than interpreting a small denominator as success.
- A positive result would justify a broader independently pre-registered validation, not automatic live deployment.

## 6. Historical reference — frozen, not re-estimated

PUMP-10's 2026 event-level 48h diagnostic (not untouched OOS):

| Rule | Alerts | Matched alerts | Unmatched alerts | Matched-alert precision | Episodes hit / total | Episode recall | Unmatched alerts / coin-day | Median lead |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `decline15_volume_p95` | 65 | 17 | 48 | 26.2% | 17/147 | 11.6% | 0.0358 | 20h |
| `decline15_recovery_volume` | 38 | 10 | 28 | 26.3% | 10/147 | 6.8% | 0.0209 | 29h |

These are reference values only. They are not expected returns or a promise of future performance.

## 7. Current decision

**NO VALIDATED PUMP SIGNAL.** PUMP-10 rules are retained only as frozen shadow candidates. PUMP-08 P95 individual-trade notional-share remains failed and excluded. PUMP-11 remains descriptive only. No new market data has been downloaded, no live alert has been enabled, and no artifacts have been deleted.

MEAFLOW72 remains untouched.
