# PUMP-08 P95 Final Validation — 2026-12-04

**Branch:** `research/pump07-early-accumulation`  
**Sample:** 16 symbols; 32 matched event-control pairs (16 in 2025 development, 16 in 2026 chronological OOS).  
**Primary feature:** frozen P95-tail notional share. P99 remains diagnostic only.  
**Decision:** **FAIL for incremental early-warning evidence in this sample. Do not use as alert.**

## Data QA

- P95 aggTrades extraction: Run [47214859488](https://github.com/MeaAi/mea/actions/runs/47214859488), artifact `15782616175`.
- Realized-volatility extraction: Run [47224685836](https://github.com/MeaAi/mea/actions/runs/47224685836), artifact `15782808208`.
- Kline baseline contains 16 symbols, 64 anchors, 56 monthly kline archives, and 256 rows (64 anchors × 4 horizons).
- All 256 realized-volatility rows have 0 missing closes; expected close counts were complete at all horizons. Merge with P95 features matched all rows (0 unmatched).
- Raw market ZIPs were not retained. No continuous coin-day dataset was extracted; therefore no universe-level precision, recall, PR-AUC, false-alert rate or lead-time claim is made.

## Paired event-control results

Difference is event minus matched control. “Event higher” counts are out of 16 matched symbol-year pairs; exact two-sided sign-test p-values are descriptive and not corrected for multiple horizons.

### 2026 chronological OOS

| Horizon | P95 share event higher | Median P95 difference | Sign-test p | Realized vol event higher | Total quote notional higher | Trade count higher |
|---|---:|---:|---:|---:|---:|---:|
| 6h | 6/16 | -3.52 pp | 0.4545 | 13/16 | 12/16 | 12/16 |
| 12h | 5/16 | -3.34 pp | 0.2101 | 14/16 | 11/16 | 13/16 |
| 24h (primary) | 6/16 | -3.71 pp | 0.4545 | 14/16 | 14/16 | 13/16 |
| 48h | 5/16 | -2.15 pp | 0.2101 | 14/16 | 13/16 | 12/16 |

### 2025 development

| Horizon | P95 share event higher | Median P95 difference | Realized vol event higher | Total quote notional higher | Trade count higher |
|---|---:|---:|---:|---:|---:|
| 6h | 7/16 | -1.10 pp | 13/16 | 13/16 | 12/16 |
| 12h | 7/16 | -0.83 pp | 14/16 | 14/16 | 13/16 |
| 24h (primary) | 8/16 | -0.67 pp | 13/16 | 15/16 | 13/16 |
| 48h | 8/16 | -0.71 pp | 11/16 | 15/16 | 14/16 |

## Interpretation and decision

1. The frozen primary P95 notional-share feature does not rise consistently at event anchors. In 2026 OOS it is higher in only 5–6 of 16 pairs across horizons; the median paired differences are negative at every horizon, including -3.71 percentage points at the primary 24h horizon.
2. The same direction was not established in 2025 development; median P95 differences were also negative at all four horizons.
3. Event windows are generally more active and volatile: at 24h in 2026, realized volatility and total quote notional are each higher in 14/16 pairs, and trade count in 13/16. Yet P95-tail notional share is higher in only 6/16. Thus the observed event-window activity increase is not evidence that P95-tail concentration adds predictive information.
4. A multivariable adjusted model is not presented as reliable with only 16 OOS pairs. The frozen paired comparison already fails the preregistered requirement for a consistent OOS association and incremental signal beyond activity baselines. No threshold or sample tuning was performed.

**Final PUMP-08 decision: FAIL for the P95 notional-share early-warning hypothesis in this validation sample.** This is not a claim that every possible large-trade feature is impossible; it means this registered feature did not validate and must not be repackaged under a new name or used as a live alert. Any materially new hypothesis requires a separate preregistration and independent sample.

**MEAFLOW72:** unchanged. No code, parameters, or main branch were modified.
