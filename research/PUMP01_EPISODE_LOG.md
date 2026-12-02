# PUMP-01 episode study

## Scope
- Branch: `research/pump01-episodes`
- Parent: `research/pump01-early-breakout`
- Protected MEAFLOW72 main and archives are untouched.
- Reuses the PUMP-01 watch rule without parameter tuning.
- Data: Binance Vision USD-M 1h klines, 33-symbol predeclared basket, 2024-01 through 2026-10.
- Event episodes: first hourly candle whose high reaches +20/+50/+100/+200% relative to close 24h or 7d earlier; 168h per-symbol/threshold/horizon cooldown.
- Measures watch-signal presence in preceding 48/24/12/6/3/1h windows and watch timestamp precision against deduplicated events.

## Results (run 46966263750; artifact 15652037677)
- Status: completed successfully; 33 symbols loaded.
- Historical coverage: BTC/ETH/most basket from 2024-01-01 to 2026-10-31; WIF, JUP, ONDO, RENDER and TURBO naturally begin later because their USD-M archives/listings start later.
- Watch timestamps: 5,582 hourly timestamps across the 33 symbols.
- Deduplicated event counts:
  - 24h +20%: 507; +50%: 38; +100%: 4; +200%: 0.
  - 7d +20%: 1,013; +50%: 172; +100%: 29; +200%: 5.
- Share of deduplicated events with at least one watch signal in the preceding 48h:
  - 24h: +20% 11.637%; +50% 5.263%; +100% 0%; +200% not measurable (zero events).
  - 7d: +20% 11.747%; +50% 5.814%; +100% 3.448%; +200% 0%.
- Within the preceding 24h:
  - 24h: +20% 7.495%; +50% 0%; +100% 0%.
  - 7d: +20% 8.687%; +50% 1.744%; +100% 0%; +200% 0%.
- Signal timestamp precision against a deduplicated event in the forward horizon:
  - 24h +20%: 1.8631%; +50%/+100%/+200%: 0%.
  - 7d +20%: 26.7467%; +50%: 3.5829%; +100%: 0.2508%; +200%: 0.0896%.
- The existing heuristic is a weak early warning for large pumps: it captures only 5.8% of 7d +50% episodes within 48h, 3.45% of +100%, and none of the five +200% episodes. Most signals do not precede a large move.

## Decision
- PUMP-01 current watch rule: **REJECT as a large-pump early detector**. Do not promote, deploy, or use leverage based on it.
- It has modest association with 7d +20% outcomes, but insufficient recall and poor precision for the user's intended +50% to +200% pump objective.
- No threshold tuning is allowed to rescue this result without a separate, pre-registered experiment and chronological out-of-sample split.

## Interpretation guardrails / limitations
- This is a lead-time/event study, not a trading backtest.
- A detected event is a mechanical threshold crossing, not a manually curated pump episode.
- 168h cooldown can merge distinct events or suppress repeated events.
- The signal precision denominator is hourly watch timestamps, not independent signal episodes; a single pump can be preceded by multiple watch timestamps, so this is a descriptive timestamp-level measure, not independent-trade precision.
- Lead-time percentages are event-level; the "within 48h" metric means at least one signal in the preceding window, not that the signal forecast the exact top or guaranteed an executable entry.
- No execution, slippage, funding, exits, sizing, liquidity, order-book or open-interest simulation.
- Fixed universe selection/survivorship bias remains.
- Signals are hourly and become available only after candle close.
- Before any new detector is considered, construct an episode-level control comparison, improve point-in-time universe coverage, and require chronological out-of-sample validation plus executable trade simulation.
