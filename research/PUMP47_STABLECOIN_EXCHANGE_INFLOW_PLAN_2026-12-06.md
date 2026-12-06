# PUMP47 — stablecoin exchange-inflow liquidity pulse (2026-12-06)

Branch: `research/pump14-microstructure-sample`
Status: **NEW HYPOTHESIS / RESEARCH REVIEW + PLAN ONLY — NOT TESTED**
Priority: evaluate before PUMP46. No live scanner, alert, order, or MEAFLOW72 change.

## 1. Prior-art audit

The PUMP master log and repository tree were searched before registration.
- PUMP07/PUMP08: coin-specific aggTrade P95/P99 notional-tail shares.
- PUMP14/PUMP28: trade-flow imbalance, buyer/seller flow, whale and activity confirmation; PUMP28's volume/activity confirmation was rejected on its holdout.
- PUMP32/35/36: price-return/recovery and contemporaneous BTC/market-basket relative returns.
- PUMP37: spot/futures basis, rejected.
- PUMP42C: trade-size bands and inter-arrival CV, no promotion.
- PUMP41/PUMP09: OI historical point-in-time data and funding capture are blocked/unvalidated.
- PUMP46: cross-crypto lagged-return lead–lag is newly registered but not tested.
The master log and tree contain no prior PUMP experiment for blockchain stablecoin transfers into exchange wallets, exchange netflow, or chain-level stablecoin liquidity pulses. This is distinct from exchange order flow and aggTrades.

## 2. External evidence and limitations

1. Chi, Chu & Hao (revised 18 Aug 2025), *Return and Volatility Forecasting Using On-Chain Flows in Cryptocurrency Markets*: reports intraday 1–6h predictive relationships. USDT net inflows into exchanges positively predict BTC and ETH returns at multiple intervals; ETH net inflows negatively predict ETH returns/volatility. This is a working paper / SSRN, not a direct altcoin-pump validation.
   - https://ssrn.com/abstract=4630115
2. *Does what happens on-chain stays on-chain?* (Journal of International Money and Finance, 2025): reports token usage intensity positively associated with returns, while token flows into exchanges and exchange deposits are negatively associated with returns. It uses Ethereum-based token transaction data; results do not automatically generalize to all USD-M futures contracts.
   - https://doi.org/10.1016/j.jimonfin.2025.103408
3. CryptoQuant's 2026 descriptive analysis cautions that raw BTC exchange inflow spikes alone are weak predictors; it reports the aggregate spike group was not better than baseline and that persistence/reversal and sender composition matter. This is a provider analysis, not peer-reviewed evidence. Avoid a naive one-day raw-netflow trigger.
   - https://www.cryptoquant.com/blog/6afe506827da9460d2ae9545-Exchange-Netflow-When-Bitcoin-Inflows-Actually-Matter

## 3. Frozen candidate hypothesis

A market-wide increase in stablecoin transfers from investor wallets into known exchange wallets may indicate incoming deployable liquidity, and may precede broad altcoin upside.
- Primary asset: USDT; USDC secondary only if the exact historical exchange-wallet coverage is independently verifiable.
- Primary feature: net stablecoin exchange inflow (exchange inflow minus exchange outflow), normalized by its own trailing historical distribution and supply/transfer activity; raw absolute flow alone is not accepted.
- Primary timing: use only transfers observed on-chain strictly before decision time; evaluate 1h, 3h and 6h fixed horizons separately, with 6h primary because the cited paper reports 1–6h relationships.
- Outcome: existing +20% maximum high within 48h label for eligible altcoins; measure event recall, false alerts per coin-day, precision/PR-AUC, lead-time, and cross-symbol/chronological consistency.
- Evaluate whether the signal is market-wide (BTC/ETH/altcoin breadth) or only a BTC/ETH effect. Do not assume an ETH/BTC relationship transfers to smaller altcoins.

## 4. Feasibility and stop gates

Before any feature calculation:
1. Identify a reproducible historical source with timestamped transfers and versioned exchange-wallet labels.
2. Verify first-availability/ingestion time, chain coverage, wallet-label provenance, token contract mapping, decimals, bridge/wrapped-token handling, and chain reorganizations.
3. Build a small feature-blind coverage audit against the existing event/control sample; report exact byte/API cost and missingness before retrieval.
4. If historical point-in-time data or exchange wallet labels cannot be verified, stop. Do not substitute current dashboards or retrospectively revised labels.
5. No 911-symbol coverage claim: ERC-20 flow is only valid for the covered Ethereum-token subset. Non-EVM and unsupported tokens remain NA, not zero.
6. Compare against PUMP32 and PUMP46 only on a common valid sample; keep all sealed holdouts closed. No threshold sweep on holdout.

## 5. Decision

**PUMP47 is the higher-priority hypothesis for a feasibility audit, not a proven or tested signal.** It is more directly tied to liquidity deployment than PUMP46's price-only lead–lag feature, and it has relevant 1–6h literature. Its main risks are wallet-label quality, incomplete chain coverage, revised historical data, and transfer flows that may be exchange-internal movements rather than fresh buying power.

No market data was downloaded; no feature/model/threshold test was run; no live scanner, alert or order changed. MEAFLOW72 and default branch untouched.
