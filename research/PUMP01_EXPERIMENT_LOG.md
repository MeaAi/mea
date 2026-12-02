# PUMP-01 — Post-drawdown explosive-move detection

Status: REGISTERED / DATASET AND EVENT STUDY PENDING
Branch: `research/pump01-early-breakout`
Parent: `research/exp128-funding-consistency`
Protected MEAFLOW72 main SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`
MEAFLOW72 main, MEAFLOW-52 archive, Fixed13 archive and prior experiment branches must remain unchanged.

## Research question
Can USDT-margined Binance symbols that have experienced a prolonged drawdown be identified before an unusually large positive move (+20%, +50%, +100%, or +200%) begins, with enough lead time and executable liquidity to trade profitably after fees and slippage?

## Hypothesis
A post-drawdown base may exhibit a combination of volatility compression, abnormal but initially non-breakout volume, buyer-initiated trade imbalance, relative strength versus BTC, and changes in open interest/funding before an explosive upside move. No single feature is assumed predictive in advance. Features must be evaluated independently and jointly using only information available at each timestamp.

## Proposed research stages
1. Build a point-in-time universe of Binance USDT symbols, respecting each contract's listing/delisting dates and historical tradability. Avoid survivorship bias.
2. Detect drawdown/base candidates using trailing 30–60 day drawdown and subsequent consolidation/compression. Thresholds are to be selected on a training period only and frozen before OOS.
3. Label events by forward maximum return thresholds +20%, +50%, +100%, +200%, with explicit horizons (initially 24h and 7d); record time-to-event and maximum adverse excursion.
4. Measure lead-time features at 48h, 24h, 12h, 6h, 3h and 1h before event onset: relative volume, volatility compression/expansion, taker buy/sell imbalance, BTC-relative strength, open-interest change, funding and spread/depth where historical data exists.
5. Compare against matched non-event candidates and random/base-rate controls. Prevent look-ahead, label leakage, overlapping-event leakage and duplicate pump episodes.
6. Convert only promising frozen signals into a causal execution backtest with next-bar entry, realistic taker fees, spread/slippage, funding, minimum notional/quantity, and stop/exit logic.
7. Report precision, recall, false-positive rate, lead time, event capture by threshold, net expectancy, profit factor, drawdown, exposure, trade count, monthly results and chronological OOS results.

## Initial test design (not yet executed)
- Venue: Binance USD-M USDT perpetuals initially; spot may be a separate robustness study.
- Candidate formation: 30–60 day prior drawdown followed by a base/compression phase.
- Event thresholds: +20%, +50%, +100%, +200%.
- Lead-time checkpoints: 48h, 24h, 12h, 6h, 3h, 1h.
- Feature families: volume anomaly, volatility compression, taker-flow imbalance, BTC-relative strength, open-interest change, funding, liquidity/spread.
- Execution must assume entry only after the signal is observable; never enter at the event's retrospectively identified low or breakout candle close.
- First stage is event-study/signal validation, not a live-trading strategy.

## Acceptance and rejection rules
- No claim of predictive ability from event examples alone. Compare to matched controls and base rates.
- Freeze thresholds on training data; evaluate on a later chronological OOS period.
- Reject signals whose apparent edge disappears after fees, slippage, liquidity filters or point-in-time universe correction.
- Report missed events and false positives, not only captured winners.
- A one-month 100-to-1,000 USDT objective is an aspirational target, not an acceptance criterion or guaranteed outcome. No live deployment based on in-sample results.
- MEAFLOW72's separate acceptance rule remains unchanged; PUMP-01 must not modify or replace MEAFLOW72.

## Prior-work guardrail
Before implementing features, inspect the existing experiment ledger and avoid relabeling previously tested momentum, unsigned price-volume, OBI/OFI, funding-level/acceleration/sign-consistency, leverage, volatility-weighting or drawdown-throttle experiments as new discoveries. PUMP-01 is distinct only if it tests a point-in-time post-drawdown event-detection problem with explicit lead-time labels and false-positive controls.

## Current status
Registered only. No PUMP-01 dataset, event labels, signal results, backtest metrics or performance claims exist yet.
