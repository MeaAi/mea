# PUMP-07 — Early Accumulation Research Plan

Status: SPECIFICATION ONLY — no PUMP-07 backtest has been run yet.
Branch: research/pump07-early-accumulation
Base: research/absorption-maker-oos-v1
Isolation: MEAFLOW72 and its main branch are untouched.

## Research objective

Develop a two-horizon early-warning system for large upside events:
- Near-event warning: 15–60 minutes before the event.
- Early accumulation warning: 6, 12, 24 and 48 hours before the event.

Do not claim 48-hour predictive ability from literature that only evaluates 60-minute warning.

## Prior work exclusions

Do not rerun as novel:
- Basic OBI / OFI directional signals.
- Simple OBI+OFI agreement.
- Existing whale-imbalance continuation signal.
- Existing maker absorption / maker trade-through strategy.
These were tested in absorption-maker-oos-v1 and had negative or near-zero out-of-sample results after modeled costs.

## Literature lead

Fantazzini & Xiao (2023), "Detecting Pump-and-Dumps with Crypto-Assets: Dealing with Imbalanced Datasets and Insiders’ Anticipated Purchases", Econometrics 11(3), 22.
They report 351 pump signals relative to Binance in 2021–2022 and find a Random Forest approach with 30-second chunks, 1-hour rolling regressors and a 60-minute pre-announcement label among their strongest configurations. This is a methodological benchmark, not evidence of 6–48h prediction.

## Data plan

Use Binance Public Data archives for historical USD-M Futures aggTrades (and spot aggTrades as a separate feature source where symbol coverage permits). Verify every downloaded archive with its CHECKSUM file.
USD-M futures aggTrades fields: aggregate trade ID, price, quantity, first trade ID, last trade ID, timestamp, buyer-is-maker.
Interpretation:
- buyer-is-maker = false: buyer is taker (aggressive buy).
- buyer-is-maker = true: seller is taker (aggressive sell).
Compute quote notional as price * quantity.
Use archive data rather than relying on the REST aggTrades endpoint for multi-year backfills; the REST endpoint has a short query lookback.

Historical OI / funding / book depth must only be used when a verified archive exists for that symbol and date. Missing history must remain missing, never be backfilled with present-day values.

## Candidate features — genuinely distinct from the rejected OBI/OFI tests

1. Large-trade size tail:
   - rolling 95th/99th percentile of quote notional;
   - large aggressive-buy notional / total notional;
   - large aggressive-sell notional / total notional;
   - buy-vs-sell large-trade imbalance.
2. Persistence:
   - count and duration of windows with positive large-trade imbalance;
   - fraction of the last 6/12/24h windows with persistent large-buyer dominance;
   - burstiness vs sustained accumulation.
3. Price impact efficiency:
   - aggressive-buy notional per unit of positive return;
   - large-buy activity while 1h/6h price remains range-bound;
   - downside resilience after aggressive sell bursts (trade-based proxy only; do not call it order-book absorption).
4. Cross-market confirmation:
   - spot vs futures aggressive-buy imbalance divergence;
   - futures premium/funding only where historical source is verified.
5. Activity regime:
   - trade count, quote volume and large-trade share normalized against the coin's own trailing history, not raw cross-coin thresholds.

## Event labels and leakage controls

- Preserve PUMP-02's event definitions and universe where available; document any exclusions.
- Build event timestamps from independently defined future price outcomes or independently timestamped pump announcements. Do not derive labels from the same feature windows.
- For each event, evaluate features at t-48h, t-24h, t-12h, t-6h, t-1h and t-15m.
- Use matched non-event control windows from the same symbol and comparable volatility/liquidity regimes.
- Purge overlapping event windows; split chronologically; fit normalization and thresholds only on training data.
- No random row split.
- Report event-level recall, precision, false alerts per coin-day, PR-AUC, lead-time distribution and coverage. Accuracy alone is invalid under severe class imbalance.
- Compare to simple baselines: prevalence, volume-only, return-only, and existing PUMP-01 signal.

## Acceptance gates

1. Data completeness and timestamp/side parsing pass.
2. No look-ahead leakage in feature generation or normalization.
3. Out-of-sample precision-recall and event recall exceed matched controls and simple baselines.
4. Report false alerts per coin-day and actual lead time; no cherry-picking one horizon.
5. 6–48h early-warning claims require independent OOS evidence at those horizons.
6. If the signal fails OOS, reject it and do not promote it to the main strategy.

## Next execution step

Run a small data-ingestion pilot on BTCUSDT, ETHUSDT and SOLUSDT USD-M Futures aggTrades for one complete month, verify checksums, confirm side parsing, and quantify file size / row count / event-window coverage before expanding to the PUMP-02 universe.

## Sources

- Binance Public Data repository: https://github.com/binance/binance-public-data
- Binance USD-M Futures market data docs: https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Compressed-Aggregate-Trades-List
- Fantazzini & Xiao (2023): https://www.mdpi.com/2225-1146/11/3/22
- SNN pump target prediction (2023): https://doi.org/10.1145/3588686


## Additional research lead: event-history / target-coin prediction

Hu et al., SIGMOD 2023, release a public Telegram P&D activity dataset covering 1,335 samples and 709 events (2019-01-01 to 2022-01-15), plus code and target-coin prediction features. Their reported HitRatio@3 is 0.361 for SNN and 0.445 for the SNN_s variant in the repository's current results table. These are top-k target-coin ranking metrics within their Telegram-organized pump setting, not general market pump precision, and must not be compared directly with PUMP-02's price-event recall.

Potential use:
- Treat public Telegram/event history as an independent candidate feature source, not as a replacement for market data.
- Test whether repeated group/coin behavior and channel-specific event sequences add predictive value over market-only features.
- Evaluate market-only, event-history-only, and combined models separately.
- Avoid using information posted at or after the pump announcement when claiming pre-announcement prediction.
- Check whether historical Telegram features are available at prediction time; do not use future group activity or future event labels.

Repository: https://github.com/Bayi-Hu/Pump-and-Dump-Detection-on-Cryptocurrency
Paper: https://doi.org/10.1145/3588686

This is a separate exploratory track. It may be useful for coordinated Telegram-style pumps, but generalization to organic market rallies and current Binance USD-M markets is unproven.

Pilot script added: `research/pump07_aggtrade_pilot.py`.

Run from the repository root:
```bash
python research/pump07_aggtrade_pilot.py --year 2024 --month 5 --symbols BTCUSDT ETHUSDT SOLUSDT --out data/pump07_pilot
```
The script downloads monthly USD-M Futures aggTrades ZIPs and CHECKSUM files, verifies SHA-256, validates the seven-field schema, computes aggressive buy/sell counts and quote notionals, and writes `pilot_manifest.json`. It is ingestion QA only, not a predictive backtest. Execution and downloaded-row counts remain pending.
