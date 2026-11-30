# EXP-092 preregistration — dynamic liquidity top-13

## Research question
Does re-ranking the eligible crypto universe by trailing 30-day median quote volume improve the risk/return pair, and how much membership turnover does that create?

## Frozen protocol
- Dates: 2026-08-03 00:00 UTC to 2026-11-01 00:00 UTC exclusive.
- Initial equity: 100 USDT; leverage 3x.
- Position exits: SL60 + TP10, both expressed as ROE percent of initial position margin.
- Costs: 5 bp commission and 2 bp slippage per side.
- Portfolio: exactly two long and two short positions in bull; two shorts in bear; sideways holds existing positions without additions; unknown regime flat.
- Regime: trailing 30-day BTC mark return above +5% bull, below -5% bear, otherwise sideways.
- Universe: coverage-validated top-100 crypto candidate pool from EXP-091. Each UTC day, rank by median quote volume across the prior 30 completed daily candles; top 13 become eligible at the next rebalance. No current-day volume or future data.
- Matched controls: fixed MEAFLOW72 13-symbol control and EXP-091 static top13/top30/top50.
- Metrics: final equity, net return, hourly adverse-mark max DD, exits/liquidation, daily event-marked equity curve, rebalance-level selected-set changes, additions/removals, and average Jaccard changed fraction.

## Acceptance and disposition
Dynamic top-13 passes only if both net return is higher and hourly adverse-mark max drawdown is less negative than the fixed 13-symbol control. Otherwise reject. No in-sample result is promoted. MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.

## Caveats
Current CoinGecko and NasdaqTrader classifications are not historical point-in-time lists. Daily equity curve is sampled at the final funding event for each UTC date, not every tick. Hourly OHLC and static maintenance/liquidation assumptions are approximations, not Binance's exact cross-margin engine.
