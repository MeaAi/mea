# PUMP47 — spot-only stablecoin liquidity pulse (2026-12-06)

Branch: `research/pump14-microstructure-sample`
Status: **REFINED HYPOTHESIS / FEASIBILITY AUDIT ONLY — NOT TESTED**
Priority: ahead of PUMP46 for source feasibility, not approved for live use.

## 1. Prior-art audit

The PUMP master log and repository tree were reviewed. Prior work includes PUMP07/08 trade-size tails, PUMP14/PUMP28 trade-flow/imbalance/activity/whale filters (the PUMP28 volume/activity filter was rejected), PUMP32/35/36 price momentum and contemporaneous relative returns, PUMP37 spot/futures basis (rejected), PUMP42C aggTrade inter-arrival and size bands (not promoted), PUMP41 OI source audit and PUMP09 funding capture blockers. No earlier PUMP test was found for blockchain stablecoin transfers into known exchange wallets split by spot versus derivatives venue, with point-in-time wallet-label history. This is distinct from exchange order-book flow and aggTrades.

## 2. Literature review — mixed evidence, not a universal bullish rule

1. Chi, Chu & Hao (SSRN paper revised 18 Aug 2025; sample 2017–2023): USDT net inflows into exchanges positively forecast BTC and ETH returns at multiple 1–6h intervals; ETH net inflows negatively forecast ETH returns. BTC net inflows generally lack predictive power for BTC returns. This is a working paper and does not test smaller-altcoin +20%/48h events.
   - https://ssrn.com/abstract=4630115
2. *Does what happens on-chain stays on-chain?* (Journal of International Money and Finance, 2025; >180m Ethereum token transaction records): higher token usage intensity is positively associated with returns, while token inflows/deposits to exchanges are negatively associated with returns. This concerns token deposits/supply pressure, not stablecoin funding flows.
   - https://doi.org/10.1016/j.jimonfin.2025.103408
3. CryptoQuant's 2026 descriptive analysis reports that nearly 94% of its tracked stablecoin exchange reserves sit on derivatives venues, mostly as margin collateral; large aggregate inflow spikes did not robustly outperform baseline for BTC at the reported 30d horizon. Spot outflows, not broad inflow spikes, had the clearest negative subsequent BTC result in that analysis. Provider analysis, not peer-reviewed; horizon differs from our pump target.
   - https://cryptoquant.com/blog/6b045e0525900016f066580a-Stablecoin-Exchange-Reserves-What-the-Buying-Power-on-Exchanges-Really-Signals
4. CryptoQuant documentation explicitly says its exchange wallet clustering updates periodically and historical stablecoin flow data is not point-in-time accurate.
   - https://userguide.cryptoquant.com/api/stablecoin-exchange-flows
5. Glassnode documents immutable append-only PiT exchange netflow endpoints, but requires API access and asset support must be checked.
   - https://docs.glassnode.com/basic-api/endpoints/pit
6. Dune's CEX Flows dataset states 300+ named entities across 28 chains, hourly refresh, flows from Aug 2022, and point-in-time labels applied only from the date Dune first served a label; internal and cross-CEX transfers are separately classified. Access/API cost and actual stablecoin coverage need verification.
   - https://dune.com/data/cex-flows

## 3. Refined hypothesis (not yet tested)

Do not aggregate all exchange destinations. Separate:
- Spot CEX stablecoin net inflow: candidate deployable spot buying liquidity.
- Derivatives CEX stablecoin net inflow: collateral/leverage and volatility context, direction ambiguous.
- Cross-CEX and same-exchange internal movements: exclude from new external liquidity.
- Mint/burn, bridge/wrapped-token and treasury transfers: identify and exclude or separately label.

Primary stablecoin: USDT. USDC is secondary only if historical PIT coverage is verified. Prefer Dune PIT labels for the feasibility test; fallback Glassnode PIT only if it supports the required stablecoin/chain/interval. CryptoQuant non-PIT endpoint is not admissible for a strict historical backtest.

Feature candidates fixed in advance:
- Spot net inflow (USD) / trailing 30d median absolute spot flow, plus robust z-score using only prior data.
- Number of distinct external source wallets contributing to spot net inflow (breadth).
- Spot share = spot net inflow / (spot + derivatives positive net inflow), only where denominator is meaningful.
- Derivatives netflow is context/control, not bullish confirmation by itself.
Primary timing: completed 1h buckets; assess 1h, 3h, 6h fixed horizons, with 1h primary based on the arXiv version's strongest USDT effect. All data must have been available by decision time.
Outcome: future maximum high >=+20% within 48h, excluding decision candle. Evaluate recall, false alerts per coin-day, PR-AUC, lead-time, coverage and stability by symbol/chain/time slice. Also test whether signal is market-wide breadth versus focal-coin-specific.

## 4. Feasibility gates

1. Verify historical point-in-time label availability and label first-seen timestamps.
2. Verify stablecoin contract, chain, token decimals, transfer timestamp versus ingestion timestamp, reorg handling, and exclusion of internal/cross-CEX flows.
3. Confirm spot/derivatives venue classification at the historical time, not only current venue tags.
4. Determine whether Dune public dataset/API can provide required raw/aggregated fields without paid access; estimate query credits/bytes before execution. Glassnode requires API key; no key assumed.
5. Build feature-blind coverage audit on existing PUMP event/control anchors. Report exact coverage and missingness; no replacement based on signal values.
6. If PIT labels or spot-vs-derivatives classification cannot be reconstructed, stop. Do not use current labels retroactively.
7. Compare PUMP47 only on common valid anchors with PUMP32 and PUMP46; keep sealed holdouts closed. No threshold sweeps.

## 5. Decision

**PUMP47 remains the top feasibility candidate, but the broad all-exchange netflow version is rejected.** The only admissible version is spot-only external stablecoin netflow with derivatives separated and PIT labels. The evidence is mixed and not direct proof of small-altcoin pumps. If the required PIT venue labels are inaccessible, PUMP47 is blocked and PUMP46 becomes next candidate.

No market data downloaded, no feature computed, no performance test run, no live scanner/alert/order change. MEAFLOW72 and default branch untouched.
