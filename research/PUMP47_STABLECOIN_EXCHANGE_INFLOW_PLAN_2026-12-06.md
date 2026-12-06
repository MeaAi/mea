# PUMP47 — stablecoin transfer origin/destination event study (2026-12-06)

Branch: `research/pump14-microstructure-sample`
Status: **HYPOTHESIS REFINED / DATA ACCESS BLOCKER / NOT TESTED**
Priority: research only; no live approval.

## 1. Prior-art check

PUMP07/08 trade-size tails; PUMP14/PUMP28 exchange trade-flow/imbalance/whale/activity confirmations; PUMP32/35/36 price momentum and contemporaneous relative returns; PUMP37 spot/futures basis; PUMP42C aggTrade size/inter-arrival. No earlier PUMP test located for on-chain stablecoin transfer event studies split by sender/receiver economic category (investor/unknown, exchange, issuer/treasury) and transfer direction. This is distinct from order-book/aggTrade whale activity. Do not conflate it with PUMP28.

## 2. Literature — what it actually supports

- Ante, Fiedler & Strehle (2021), 1,587 stablecoin transfers >=$1m (Apr 2019–Mar 2020): significant abnormal BTC returns and volume around transfers; effects differed across sender/receiver categories (unknown, exchange, treasury). It does not prove a stablecoin inflow predicts altcoin +20%/48h; this supports a category-conditioned event-study hypothesis only. https://doi.org/10.1016/j.techfore.2021.120851
- Chi, Chu & Hao (SSRN revised 2025): USDT net exchange inflows positively forecast BTC/ETH returns at some 1–6h horizons; ETH net inflows have differing/negative effects. Working paper, majors only, not altcoin pump evidence. https://ssrn.com/abstract=4630115
- Kristoufek (2022) finds stablecoin supply/market-cap changes largely follow BTC/altcoin gains rather than act as a durable long-run spark; cautions against broad stablecoin market-cap expansion as pump trigger. https://doi.org/10.1186/s40854-022-00343-8
- JIMF (2025) finds token inflows/deposits to exchanges correlate with negative token returns, consistent with sell pressure; these are token deposits, not stablecoin funding flows. https://doi.org/10.1016/j.jimonfin.2025.103408

## 3. Data-source audit — blockers

A. Dune CEX Flows product:
- Claims 300+ exchange entities / 28 chains, flows from 28 Aug 2022, hourly refresh, and point-in-time exchange labels. Internal and cross-CEX moves are separated.
- Full PIT history is offered via API/Datashare; product page says Request access. Need verify plan/access, stablecoin asset-level coverage, event-time latency and cost before test.
- https://dune.com/data/cex-flows
- https://dune.com/markets/cex-flows

B. Dune Stablecoins Enterprise dataset:
- Dataset collection states 38 chains and transfer/activity categories; enriched activity labels include CEX, issuer, bridge, lending, DEX etc.
- But enriched tables are Enterprise; named-entity attribution for specific CEX wallets is still in active development. Labels are recomputed on pipeline runs and entity attribution updated periodically. This does not establish immutable point-in-time historical labels.
- Thus it cannot currently be assumed to provide the exact historical named-exchange PIT labels needed for a strict backtest.
- https://dune.com/data/stablecoins

C. CryptoQuant:
- Has spot and derivatives stablecoin flow aggregates, but explicitly lacks PIT accuracy due to periodic wallet-cluster updates. Not admissible for historical OOS.
- https://userguide.cryptoquant.com/api/stablecoin-exchange-flows

D. Glassnode:
- PIT exchange netflow endpoint documentation exists, but stablecoin-specific coverage, venue split, API entitlement and historical availability remain unverified.
- https://docs.glassnode.com/basic-api/endpoints/pit

## 4. Refined experiment, conditional on PIT source access

Do not use total stablecoin market cap or raw all-exchange netflow as a bullish trigger. Primary test becomes a category-conditioned large-transfer event study:
- Only transfers >=$1m (fixed threshold from the 2021 event-study precedent; also report coverage, no threshold search).
- Sender and receiver categories: unknown/whale, exchange, issuer/treasury; direction matrix kept separate.
- Exclude internal and cross-CEX transfers; separate mint/burn/bridge flows.
- Compute abnormal BTC/ETH/altcoin volume and returns in fixed windows 1h/3h/6h around transfer; then test if category-specific activity precedes focal-altcoin +20% maximum high within 48h.
- Avoid assuming BTC event-study effect generalizes to smaller alts. Compare focal coin basket and market-wide breadth.
- All timestamps use data availability time, not just block time. If no historical label-version timestamp, no backtest.
- Common sample compare PUMP32/PUMP46; sealed holdouts stay closed.

## 5. Decision

**PUMP47 remains an interesting, distinct on-chain hypothesis but is BLOCKED at source/label access.** Its original broad spot-stablecoin-netflow bullish trigger is rejected as too coarse. The sender/receiver category-conditioned event study is the only version retained for possible testing. PUMP46 remains the next executable hypothesis if PIT transfer labels cannot be acquired.

No data downloaded, no features computed, no performance test, no scanner/alert/order changed. MEAFLOW72 and default branch untouched.
