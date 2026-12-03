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


## Repository data and prior-work audit (2026-12-03)

The proposed standalone PUMP-07 downloader was removed because the repository already contains a broader Binance public-data pipeline. Do not create another downloader or re-fetch data blindly.

### Persistent data inventory verified
- The default `main` tree contains `ETHUSDT_5m.csv` (~23.8 MB), but this is 5-minute ETH data and is not the full BTC/ETH/SOL aggTrades event dataset required for pump detection.
- The `research/binance-data-pipeline` branch contains `research/binance_public_pipeline.py`, `research/binance_bookdepth_pipeline.py`, existing order-flow/book-depth diagnostic scripts and compact JSON reports.
- Its workflow downloads monthly USD-M 1m klines + aggTrades and daily bookDepth, validates SHA-256, builds per-minute aggressive buy/sell and fixed-notional large-trade features, runs order-flow and book-depth diagnostics, then deliberately deletes raw and processed market files from the ephemeral runner. Only compact reports are committed.
- The pipeline README explicitly documents the workflow as acquisition + QA and artifact output. The observed push-triggered run associated with the pipeline commit failed in the NEXUS-01 job and skipped acquisition; no artifact was attached to that run. Thus the repository has code and compact derived reports, but this audit did not verify a persistent raw aggTrades cache or a retained full pipeline artifact.

### Prior-work overlap: do not repeat
- `research/orderflow_diagnostic.py` already evaluates aggressive taker quote imbalance, large-trade ("whale") buy/sell imbalance, whale buy/sell share and OFI/whale agreement at 5/15/60-minute horizons, including continuation and contrarian variants and multiple costs/leverage sensitivities.
- The absorption-maker OOS branch already evaluates order-flow / whale imbalance and maker absorption variants; its results were negative after modeled costs.
- EXP-016 already tests multi-minute (5/15/60m) signed taker quote flow with weak price response, using 2024-05/06 calibration and 2024-09/10 OOS. It is a flow/price-impact absorption proxy, not true L2 absorption. Its checked-in report currently has empty per-symbol results, so it is not a completed result to cite.
- EXP-015 / EXP-018 / EXP-021 explored actual-order/L2 data source probes and replay/source QA. Do not present order-book depth, whale flow or generic absorption as new discoveries.
- PUMP-02 already downloaded and audited 911 USDT symbols / 17,037 monthly 1h archive objects. Its corrected output was retained as a GitHub Actions artifact (ID 15701271584; SHA-256 259e4438b4dd3522091d2af8a6c5e03ac4a75ab2016ea59c56a6fc81a45a548d). That is event/control output, not raw aggTrades. PUMP-02 OOS results rejected the old PUMP-01 watch rule.

### PUMP-07 permissible novelty
Only proceed with a new event-level question not answered by the above:
- Does the *time-persistent, symbol-normalized tail of individual aggTrade notional sizes* (e.g. rolling per-symbol 95th/99th percentile exceedance frequency and concentration) predict PUMP-02's independently defined +20/+50/+100% events at 6–48h lead times?
- This must be measured against PUMP-02 matched controls and simple volume/return baselines, with event-level splits and false alerts per coin-day.
- Do not merely reuse the existing fixed $100k whale bucket, minute-level whale buy/sell share, taker imbalance, or 5/15/60m absorption proxy.
- Reuse existing pipeline code and verified archives/artifacts wherever they still exist. Before any new download, inspect Actions artifacts and cache availability. If raw aggTrades are no longer retained, download only the missing date/symbol partitions, not the whole dataset.

### Updated next step
First inspect available Actions artifacts/caches for the existing Binance pipeline and PUMP-02 runs. Then identify exact missing aggTrades months and symbols. Only after that, extend the existing pipeline with a new per-symbol rolling size-tail persistence feature and event/control evaluation. No new download script is needed.


## Actions artifact and pipeline retention audit (2026-12-03, verified)

### PUMP-02 labels recovered
- Downloaded Actions artifact `pump02-event-controls` (artifact ID `15701271584`, run `47056813203`).
- ZIP SHA-256 verified locally: `259e4438b4dd3522091d2af8a6c5e03ac4a75ab2016ea59c56a6fc81a45a548d` (matches GitHub artifact digest).
- Extracted JSON contains 33,108 event rows and 59,688 matched-control rows; 911 symbols were audited, 17,037 monthly 1h files, zero failed monthly files. Period: 2024-01 through 2026-10.
- Event/control rows are reusable labels, not raw trades. Event rows carry `symbol`, `h`, `th`, `ts`; controls carry the matched control timestamp in `ts` and event anchor in `event_ts`.
- This artifact is the existing source of PUMP-02 labels; do not regenerate PUMP-02 or redownload its 1h universe merely to recreate labels.

### Binance pipeline retention verified
- Existing `research-results/qa_report.json` proves a successful Binance public-data acquisition/QA pass for BTCUSDT, ETHUSDT and SOLUSDT, 2024-05 and 2024-06. The six aggTrade monthly archives contained approximately 17.2m–40.7m rows each and passed SHA-256 validation.
- These monthly archives and minute feature files are not retained in the repository. The workflow explicitly deletes `research-output` after copying compact JSON reports. The current branch therefore contains QA/diagnostic reports, not a reusable raw aggTrades cache.
- The observed push run `46946124025` was the `[run-nexus01]` path: acquisition was skipped and the NEXUS-01 job failed. It is not evidence that the Binance acquisition job itself failed.
- The current `binance_public_pipeline.py` parses each individual aggTrade (price and quantity are available), but only accumulates minute-level buy/sell totals and fixed-`$100,000` whale totals. Individual trade-notional observations are discarded after aggregation. The new size-tail feature must therefore be computed inside this existing streaming parser, before the individual rows are lost; do not add a second downloader.

### Sample sufficiency warning
- The existing 2024-05/06 BTC/ETH/SOL QA period is not a sufficient PUMP-07 evaluation sample by itself. In the recovered PUMP-02 labels, that period contains no BTC events and only two ETH plus two SOL events. It can validate parser mechanics, but cannot establish predictive performance.
- Across all PUMP-02 event rows, there are 787 symbols; adding the preceding month needed for a 48h lookback creates a large symbol-month acquisition footprint. Do not silently restrict to a few high-event coins and then claim universe-wide generalization.
- A pilot should first be a parser/feature QA sample. Predictive evaluation should use a predeclared, stratified symbol/event sample with its matched controls, chronological holdout and explicit coverage accounting. The event and control windows must both be included when determining required symbol-month partitions.

### Next implementation constraints
- Extend the existing pipeline only: retain per-minute counts/notional shares of individual trades exceeding *past-only, symbol-specific* size thresholds (candidate rolling p95/p99), plus sustained-window persistence/burstiness summaries. Fixed $100k buckets remain legacy comparison only.
- Avoid future leakage: thresholds at time t may use only earlier trades; warm-up periods must be marked unavailable, not filled from future data. Use a bounded-memory rolling quantile approximation or a documented histogram with a measured quantile error.
- Keep raw ZIPs ephemeral. Persist only compact per-event/per-control feature windows and QA summaries needed for the evaluation; record archive checksums, symbol/month coverage and missing intervals.
- No PUMP-07 predictive result exists yet. The artifact recovery and code audit are preparation, not a strategy test.


## PUMP-07 feature implementation v1 (2026-12-03)

- Added the existing Binance Vision downloader/parser as a PUMP-07 branch-local copy at `research/binance_public_pipeline.py`; the `research/binance-data-pipeline` branch and MEAFLOW72 main were not changed.
- The parser now retains per-minute individual-trade size-tail features before aggregation:
  - p95 and p99 threshold-exceeding trade counts and quote notionals;
  - aggressive-buy and aggressive-sell notional components for both thresholds;
  - a per-minute warm-up/ready flag.
- Thresholds are frozen per UTC day and computed from exactly the preceding 30 completed UTC days. The first 31 calendar days from the first observed date are warm-up only, ensuring the threshold window is composed of 30 completed days after a possible partial listing day.
- Quantiles use a 512-bin logarithmic histogram spanning 0.01 to 1e9 USDT. The reported maximum bin width is approximately 5.1%; these are approximate quantiles, not exact order statistics. Histogram state is bounded (30 x 512 bins) and carried across adjacent monthly archive files for each symbol.
- Fixed empty-minute output rows to use an 18-field default, and documented the warm-up and approximation limitations in the QA report.
- Commit sequence: `0e3ed523` initial feature; `b8dc6dca` empty-minute/default and limitation fix; `57b70f0b` quantile rank and full-day warm-up; `f42e1b1e` exact 30-day trailing window correction.
- Static GitHub read-back verified p95/p99 columns, state carried across months, and the updated parser call. **No live archive run or predictive test has been executed yet.** Before using this feature for event/control analysis, run parser-level synthetic tests and a small archive QA run; inspect warm-up day counts, threshold stability and per-minute row alignment.


## Parser QA correction and synthetic test result (2026-12-03)

- Code review found that the rolling histogram previously appended only dates containing at least one trade. A no-trade UTC date could therefore be omitted, causing the nominal 30-day window to span more than 30 calendar days and potentially retain stale observations across a data gap.
- Corrected `finish_day` to materialize missing UTC dates as zero-count histograms before trimming to the 30-calendar-day window. This preserves calendar-time semantics; missing dates contribute no trades rather than disappearing from the lookback.
- Added `research/test_pump07_size_tail.py` with synthetic tests for (a) a missing UTC day and 30-day readiness, (b) state continuity across adjacent monthly archive files, and (c) 18-field flow-vector and aggressive-side parsing.
- Added isolated workflow `.github/workflows/pump07-parser-tests.yml`; it runs only parser compilation and synthetic tests on the PUMP-07 branch. It does not download market data or touch other branches.
- GitHub Actions run **47155783524** completed with conclusion **success** on 2026-12-03. Both the compile step and all three synthetic unit tests passed.
- This is parser/unit-test QA only. No live Binance archive was downloaded in this run, and no PUMP-07 event/control predictive backtest or profitability result exists yet.

- A separate archive-QA workflow was added to run the existing parser against the already audited BTCUSDT May–June 2024 sample (one symbol, two months). It uploads only `qa_report.json` as a short-retention artifact and deletes raw/processed market files from the runner. Workflow run ID: `47155940483`; status at plan update: running. This sample is for ingestion/parser QA only; it is explicitly not the predictive event sample.
- The aggressive-side fixture was strengthened to include both `buyer_is_maker=false` and `true` trades in the same minute and assert separate buy/sell quantities and counts. The first attempt had a test-fixture syntax error and failed at compilation; the fixture was corrected. The latest unit-test run **47156267863** passed compilation and all three tests. This is the authoritative parser-unit-test status.


## Raw-data retention policy update (2026-12-03)

- User requested that raw market data not be deleted while PUMP-07 experiments are in progress.
- Updated `.github/workflows/pump07-binance-qa.yml`: the next archive-QA run uploads the complete `research-output/` directory as artifact `pump07-binance-raw-and-features`, including original Binance ZIP archives, checksum files, compressed minute feature files, and `qa_report.json`. Artifact retention is 90 days; compression level 0 avoids recompressing ZIP/GZIP files.
- Removed the unconditional `rm -rf research-output` cleanup step. Raw files remain available in the artifact for download and repeatable tests. No raw archive is committed into the Git repository.
- Important: archive-QA run `47155940483` was already running with the old workflow definition when this change was made. Its checked-out job still has the old cleanup step, so this edit cannot retroactively change that in-progress runner. The updated workflow is triggered by the workflow-file commit and will run with retention enabled. Verify the new run and artifact before treating the sample as preserved.
- No strategy profitability claim or event-prediction result is implied by this data-retention change.
