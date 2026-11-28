# EXP-056 — independent +50% ROE take-profit test

## Status
Preregistered on isolated branch `research/exp056-roe50-takeprofit`, copied from the corrected EXP-055 experiment branch. No changes to protected MEAFLOW-72.

## Hypothesis
A wider +50% price-based ROE take-profit target may let profitable positions run longer while still capturing large moves. It is tested as a single independent rule against a matched no-target baseline.

## Frozen setup
- Protected MEAFLOW-72 parent SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Corrected simulator inherited from EXP-054/055, including exit-slippage deduction.
- 13-symbol universe and exact MEAFLOW-72 policy: bull both legs, bear short-only, sideways hold existing/no new entries or additions, unknown flat.
- Free Binance Vision USD-M fundingRate + 1h markPriceKlines; aligned window Jan 2023–Oct 2026.
- Initial equity 100 USDT; leverage 1x, 3x, 5x; commission 5 bp + slippage 2 bp per side.

## Exit rule
- Close a symbol episode when price-based unrealized PnL reaches +50% of its original allocated margin.
- Original episode margin persists through partial reductions/additions; weighted average entry updates on adds. Full close/direction flip starts a new episode with a fresh margin basis.
- Funding cashflows affect portfolio equity but do not trigger the price-based target.
- Hourly mark-price OHLC high/low touch is inferred; fill at target with adverse slippage and one exit commission. Conservative liquidation stress is checked first within each candle.
- No holding-duration cap; normal strategy rebalances and regime exits remain active.

## Matched design and decision gate
- For each leverage, run one no-target baseline and one +50% target from identical starting conditions. The +50% target is independent; no target ladder or combination with 10/20/30% rules.
- Report final equity, net return, hourly adverse-mark max DD, liquidation flag/time, target exit count, fees, slippage, price/funding PnL and bull/bear/sideways attribution.
- Acceptance requires BOTH higher net return AND less-negative max DD versus matched baseline. No promotion without independent simulator/accounting audit and chronological OOS validation.
- Reconcile non-liquidated equity as 100 + price PnL + funding PnL - fees - slippage; separately account for liquidation write-off.

## Limitations
Hourly OHLC intrabar ambiguity; static 0.5% MMR and 1% liquidation-fee proxy is not Binance's exact bracket engine; cross-portfolio approximation; fixed universe survivorship/listing-history risk. Full-history results are in-sample, not OOS proof.
