# PUMP-09: Trade-size distribution transition and jump clustering — research plan

Date: 2026-12-04  
Branch: `research/pump07-early-accumulation`  
Status: **PROPOSED — no extraction or test started**  
Main strategy: MEAFLOW72 remains untouched.

## Why this is not a PUMP-08 parameter retune

PUMP-08 tested the share of quote notional in individual aggTrades above a rolling P95 trade-size threshold. Its paired result failed in both 2025 development and 2026 chronological OOS. PUMP-07 also found the P99 diagnostic and simple directional-flow features weak. These findings must not be rebranded as success.

A literature review suggests a genuinely different question: information may be distributed across medium and smaller trade sizes, and crypto price jumps can cluster over time. Research on tick-by-tick crypto data reports stealth trading through medium/small trades; a 2024 multi-exchange study documents temporal clustering of jumps. Binance aggTrades are compressed observations: trades at the same price and taking side within about 100 ms are aggregated, so they are not individual investor/order identities.

## Hypothesis to investigate

Before a sharp upward move, the **composition and arrival rate of trade sizes across multiple relative-size bands** may shift, alongside the clustering/acceleration of short-horizon price jumps. This is distinct from PUMP-08's single P95-tail notional-share feature.

Candidate features, frozen before calculation:
- Per-symbol trade-size distribution bands, using thresholds estimated only from the prior 30 completed UTC days (e.g. quantile bands Q50–Q75, Q75–Q90, Q90–Q95, Q95–Q99, and >Q99).
- For each band: trade count rate and quote-notional rate; compare each with that symbol's trailing baseline. Do not interpret an aggTrade as a unique participant.
- Kline-based jump-cluster/acceleration diagnostic from completed 1-minute candles, with no future candles and no overlapping label leakage.
- Activity controls: total quote notional, total aggTrade count, realized volatility, and symbol liquidity/regime.

No single band or horizon may be selected after looking at the 2026 results and then reported as an untouched OOS discovery.

## Validation safeguards

1. Keep PUMP-08 anchors, labels, controls, 2025 development and 2026 OOS fixed for a **diagnostic exploratory** replication only. The 2026 set has already been inspected and is no longer an untouched holdout for a new parameter search.
2. Predeclare a small, interpretable feature set and primary horizon; report the full grid and multiplicity-aware uncertainty, not only the best cell.
3. No alert, live use, or claim of universe-level precision/recall/PR-AUC/false-alert rate from this matched sample.
4. Any promising result requires a genuinely future prospective holdout (e.g. 2027 coin-days) with continuous coverage and a frozen alert rule before confirmation.
5. Do not change MEAFLOW72 or its main branch.

## Data/cost gate

The new band features require raw aggTrades; PUMP-08 retained only compact features and deleted raw ZIPs. The previously observed exact-window compressed aggTrades size was about 3.142 GB, but a fresh extraction/download would be another run and may differ. **Do not launch or download until the user explicitly approves a new data budget and run.** First inspect whether a smaller exact window or lower-cost public dataset can answer the frozen question without compromising feature definition.

## Literature and source notes

- Informed trading and cryptocurrencies, tick-by-tick evidence: reports stealth trading via medium/small trade sizes (Finance Research Letters, 2024), https://doi.org/10.1016/j.frl.2023.104909
- Understanding temporal dynamics of jumps in cryptocurrency markets (Digital Finance, 2024): documents jump clustering and intraday timing, https://doi.org/10.1007/s42521-024-00116-1
- Binance USDⓈ-M aggTrades documentation: same-price, same-taking-side trades within 100 ms are aggregated; RPI orders are not separately tagged, https://developers.binance.info/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data

## Current decision

**PUMP-09 is a proposed exploratory study, not a test result.** No code, extraction, or test has been started by this plan.