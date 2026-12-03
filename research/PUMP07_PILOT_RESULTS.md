# PUMP-07 Pilot — matched event/control feature comparison

Date: 2026-12-03  
Branch: `research/pump07-early-accumulation`  
Pipeline: Binance Vision official USD-M Futures monthly klines + aggTrades  
Scope: 3 symbols, 6 event anchors, 6 matched control anchors; all labels are mechanical 24h +20% forward-move events.

## Data and QA

- Nine two-month extraction jobs completed successfully; compact feature artifacts were retained, raw ZIP archives were not.
- A targeted replay was run after correcting the 30-day warmup boundary; all 1,440 minutes on 2026-05-01 for 1000RATSUSDT now correctly have thresholds ready.
- The pipeline had delayed readiness by one UTC day: it required elapsed days >= 31 even though 30 prior completed days were already present. The condition is now elapsed days >= 30, while still requiring 30 stored prior daily histograms.
- All 6 event and 6 control anchors have complete, ready feature rows for each tested lookback (48h, 24h, 12h, 6h).
- Feature thresholds are frozen per UTC day and use only the preceding 30 completed UTC days. No future trades are included in feature windows.

## Matched sample

| Symbol | Event UTC | Control UTC |
|---|---|---|
| MAVIAUSDT | 2025-09-11 10:00 | 2025-07-24 06:00 |
| MAVIAUSDT | 2026-02-26 12:00 | 2026-02-12 08:00 |
| WIFUSDT | 2025-02-14 10:00 | 2025-02-21 16:00 |
| WIFUSDT | 2026-01-04 13:00 | 2026-01-18 23:00 |
| 1000RATSUSDT | 2025-02-04 01:00 | 2025-01-22 12:00 |
| 1000RATSUSDT | 2026-04-15 20:00 | 2026-05-02 01:00 |

## Preliminary results

Primary feature: count per hour of individual aggTrades whose quote notional exceeded the symbol's trailing 30-day p99 threshold. For each pair, event and control use the same symbol and same lookback length.

| Lookback ending at anchor | Event had higher p99 trade count/hour | Event had higher p99 count share of all trades | Event had higher p99 notional share |
|---|---:|---:|---:|
| 48h | 5/6 | 4/6 | 3/6 |
| 24h | 5/6 | 3/6 | 3/6 |
| 12h | 4/6 | 3/6 | 3/6 |
| 6h | 4/6 | 2/6 | 3/6 |

Interpretation:
- Absolute p99-trade frequency is higher before 5/6 event anchors at both 48h and 24h, and 4/6 at 12h and 6h.
- Once normalized by total trade count, the edge weakens to 4/6, 3/6, 3/6, and 2/6 respectively.
- P99 notional share wins only 3/6 pairs at every horizon: no separation from matched controls.
- The feature therefore has a preliminary activity-frequency hint, but not a stable normalized large-buying/large-notional signature. Aggressive-buy share also does not show a consistent bullish imbalance.
- This is a small, selected pilot, not a universe-wide test, not a calibrated alert model, and not evidence of a tradable strategy.

## Decision

**Do not promote PUMP-07 and do not alter MEAFLOW72.** Keep the idea in research only. The 48h/24h absolute frequency result is worth a larger, pre-registered out-of-sample test, but the normalized features currently fail to establish a reliable early-warning edge.

## Next test design

1. Expand the matched sample across a broader symbol set and additional months, with events and controls selected before looking at feature values.
2. Keep event definition and matching procedure fixed; stratify by symbol liquidity/volatility so raw trade-count scale cannot dominate.
3. Evaluate alert precision, recall, false alerts per symbol-week, lead-time distribution, and calibration separately at 48h/24h/12h/6h.
4. Use a strict chronological train/validation/test split. Any thresholds or model choices must be fitted only on earlier periods.
5. Preserve the existing PUMP-01/02 negative findings and do not repeat the rejected OBI/OFI/whale-flow variants under new names.
