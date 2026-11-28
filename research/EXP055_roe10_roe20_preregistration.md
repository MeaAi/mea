# EXP-055 — independent +10% and +20% ROE take-profit tests

## Status
Preregistered on isolated branch `research/exp055-roe10-roe20-takeprofit`, created from the corrected EXP-054 experiment branch tip. No changes to protected MEAFLOW-72.

## Hypothesis
Lower per-position price-ROE targets (+10% and +20%) may capture profitable moves earlier than +30% ROE. Each target is tested independently; they are not combined into a ladder or sequential strategy.

## Frozen strategy and comparison
- Protected MEAFLOW-72 parent SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Code inherits the corrected EXP-054 simulator, including the fix that deducts take-profit exit slippage from equity.
- Exact 13-symbol universe, 7-day trailing settled funding score, weekly/regime-change rebalance, BTC 30-day regime thresholds +/-5%, bull both legs, bear short-only, sideways hold-existing/no new entries or additions, unknown flat.
- Initial equity: 100 USDT.
- Leverage: 1x, 3x, 5x.
- Costs: 5 bp commission + 2 bp slippage per side.
- Free Binance Vision monthly USD-M fundingRate + 1h markPriceKlines; common aligned window 2023-01 through 2026-10.
- For each leverage, one no-target baseline is matched separately against +10% ROE and +20% ROE.

## Independent exit rules
- Test A: close each symbol episode when price-based unrealized PnL reaches +10% of that episode's original allocated margin.
- Test B: independently close each symbol episode at +20% of original allocated margin.
- ROE is price-PnL-based; funding cashflows affect portfolio equity but do not trigger the target.
- Episode initial margin is fixed at initial entry and preserved through partial reductions/additions; weighted average entry is updated on adds. A full close/direction flip ends the episode and a new episode starts with a fresh margin basis.
- Target touch is inferred from hourly mark-price high/low; fill at target with adverse slippage and one exit commission. Liquidation stress is checked first within each candle.
- No holding-duration cap. Normal strategy rebalance/regime exits remain active.
- +10% and +20% are separate complete simulations from the same starting conditions; never apply +10% then +20% to the same position.

## Required reporting and decision gate
- Report final equity, net return, hourly adverse-mark maximum drawdown, liquidation flag/time, take-profit exit count, fees, slippage, price/funding PnL, and bull/bear/sideways attribution where available.
- For each target, compare only with its matched no-target baseline at the same leverage.
- Acceptance requires BOTH higher net return AND less-negative hourly adverse-mark max drawdown. If either fails, reject. No promotion from a single full-history result; any candidate requires separate chronological OOS validation and simulator audit.
- Reconcile non-liquidated equity: initial capital + price PnL + funding PnL - fees - slippage. For liquidation cases, separately account for terminal liquidation write-off.

## Critical limitations
- Hourly OHLC does not reveal exact intrabar ordering.
- Static 0.5% maintenance-margin and 1% liquidation-fee proxy is not Binance's exact symbol/leverage-tier liquidation engine.
- Cross-portfolio approximation is not the exchange's exact isolated/cross margin engine.
- Fixed 13-symbol universe has survivorship/listing-history limitations.
- The unusual EXP-054 3x +30% result is not assumed valid as a general pattern; lower targets must independently pass accounting and robustness checks.
