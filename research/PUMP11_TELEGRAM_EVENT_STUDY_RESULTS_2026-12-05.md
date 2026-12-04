# PUMP-11 Descriptive Telegram Event-Window Results — 2026-12-05

## Execution

- Plan: [PUMP11_TELEGRAM_EVENT_STUDY_PLAN_2026-12-05.md](PUMP11_TELEGRAM_EVENT_STUDY_PLAN_2026-12-05.md), commit `e39689af42c4b91bc037c070122f180c2769d37b`.
- Workflow [47436949350](https://github.com/MeaAi/mea/actions/runs/47436949350), success.
- Feature artifact `15894497640` (`pump11-event-window-features`, 96,573 bytes; expires 2027-01-03).
- Summary artifact `15896101316` (`pump11-event-window-summary`, 624 bytes; expires 2027-01-03).
- Input: previously verified raw-data artifact `15894582659`; no new market ZIP download.
- The first run failed due to a parser expecting an unnecessary second ZIP layer. The parser was corrected in commit `5608fdfca675981321451d2f73855c600dcdd63d`; successful run uses the exact same preregistered feature definitions.

## Sample and coverage

| Metric | Result |
|---|---:|
| Binance announcement rows | 520 |
| Deduplicated anchors | 338 |
| Complete anchors | **333** |
| Excluded due to missing YOYOW archives | 5 |
| Complete symbol-event dates | 314 |
| Symbols represented | 84 |
| Year distribution | 2018: 91; 2019: 108; 2020: 120; 2021: 14 |

Five excluded anchors are the two YOYOW announcements on 2018-05-12 plus 2019-08-08, 2020-05-14 and 2020-11-01. No missing data was imputed.

## Pre-announcement descriptive observations

These are event-sample descriptions, not predictive performance metrics.

| Feature | Median | P25–P75 | Events with ratio >=2 |
|---|---:|---:|---:|
| Last 6h quote volume / preceding 6h | **2.28x** | 1.24x–4.80x | 179/332 (53.9%) |
| Last 6h trade count / preceding 6h | 2.01x | 1.20x–3.61x | 168/332 (50.6%) |
| Last 12h quote volume / preceding 12h | 1.89x | 1.23x–3.47x | 161/333 (48.3%) |
| Last 24h quote volume / preceding 24h | 1.24x | 0.79x–2.28x | 99/333 (29.7%) |

Median taker-buy quote share: 53.4% in the last 6h and 50.1% in the last 24h. Median pre-announcement price return was +4.4% over 6h and +4.5% over 48h.

The observed volume acceleration is strongest in the final six hours before the Telegram announcement and fades over longer horizons. This is a potentially useful descriptive clue, but it does **not** establish that a signal can identify pumps early: there is no matched non-event baseline, no false-alert denominator, and Telegram announcement time is not necessarily the actual market onset.

## Post-announcement outcome diagnostic

| Metric | Result |
|---|---:|
| Median maximum high return within 24h from last pre-event close | +16.54% |
| Events reaching +20% high within 24h | 148/333 (44.4%) |
| Events reaching +50% high within 24h | 54/333 (16.2%) |
| Median 24h close return | -2.79% |
| Events closing +20% or higher after 24h | 9/333 (2.7%) |

This distinction matters: a transient intraday high is not a sustained close return. The source labels coordinated announcement events, not a verified list of organic pumps; the post-event price response cannot be treated as ground truth for all natural pump events.

## Dependence and limitations

- 84 symbols appear; 66 have repeated announcements.
- Among 249 within-symbol inter-event intervals, 19 are shorter than 48h and 29 are shorter than 7 days. Event rows are therefore not independent; future validation must cluster/split by symbol and nearby event periods.
- This dataset is announcement-only and has no non-event coin-time denominator. Precision, recall, PR-AUC and false alerts per coin-day cannot be estimated.
- No 30-day historical baseline was downloaded; P95/P99 volume thresholds are not available from this four-day-per-event sample.
- No threshold was optimized and no model was trained.

## Decision

**INCONCLUSIVE for early-warning validation.** The descriptive data show stronger volume/trade activity in the last 6–12h before announcements, but without matched controls this may reflect scheduled group activity, general intraday seasonality, or post-pump announcements rather than an independent market signal. There is no evidence here for 24–48h lead time.

## Next gate

Build matched non-event control windows for the same symbols, matched on UTC hour and weekday, while excluding known announcement windows and avoiding same-symbol overlapping windows. First perform a HEAD-only size/availability audit; do not download control ZIP bodies until coverage and byte totals are known. Compare event/control distributions without tuning thresholds. MEAFLOW72 remains untouched; no existing data/artifact deleted.
