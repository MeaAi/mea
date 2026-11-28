# EXP-057 — bear-only take-profit validation (PREREGISTERED)

## Objective
Test the two strongest prior numerical candidates with their take-profit exits enabled only during the bear regime:
- 1x leverage with +10% ROE target.
- 3x leverage with +30% ROE target.

The goal remains simultaneous improvement in net return and hourly adverse-mark maximum drawdown versus a leverage-matched no-target baseline. A result that improves only one metric is rejected.

## Protected strategy and isolation
- Repository: `MeaAi/mea`.
- Protected MEAFLOW-72 parent SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- All changes and runs are isolated on `research/exp057-bear-only-takeprofit`.
- Main strategy is not modified.

## Fixed setup
- Free official Binance Vision USD-M `fundingRate` and hourly `markPriceKlines`.
- 13-symbol universe: BTC, ETH, BNB, XRP, ADA, DOGE, SOL, LINK, LTC, BCH, DOT, TRX, AVAX.
- Full aligned period from Jan 2023 through Oct 2026.
- Initial equity: 100 USDT.
- One-way commission: 5 bp; one-way slippage: 2 bp.
- MEAFLOW-72 regime policy: bull both legs; bear short-only; sideways hold existing positions with no new entries/additions; unknown flat.
- Regime classification: trailing 30-day BTC mark-price return; bull above +5%, bear below -5%, otherwise sideways.

## Single experimental change
The take-profit target is permitted to execute only when the current hourly regime is `bear`.
- If target price is touched during bull, sideways, or unknown, no TP exit occurs at that time.
- The position remains open until a later bear-hour target touch or an ordinary strategy rebalance/regime exit.
- The original episode margin and weighted average entry rules remain unchanged.
- Funding cashflows do not trigger the price-based target.
- Liquidation stress is checked before TP execution.
- Hourly mark OHLC high/low touch is inferred; adverse slippage and one exit commission are applied.

## Matched runs
At each leverage, compare one no-target baseline against the bear-only target using identical dates, data, strategy policy, starting equity and costs:
- 1x: no-target vs +10% ROE, bear-only.
- 3x: no-target vs +30% ROE, bear-only.

No 5x run is included because prior 5x TP candidates liquidated and failed. The two candidate variants are independent, not combined.

## Required reporting
For each matched pair: final equity, net return, hourly adverse-mark maximum drawdown, liquidation flag/time, TP exit count, fees, slippage, price PnL, funding PnL, and bull/bear/sideways attribution. Reconcile non-liquidated equity to starting equity + price PnL + funding PnL - fees - slippage.

## Decision rule
A candidate passes only if both net return increases and maximum drawdown becomes less negative than its matched baseline. Even if the full-history numerical gate passes, no promotion without independent sizing/event-order/simulator audit and chronological out-of-sample validation.

## Known limitations
Hourly OHLC cannot establish exact intrabar order; static 0.5% maintenance-margin and 1% liquidation-fee assumptions are not Binance's exact symbol/leverage brackets; cross-portfolio margin approximation; fixed-universe survivorship/listing-history risk; full-history data are in-sample.
