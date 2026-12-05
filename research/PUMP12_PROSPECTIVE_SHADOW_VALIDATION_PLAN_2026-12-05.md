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


## 8. Operational amendment — archive-delayed chronological shadow (2026-12-05)

The original plan's intended Binance USD-M 1m source could not be queried from the GitHub-hosted runner: the Binance Futures REST API returned HTTP 451 (regional restriction) during workflow run [47498273788](https://github.com/MeaAi/mea/actions/runs/47498273788). No prospective observations were written in that failed run.

To keep the fixed symbols, feature definitions, thresholds, cooldown and outcome labels unchanged, the collector was switched to Binance Vision USD-M Futures **daily 1h kline ZIPs**, with Binance SHA256 checksum verification. These are native hourly OHLCV bars from the same venue/instrument family; they are not a new signal feature. The data source and delivery latency are an operational amendment, not a rule change.

Important consequence: the hourly signals are reconstructed only after the UTC daily archive is published. This is a **delayed chronological shadow replay**, not a real-time alert service. Each signal still uses only its own and earlier hourly bars; future data is used only for the registered outcome labels. No order is placed.

- Schedule: GitHub Actions daily at 04:17 UTC, processing the previous completed UTC day.
- Window remains 2026-12-06 through 2027-06-03 inclusive; 2027-06-04 00:00 UTC is exclusive end.
- Warm-up bootstrap: 32 completed UTC days immediately before the start (2026-11-04 through 2026-12-05 inclusive), stored separately from prospective observations and excluded from outcome metrics. The 2026-12-05 HEAD smoke run verified 120/124 archives across the earlier 31-day test span (2026-11-04–2026-12-04); 4 archives for 2026-12-04 were not yet published at test time. The first collector run on 2026-12-07 will re-fetch/checksum the full bootstrap range after all daily archives are available.
- The collector writes daily compact hourly-bar CSVs, alert CSVs, SHA256 manifests and status to the isolated research branch. No raw ZIPs are retained in the repository.
- On 2026-12-05, HEAD audit and checksum/CSV parser smoke test passed on the 2026-12-03 partition: all 4 archives available, 24 hourly rows per symbol, 5,508 total ZIP bytes, all SHA256 verified. No prospective data was written.
- A 32-day warm-up archive coverage/byte smoke test (128 symbol-day archives) must pass before collection is considered operational. The earlier 31-day smoke result does not satisfy this check.
- The workflow definition is on `main` only because GitHub scheduled workflows execute from the default branch. It checks out and writes data only to `research/pump07-early-accumulation`; no MEAFLOW72 strategy code or configuration was changed.

The prospective test is **not marked started** until the first complete observation day (2026-12-06 UTC) is successfully downloaded, checksum-verified, feature-calculated and committed. If daily archive publication or a workflow run fails, that day is recorded as unavailable; it is not imputed.


## 9. Outcome-label tail and gap recovery (2026-12-05)

The registered signal observation window remains 2026-12-06 through 2027-06-03 inclusive. To resolve the primary 48-hour future-high label for alerts in the final observation hours, the collector will also download hourly bars for **2027-06-04 and 2027-06-05**. No alerts are generated after 2027-06-03 23:00 UTC; the two extra days are outcome-only and excluded from the signal/coin-day denominator.

The collector now selects the earliest missing observation date up to the latest completed UTC day, so a missed workflow run can be backfilled chronologically instead of permanently skipping that date. The final evaluator is saved as `research/pump12_shadow_evaluate.py`; it reports 24h secondary and 48h primary outcomes, per-symbol and aggregate metrics, coverage, unmatched alerts/coin-day, and lead-time median/IQR. Final analysis is only valid after the 48-hour outcome tail has been collected and checksum verified.


## 10. Warm-up date-boundary correction (2026-12-05)

A code audit found an off-by-one error in both the warm-up smoke loop and first-run bootstrap: the exclusive end date stopped at 2026-12-04, yielding 31 days (2026-11-04 through 2026-12-04) despite the intended 32-day range. The collector was corrected to use the exclusive end `START` (2026-12-06), including 2026-12-05. The warm-up manifest now reports 32 days. The earlier 120/124 archive smoke result is retained as a 31-day partial check and is not accepted as the required 32-day pre-start validation. Before prospective data is accepted, rerun the 128-archive smoke check and verify the 32-day bootstrap is complete and checksum-valid. No prospective observations were written by this correction.


Operational gate: the default-branch workflow now runs the 32-day archive smoke on scheduled runs while `research/data/pump12/warmup.csv` is absent. The smoke exits nonzero unless all 128 symbol-day archives are present and checksum/parser-valid, so the scheduled collector step cannot proceed on incomplete warm-up coverage. After bootstrap is committed, repeated smoke downloads are skipped. A workflow push validation also runs the smoke because the workflow file changed on `main`.


## 11. Partial warm-up policy amendment (2026-12-05)

The previous all-or-nothing requirement for 128/128 daily archives is removed. A temporarily unpublished symbol-day archive must not cancel the full prospective test.

- The collector attempts all 32 warm-up days independently for each of the four fixed symbols; available archives are checksum/parser-verified and retained in the warm-up dataset.
- Missing archive-hours remain missing; they are never zero-filled or synthesized.
- Feature calculations may not bridge a timestamp gap. Six-hour volume/return features require contiguous hourly bars; the 7-day drawdown feature requires a contiguous 168-hour window. The rolling P95 uses only valid prior 6-hour windows inside the preceding 720 calendar hours.
- Each symbol must still have at least 240 valid contiguous 6-hour warm-up windows to initialize its P95 history. If that minimum is not met, only that symbol's signal calculation is unavailable until sufficient valid history exists; the entire cohort is not rejected solely because one or more daily archives are missing.
- The warm-up smoke is diagnostic and reports archive count, missing symbol-days, and usable windows per symbol. It no longer requires 128/128.
- Frozen symbols, thresholds, feature definitions, observation dates, labels and matching rules are unchanged. Coverage and missing hours must be reported in the final evaluation.

This is an operational resilience amendment, not a signal-threshold change. MEAFLOW72 remains untouched.


## 12. Son warm-up gününde eksik arşiv varsa 31 günlük geri dönüş (2026-12-05)

Kullanıcı kararı: 32 günlük warm-up aralığının **son günü** (2026-12-05) henüz yayımlanmadıysa test iptal edilmeyecek; önceki 31 günün mevcut ve doğrulanmış verisiyle başlangıç yapılacak.

- 2026-12-05 arşivleri eksikse warm-up modu `31-day-fallback` olarak raporlanır; 2026-11-04–2026-12-04 aralığı kullanılır.
- Son gün dışındaki eksik sembol-günler de manifestte tek tek listelenir; ilgili sembolün fiili takvim günü sayısı ve son mevcut tarihi ayrıca raporlanır. Örneğin 2026-12-04'ü de kaçıran sembol için 31 gün varmış gibi rapor yazılmaz.
- Her sembol için en az 240 geçerli, kesintisiz 6h hacim penceresi şartı korunur. Bu şart sağlanmıyorsa yalnız ilgili sembolün sinyali yeterli geçmiş oluşana kadar kullanılamaz; diğer coinler devam eder.
- Hiçbir eksik mum doldurulmaz; özellik pencereleri timestamp boşluklarını aşmaz. Sabit P95 ve sinyal kuralları değişmez.
