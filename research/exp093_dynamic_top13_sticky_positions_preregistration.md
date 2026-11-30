# EXP-093 preregistration — dynamic liquidity top-13 with sticky open positions

## Research question
Can the dynamic top-13 liquidity universe refresh without forcibly closing an open position merely because its contract falls out of the current top-13 list?

## Frozen protocol
- Same 90-day window as EXP-091/092: 2026-08-03 00:00 UTC to 2026-11-01 00:00 UTC exclusive.
- Initial equity 100 USDT; 3x leverage; SL60 + TP10 as ROE percent of initial position margin.
- 5 bp commission + 2 bp slippage one-way.
- Exactly two position slots per permitted direction; bull both directions, bear short-only, sideways hold/no additions, unknown flat.
- Dynamic ranking: top 13 by median quote volume over the prior 30 completed UTC daily candles; selection refreshed daily but only acted on at the simulator's normal rebalance or regime-change event.
- Identical data pool, prices, funding events, fees, regime policy, and test dates for all variants.
- Run both the previous behavior (close positions removed from current top-13 at rebalance) and the corrected sticky behavior on the same exact data.

## Corrected sticky-position behavior
- At a rebalance, any open position whose contract has left the current top-13 is retained at its existing quantity, provided its direction remains permitted by the active regime policy.
- A retained removed-universe position occupies one of the two slots for its direction. Only vacant directional slots are filled from the current top-13 funding-score ranking.
- Retained positions are not increased or re-sized simply because the universe changed.
- A retained position exits through the existing SL/TP engine or a normal regime-policy exit (for example, a long is closed when the regime switches to short-only). After it closes, the next rebalance can fill the vacant slot with a current top-13 candidate.
- Sideways hold continues to freeze the whole existing portfolio and does not open new positions.
- No immediate same-hour replacement after SL/TP; replacement is considered at the next scheduled or regime-change rebalance. This keeps the existing execution cadence unchanged.

## Acceptance
Compare the sticky candidate against the fixed MEAFLOW72 13-symbol control. It passes only if both net return is higher and hourly adverse-mark maximum drawdown is less negative. The previous close-on-removal dynamic variant is included as a diagnostic comparator. No in-sample result is promoted.

## Caveats
Current coin classification sources are not historical point-in-time metadata. Hourly OHLC and the static maintenance/liquidation assumptions remain approximations, not Binance's exact cross-margin engine. No live orders are placed.
