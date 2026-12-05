# PUMP-01 — Post-drawdown explosive-move detection

Status: FIRST EVENT STUDY COMPLETE — INITIAL HEURISTIC NOT ACCEPTED FOR TRADING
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

## PUMP-01 first event-study result (2026-12-02)

- Workflow run: https://github.com/MeaAi/mea/actions/runs/46961788150 (success).
- Artifact: `pump01-event-study`, artifact ID `15649674409`.
- Source data: Binance Vision USD-M 1h monthly klines, 2024-01 through 2026-10 inclusive.
- Loaded all 33 requested symbols. Each has 24,840 hourly rows except symbols listed later; WIF 24,418, JUP 24,102, ONDO 24,371, RENDER 19,862 (listed 2024-07-26), TURBO 21,225 (listed 2024-05-30). Missing months in the JSON are listing-history periods, not download failures.
- Sampling: 6-hour observations, 133,994 valid symbol-time opportunities. Forward horizons are next 24h and next 7d.
- Watch rule: 30d OR 60d drawdown <= -30%; 7d realized-volatility percentile <=25%; quote volume >=1.25x trailing 7d median; taker-buy base-volume ratio >=0.53; completed 24h return <15%.
- Watch signals: 931 across 31 symbols.

| Forward target | Base rate | Watch precision | Lift vs base |
|---|---:|---:|---:|
| 24h +20% | 1.2030% | 0.9667% | 0.8036x |
| 24h +50% | 0.0694% | 0.0000% | 0.0000x |
| 24h +100% | 0.0030% | 0.0000% | 0.0000x |
| 24h +200% | 0.0000% | 0.0000% | N/A |
| 7d +20% | 14.6066% | 16.4339% | 1.1251x |
| 7d +50% | 2.0359% | 2.3631% | 1.1607x |
| 7d +100% | 0.3358% | 0.3222% | 0.9595x |
| 7d +200% | 0.0493% | 0.0000% | 0.0000x |

- 7d watch-signal median forward maximum high return: +7.6634%; median adverse excursion: -7.4706%.
- Median volume ratio 1.7081x; median taker-buy ratio 0.5543.
- Illustrative fee/slippage assumption: 5bp fee + 10bp slippage per side. The capped +20% net metric is descriptive only, not executable PnL.
- Interpretation: the heuristic provides only a modest lift for 7d +20% and +50% labels, no lift for +100%/+200%, and underperforms the base rate for 24h +20% and 7d +100%. It is NOT accepted as a trading signal.
- Critical limitations: not a trade backtest; overlapping windows are not independent pump episodes; fixed 33-symbol basket has survivorship/selection bias; no historical OI/order-book/spread; no deduplicated event onset or lead-time measurement; forward high is not a realizable fill; no chronological OOS split. Results are exploratory and must not be used for live trading.

## Current status
First event-study run completed successfully, but the initial watch heuristic is not accepted. Next experiment should identify and deduplicate actual pump episodes, then measure whether features are present 48h/24h/12h/6h/3h/1h before the first threshold crossing. Compare against matched non-event controls and reserve a chronological out-of-sample period. Do not tune this first result on the full sample or report it as strategy profitability.


## PUMP-01 episode / lead-time validation (2026-12-02)

- Separate follow-on branch: `research/pump01-episodes`; PR #4 merged into the research branch only. MEAFLOW72 main and archives untouched.
- Workflow run: https://github.com/MeaAi/mea/actions/runs/46966263750 (success).
- Artifact: `pump01-episode-study`, artifact ID `15652037677`.
- The unchanged watch rule was evaluated hourly on the same 33-symbol USD-M 1h history, 2024-01 through 2026-10. 33 symbols loaded; 5,582 hourly watch timestamps.
- Mechanical episode definition: first hourly candle whose high reaches +20/+50/+100/+200% relative to close 24h or 7d earlier; 168h cooldown per symbol/threshold/horizon.

| Horizon / target | Deduplicated events | At least one watch signal in prior 48h | At least one watch signal in prior 24h |
|---|---:|---:|---:|
| 24h +20% | 507 | 11.637% | 7.495% |
| 24h +50% | 38 | 5.263% | 0.000% |
| 24h +100% | 4 | 0.000% | 0.000% |
| 24h +200% | 0 | N/A | N/A |
| 7d +20% | 1,013 | 11.747% | 8.687% |
| 7d +50% | 172 | 5.814% | 1.744% |
| 7d +100% | 29 | 3.448% | 0.000% |
| 7d +200% | 5 | 0.000% | 0.000% |

Timestamp-level descriptive precision (hourly watch timestamps followed by a deduplicated event in the forward horizon): 24h +20% 1.8631%; 24h +50%/+100%/+200% 0%; 7d +20% 26.7467%; 7d +50% 3.5829%; 7d +100% 0.2508%; 7d +200% 0.0896%.

**Decision: reject the current PUMP-01 watch rule as a large-pump early detector.** It captured only 5.814% of 7d +50% episodes and 3.448% of 7d +100% episodes within 48h; it captured none of the five 7d +200% episodes. Only 1.744% of 7d +50% episodes had a watch signal within 24h. This is not enough lead-time coverage for the intended +50% to +200% objective.

Caveats: events are mechanical threshold crossings, not manually curated pump episodes; the 168h cooldown may merge/suppress events; timestamp precision is not independent-trade precision and may count multiple hourly signals around one event; no matched controls, executable fills, fees, funding, spread/depth, sizing, exits or PnL are modeled; fixed universe survivorship/selection bias remains. Do not deploy or use leverage. Any follow-up detector must be separately pre-registered, compare matched controls, use point-in-time universe membership and chronological OOS validation.

Detailed record: https://github.com/MeaAi/mea/blob/research/pump01-episodes/research/PUMP01_EPISODE_LOG.md


## PUMP-07 — persistent large-aggressor flow + price-impact divergence (REGISTERED; NOT RUN)

- Research branch: `research/pump07-large-flow`, forked from `research/pump01-early-breakout` at PUMP-01's recorded state. No changes to MEAFLOW72 main, MEAFLOW-52 archive, Fixed13 archive, or prior experiment branches.
- Purpose: test whether persistent, unusually large aggressive-buy notional flow that is not yet reflected in price (absorption / low price impact) precedes explosive upside events better than matched non-event controls. This is a new hypothesis, not a claim of predictive power.
- Prior-work guardrail: PUMP-01's unsigned price/volume heuristic is rejected. Existing `orderflow_diagnostic.py` already contains single-minute taker-imbalance, whale-imbalance, OFI/whale agreement, and a same-minute absorption proxy. PUMP-07 must NOT simply rerun those unchanged. Its distinct test is multi-hour persistence + large-trade notional concentration + price-impact divergence, evaluated against event-matched controls and with strict chronology.
- Data: official Binance USD-M monthly aggTrades plus matching 1m klines. Existing `binance_public_pipeline.py` can create minute-level aggressive buy/sell quote flow and whale-notional aggregates. Its current pilot supports at most 2 months and 3 symbols. Before any archive download, estimate compressed archive sizes using remote metadata and enforce a small-download cap; do not start a multi-symbol month if estimated total exceeds 150 MB without first reducing scope. Reuse already available klines where possible. Do not commit raw archives or large derived datasets to Git.
- Pilot scope: one month, BTCUSDT/ETHUSDT/SOLUSDT only if the combined size gate passes; otherwise begin with BTCUSDT alone. Pilot is feature QA only and must not be misrepresented as a full historical result.
- Candidate features, computed only from information available at each minute close:
  1. Large-aggressor buy notional share and buy-minus-sell notional imbalance; calibrate large-trade threshold on training data only (initial candidate: rolling 95th percentile of individual aggTrade quote notional, not a fixed dollar threshold).
  2. Persistence over trailing 6h, 12h, 24h and 48h windows (fraction of windows/minutes with positive large-buy net flow; cumulative signed large-trade notional).
  3. Price-impact divergence: cumulative aggressive-buy notional is high while close-to-close return and realized price impact remain muted; separately test whether the subsequent move is continuation or whether apparent buying is absorbed.
  4. Liquidity normalization: divide flow by contemporaneous/lagged quote volume; exclude illiquid observations and record spread/depth availability limitations.
- Event labels: deduplicated first threshold crossings of +20%, +50%, +100%, +200% from a causal reference price over 24h and 7d; use a cooldown and report sensitivity to 24h/72h/168h deduplication. Do not use future highs as executable entry prices.
- Controls: for each event, sample non-event symbol-times matched by coin, calendar period, volatility, quote-volume/liquidity and drawdown/base state. Keep all windows from a single episode in one split. Use point-in-time listing/contract eligibility when data permits; clearly disclose any remaining fixed-universe survivorship bias.
- Evaluation: event capture/recall at 48h/24h/12h/6h/3h/1h lead times; precision and false-positive rate per independent signal episode; event lift vs matched controls; signal frequency; median lead time; missed-event count; adverse excursion; and next-bar executable return after fee/slippage sensitivity. Report +20/+50/+100/+200 separately.
- Validation: chronological train/validation/test split; freeze thresholds before OOS; no random row split; no overlapping-event leakage; bootstrap confidence intervals clustered by coin/episode. A promising in-sample result is not acceptance.
- Acceptance gate: in chronological OOS, the signal must improve +50% and +100% event capture over matched controls, with a materially lower false-positive rate than PUMP-01, while retaining sufficient lead time and positive net expectancy after realistic costs. +200% is reported separately due to rarity. Do not force a positive conclusion; reject if gates fail.
- Status: REGISTERED ONLY. No PUMP-07 data download, feature run, event study, or trading backtest has been executed in this branch yet. The only completed PUMP event results remain the PUMP-01 rejected results above.
- Next action: implement a size-estimation/QA gate, then run the smallest viable aggTrades pilot; inspect checksums, timestamp units, missing minutes, row counts and feature reconciliation before any event test.
