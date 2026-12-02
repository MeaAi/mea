# PUMP-01 episode study

## Scope
- Branch: `research/pump01-episodes`
- Parent: `research/pump01-early-breakout`
- Protected MEAFLOW72 main and archives are untouched.
- Reuses the PUMP-01 watch rule without parameter tuning.
- Data: Binance Vision USD-M 1h klines, 33-symbol predeclared basket, 2024-01 through 2026-10.
- Event episodes: first hourly candle whose high reaches +20/+50/+100/+200% relative to close 24h or 7d earlier; 168h per-symbol/threshold/horizon cooldown.
- Measures watch-signal presence in preceding 48/24/12/6/3/1h windows and watch timestamp precision against deduplicated events.

## Interpretation guardrails
- This is a lead-time/event study, not a trading backtest.
- A detected event is a mechanical threshold crossing, not a manually labeled pump.
- Cooldown can merge distinct events.
- No execution, slippage, funding, exits, sizing, liquidity or order-book simulation.
- Fixed universe selection/survivorship bias remains.
- Do not promote the signal based only on this study; require chronological out-of-sample validation and executable trade simulation.
