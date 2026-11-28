# EXP-054 — ROE +30% take-profit, 1x/3x/5x

## Status
Preregistered on an isolated branch from the protected MEAFLOW-72 SHA. Not yet executed.

## Hypothesis
A per-position take-profit at +30% return on allocated initial margin (ROE) may end unbounded holding periods without imposing a fixed 3/7/14-day cap.

## Frozen parent and strategy
- Parent SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Strategy: MEAFLOW-72, unchanged.
- Preserve the exact 13-symbol universe, 7-day trailing settled funding score, weekly/regime-change rebalance, BTC 30-day regime thresholds +/-5%, bull both legs, bear short-only, sideways hold-existing/no new entries or additions, unknown flat.
- Initial equity: 100 USDT.
- Leverage variants: 1x, 3x, 5x.
- Costs: 5 bp commission + 2 bp slippage per side.

## Exit rule
- Each symbol position/continuous position episode has its own isolated target.
- ROE is calculated against the initial allocated margin for that episode: unrealized price PnL / (entry notional / leverage). Target: +30%.
- For a long, target mark price = average entry price * (1 + 0.30/leverage); for a short, average entry price * (1 - 0.30/leverage).
- At the first hourly mark-price candle whose high/low reaches the target, close the position at the target price, with adverse execution slippage and normal exit commission applied.
- No 3/7/14-day cap. The position remains open until the +30% ROE target or a strategy rebalance/regime exit closes it.
- A partial resize must preserve the episode's original allocated-margin target basis; direction flip/full close ends the episode and a new position gets a new target.
- No cross-symbol netting of unrealized profit to trigger an exit.
- Funding cashflows are included in portfolio equity but do not count toward the price-based +30% ROE trigger. This isolates the proposed price take-profit from funding income.

## Comparison
- Matched no-take-profit MEAFLOW-72 baseline at each leverage on identical data dates and costs.
- Report final equity, net return, hourly adverse-mark maximum drawdown, liquidation flag/time, trade/exit counts, average/median holding duration, fees, slippage, funding and price PnL.
- Attribute PnL/costs across bull/bear/sideways in the continuous portfolio; clearly label these as regime contributions, not independent regime-only accounts.

## Data and dates
- Free official Binance Vision monthly USD-M fundingRate + 1h markPriceKlines.
- 13-symbol frozen universe.
- Full available common-history window from 2023-01 through 2026-10, subject to archive availability and aligned timestamps. Use same exact dates for all six comparisons (baseline and target at 1x/3x/5x).
- Hourly mark OHLC only; target touch is inferred from high/low. If a candle touches both a target and an adverse liquidation threshold, conservatively resolve liquidation first unless intrabar ordering can be established from finer free data.

## Acceptance / decision gates
- Main objective remains simultaneous improvement in net return and hourly adverse-mark maximum drawdown versus matched no-target baseline.
- If either metric fails, reject; do not promote.
- Leverage variants are compared to their same-leverage baseline; 3x/5x results must not be compared only to the 1x baseline.
- Do not select leverage based on return alone.

## Critical QA
- Verify average entry price and allocated margin across adds/reductions; do not reset target on partial resize.
- Verify target touch direction and no look-ahead: target is known before the candle; fill at target, not candle close.
- Charge exit fees/slippage once, no double counting.
- Reconcile equity identity: initial + price PnL + funding - fees - slippage.
- Report limitations of hourly OHLC target detection and static liquidation assumptions.

## Branch
`research/exp054-roe30-takeprofit`, created from protected parent SHA above.
