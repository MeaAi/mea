# EXP-094 preregistration — dynamic top-13 with immediate vacancy refill

## Hypothesis
When a dynamic-liquidity top-13 position closes by SL or TP, immediately refill the vacant directional slot at that same hourly candle close using the current top-13 universe and the trailing 7-day funding score, instead of waiting for the next scheduled weekly rebalance.

## Frozen protocol
- Period: 2026-08-03 00:00 UTC to 2026-11-01 00:00 UTC exclusive (same EXP-092/093 90-day window).
- Initial equity 100 USDT; leverage 3x; SL60 + TP10 as ROE percentage of initial position margin.
- Commission 5 bp one-way and slippage 2 bp one-way.
- Two positions per permitted direction; regime policy bull both, bear short-only, sideways hold/no additions, unknown flat.
- Dynamic universe: daily top-13 by median quote volume over the prior 30 completed UTC daily candles; no current-day/future data.
- Funding rank: trailing 7-day funding-rate sum, lowest score long and highest score short, matching EXP-093.
- Open positions remain sticky if their symbol leaves the top-13, while the regime permits the position direction.
- Immediate replacement occurs at the same hourly mark-candle close after SL/TP execution; replacement is sized to the existing per-slot rule and charged 5 bp commission plus 2 bp slippage.
- No new entry during sideways hold or when the active regime disallows that direction.
- Matched controls: fixed MEAFLOW72-13, dynamic close-on-removal, dynamic sticky-until-exit, and new dynamic immediate-refill. Same data, dates, ranking, fees, regime, SL/TP and leverage.

## Acceptance
The new immediate-refill candidate must beat the fixed MEAFLOW72-13 control on BOTH net return and less-negative hourly adverse-mark max drawdown. If either fails, reject. Do not promote from this in-sample window.

## Execution caveats
Hourly OHLC cannot establish exact intrahour ordering or fills. Replacement is modeled at hourly close after stop/target detection. This is not the Binance private liquidation engine; static margin/liquidation proxies remain. No live orders are placed.
