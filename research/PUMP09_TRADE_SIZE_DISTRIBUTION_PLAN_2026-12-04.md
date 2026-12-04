# PUMP-09 — Derivatives positioning, cross-market discovery and event propagation

Date: 2026-12-04  
Branch: `research/pump07-early-accumulation`  
Status: **RESEARCH DESIGN — no new data downloaded and no test run**  
Main strategy: **MEAFLOW72 untouched**

## 1. Research objective

Build a defensible early-warning research program for large upward moves in Binance USD-M Futures symbols. The goal is not to find the best-looking parameter on known events. The goal is to determine whether public, point-in-time market data contains a repeatable signal before an event, beyond simple activity/volatility baselines, and whether it can operate with tolerable false alerts per coin-day.

Keep two distinct prediction tasks:
- **Near-event:** 15, 30 and 60 minutes before the first target threshold crossing.
- **Early accumulation:** 6, 12, 24 and 48 hours before the first target threshold crossing.

A feature useful at 15–60 minutes must not be described as a 6–48h accumulation signal.

## 2. Audit of prior experiments — hard exclusions

Do not repeat or rename:
- PUMP-01 watch rule (failed against matched controls).
- OBI, OFI, OBI+OFI agreement, simple taker imbalance and whale buy/sell imbalance.
- Fixed $100k whale buckets/shares.
- Maker absorption, maker trade-through, trade-based absorption proxies.
- PUMP-03/05/06 trading simulations.
- PUMP-07 P99 / directional-flow branches with weak results.
- PUMP-08 single P95-tail notional-share hypothesis (formal FAIL).
- A PUMP-08 threshold sweep on the same already-inspected 2026 sample.

PUMP-07's written plan mentioned spot/futures confirmation and OI/funding as possible sources, but the completed PUMP-07 pilots did not validate historical OI/funding as predictors. These are candidates only after archive QA, not proven signals.

## 3. New finding: richer public historical data exists

The previous PUMP-09 draft over-focused on aggTrades. Binance Vision's USD-M Futures archive catalog includes:
- `metrics` daily archives: 5-minute open interest and long/short statistics (verify exact fields and coverage from actual files).
- `fundingRate` monthly archives.
- `markPriceKlines`, `indexPriceKlines`, `premiumIndexKlines`.
- `aggTrades`, `trades`, and standard klines.
- `bookTicker` and `bookDepth` archives may exist for some periods, but coverage/continuity must be audited.

Official data catalog and documentation:
- https://github.com/binance/binance-public-data
- https://developers.binance.info/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data

Important limitations:
- REST historical OI statistics expose only the latest month; use verified Vision archives for historical analysis, never present-day API values backfilled into the past.
- Binance aggTrades aggregate same-price/same-taking-side fills within about 100 ms; they do not identify unique traders. RPI trades are aggregated without a special tag.
- Binance's public archive terms must be checked and respected; assume research/non-commercial use only unless terms explicitly permit otherwise.
- Historical liquidation snapshot archives are not assumed available. Do not infer actual liquidations from price/volume and call them liquidation records.
- Order-book imbalance/depth is excluded from the primary candidate set because OBI/OFI family tests were already negative. Book data may be used only for a separately justified diagnostic, not as a renamed OBI test.

## 4. Research hypotheses, ranked by distinctness and feasibility

### H1 — Position build-up versus price response (primary candidate)
Question: Does open interest rise unusually while price remains relatively compressed, and does that state precede an upward expansion?

Candidate inputs, each normalized to the symbol's own trailing history:
- OI percentage change over 15m/1h/4h/12h/24h.
- OI notional-value change and contract-quantity change separately, to distinguish new contracts from price-driven USD-value changes.
- Price return and realized volatility over the same windows.
- OI change per unit of absolute return / realized volatility (a positioning-build-up diagnostic, not proof of long accumulation).
- Interaction with premium-index and funding state.

Interpretation guardrail: OI is the sum of outstanding contracts; every contract has both a long and a short. Rising OI alone does **not** reveal whether net bullish money entered. It must not be labelled “whale long entry”.

### H2 — Funding, premium and crowding state
Question: Does an unusual funding/premium state, or a rapid change in it, distinguish sustainable pre-event positioning from crowded conditions that are vulnerable to squeeze/reversal?

Candidate inputs:
- Funding level, change, trailing percentile and distance from symbol-specific historical median.
- Premium-index close/return/dispersion and mark-vs-index basis.
- Funding interval and cap/floor changes must be read from contemporaneous metadata where relevant.
- Interactions with H1 OI changes; no standalone assumption that positive funding is bullish.

### H3 — Futures/spot price discovery and cross-coin propagation
Question: Does the futures market or a leading liquid coin move first, followed by delayed repricing in a target altcoin?

Candidate inputs:
- Lagged BTC/ETH returns and volatility shocks at 1m/5m/15m/1h, calculated strictly before each target timestamp.
- Target coin residual return after removing contemporaneous/lagged BTC and broad-market movement.
- Spot-vs-perpetual lead/lag and basis changes, where both markets have complete timestamp coverage.
- Cross-sectional propagation features: fraction of liquid universe already moving, breadth and dispersion.
- Use asynchronous-event methods or carefully lagged bars; do not infer millisecond causality from 1m candles.

Literature reports cross-cryptocurrency return predictability and spillovers, and spot/perpetual price leadership varies by sampling frequency and market conditions. This justifies testing, not assuming, a stable leader.

### H4 — Trade-size distribution and event intensity (secondary diagnostic)
Question: Does the rate/composition of medium and small trades change before events, rather than relying on one extreme-tail share?

Candidate inputs:
- Per-symbol trade-size quantile bands derived from prior 30 completed UTC days only.
- Count rate and quote-notional rate by band; compare with trailing baseline.
- Burstiness / inter-arrival-time dispersion as a descriptive event-intensity feature.
- Do not call aggTrades individual investors or whale identities.
- PUMP-08 P95 feature remains failed; PUMP-07 P99 and simple flow findings remain weak. H4 is lower priority and must not be used to rescue the failed P95 result.

### H5 — Jump clustering
Use completed 1m returns to measure jump arrival clustering/acceleration and cross-asset co-jump breadth. Keep this separate from trade-size features. Do not treat a jump that occurs inside the target event window as an early warning; only observations ending before the forecast timestamp are allowed.

## 5. Data design and cost control

### Stage 0 — zero-download archive inventory (required first)
- Freeze a candidate universe using point-in-time exchange listings, not today's surviving symbols alone.
- Start with a stratified feasibility sample: liquid majors, mid-liquidity alts, and high-volatility/newer listings; preserve event/control timestamps selected independently of candidate features.
- HEAD/checksum audit exact required daily/monthly archive paths for metrics, fundingRate, mark/index/premium klines, spot/futures klines, and only then selected aggTrades.
- Record per-file availability, byte size, date coverage, schema, timestamp unit, checksum, and missingness.
- Check whether metrics columns are stable across schema versions. Do not assume field names or units from third-party mirrors.
- Produce a total byte estimate and GitHub Actions runtime estimate before any download.
- No download or extraction is authorized by this plan.

### Stage 1 — low-cost broad panel
Use 1m/5m klines plus metrics/funding/mark/index/premium archives where available. Build a continuous symbol-time panel to evaluate H1–H3. The panel must include non-event coin-days, not only hand-picked event windows.

### Stage 2 — selective trade-level study
Only if Stage 1 yields a predeclared incremental effect, add aggTrades for a smaller frozen subset to study H4/H5. Avoid repeating the 3.142 GB PUMP-08 download unless the byte audit shows it is necessary and user approves it.

### Retention
- Raw ZIPs ephemeral by default; verify SHA-256 then delete after extraction.
- Keep compact feature tables, manifests, QA, source checksums, reports and code.
- Do not upload another large raw-data artifact unless separately justified and approved.

## 6. Labels, timing and leakage controls

Use mechanical labels, never curated examples alone:
- Primary upward target: first future crossing of +20% within 24h, with +50% within 24h and +20% within 48h as separately reported secondary targets.
- Also report downside / negative-control outcomes and market-adjusted excess-return labels, so broad BTC rallies are not misclassified as coin-specific discovery.
- Define event timestamp as the first threshold crossing, not the later local maximum.
- Anchor feature windows strictly before the event timestamp at fixed 15m/30m/60m/6h/12h/24h/48h offsets.
- Use point-in-time listing status and delisted symbols where archives exist; report coverage exclusions.
- Purge overlapping event and control windows; prevent the same pump episode from creating multiple independent positives.
- Match controls by symbol, calendar/regime, liquidity and volatility without looking at candidate features.
- Fit all normalizers, quantile thresholds, feature selection and model parameters on past training data only.
- Include realistic publication delay: monthly funding files and daily metrics must only be used after they would actually have been available in live operation. Do not pretend a daily file was available before its publication.
- Timestamp alignment: explicitly normalize UTC, milliseconds vs microseconds, candle close times and funding settlement times.
- Prevent target leakage from event-window returns, future high/low, post-event trade counts or post-event OI.

## 7. Validation protocol

The 2025/2026 PUMP-08 matched anchors are already inspected. They may be used only for exploratory diagnostics, not as an untouched confirmation set for parameter selection.

Required validation:
1. Development period: earlier chronological data; model and feature definitions frozen before validation.
2. Historical diagnostics: use 2025/2026 only with explicit exploratory label where prior results have been seen.
3. Confirmatory test: prospective, continuously collected coin-day panel after the rule is frozen (target 2027 or later, depending on actual coverage). No tuning during this period.
4. Report event-level precision, recall, PR-AUC, false alerts per coin-day, lead-time distribution, calibration, and coverage. Also report performance by liquidity tier, listing age, market regime and symbol.
5. Compare against prevalence, volume-only, volatility-only, return-momentum, BTC/ETH market factor and simple OI-change baselines.
6. Use walk-forward evaluation, purging/embargo for overlapping labels, clustered uncertainty by symbol and time, and multiplicity correction across horizons/features.
7. Ablation: market-only; positioning-only; funding/premium-only; cross-asset-only; combined. The combined model must beat simple baselines OOS.
8. Require stability across more than one market regime and more than one liquidity tier. A high PR-AUC on a selected matched sample is not enough.
9. Freeze alert threshold using a practical false-alert budget. No universe-level alert metrics unless the dataset covers the full eligible universe continuously.

## 8. Model strategy

Do not start with a large black-box model. First test predeclared univariate and interaction features with paired event/control summaries and simple regularized logistic / gradient-boosted baselines. Keep all transformations causal. Report confidence intervals and calibration, not only feature importance. Any feature-selection procedure belongs inside each training fold.

## 9. Decision gates

- **Gate A — Data validity:** complete and point-in-time-correct archive coverage; schemas and checksums pass.
- **Gate B — Incremental information:** H1/H2/H3 must improve over volume, volatility, momentum and market-factor baselines in chronological validation.
- **Gate C — Alert utility:** false alerts per coin-day and lead-time must be practically useful; performance must persist by regime/liquidity tier.
- **Gate D — Prospective confirmation:** frozen rule passes a future continuous holdout.
- Failure at any gate means reject that hypothesis; do not rename it and rerun the same evidence.

No strategy promotion, no live alerting, and no change to MEAFLOW72 from exploratory findings.

## 10. Literature and source notes

- Cryptocurrency microstructure systematic review (2024): https://doi.org/10.1007/s10479-023-05627-5
- Tick-by-tick evidence that informed trading can appear in medium/small trade sizes (Finance Research Letters, 2024): https://doi.org/10.1016/j.frl.2023.104909
- Jump clustering in cryptocurrency tick data (Digital Finance, 2024): https://doi.org/10.1007/s42521-024-00116-1
- Cross-cryptocurrency return predictability (Journal of Economic Dynamics and Control, 2024): https://doi.org/10.1016/j.jedc.2024.104863
- Spot/futures price discovery varies with sampling frequency and market conditions: https://doi.org/10.1002/fut.22560
- Binance official public data catalog: https://github.com/binance/binance-public-data
- Binance USD-M Futures market data docs: https://developers.binance.info/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data

## Current decision

**PUMP-09 remains a research design; no prediction test has run.** The first zero-download Stage 0 HEAD inventory completed and a spot-monthly fallback audit has been added:
- Script: `research/pump09_stage0_archive_inventory.py`
- Workflow: `.github/workflows/pump09-stage0-inventory.yml`
- Feasibility sample: first pre-registered symbol in each of four PUMP-08 coverage strata (4 symbols, 16 event/control anchors). This is metadata feasibility only; it is not a new predictive sample or OOS validation.
- Planned metadata checks: daily metrics ZIP + CHECKSUM over 33 dates per anchor; 1m futures/spot/mark/index/premium klines over the 48h lookback calendar dates; fundingRate monthly ZIP + CHECKSUM for current and prior month. HEAD fields include status, content length, Last-Modified and ETag.
- The script explicitly never downloads market ZIPs. It also labels schema as unverified because schema inspection requires reading ZIP members.
- First Stage 0 run: workflow run `47242662990`, artifact `15792465116` (45,300-byte ZIP; SHA-256 `eac11075db3f194738205f11486c06f8cdbd5beded0d686b8cd1f8aab954b6f3`). The JSON report was downloaded and parsed.
- First inventory result: 724 unique archive/CHECKSUM pairs; 709 pairs HTTP 200/200; 15 pairs HTTP 404/404; zero market ZIP downloads. Known compressed size across existing archives: 12,170,682 bytes (~12.17 MB).
- By type: metrics 461/461; futures klines 48/48; markPriceKlines 48/48; indexPriceKlines 48/48; premiumIndexKlines 48/48; fundingRate 23/23; spot daily klines 33/48.
- All 15 missing pairs are spot daily archives: FUSDT (2025-10-08 to 2025-10-10) and ZEREBROUSDT (2025-06-07 to 2025-06-09, 2025-06-20 to 2025-06-22, 2026-07-17 to 2026-07-19, 2026-09-02 to 2026-09-04). This is not yet proof that spot data is absent; monthly spot archive fallback must be checked.
- Follow-up HEAD-only monthly spot audit completed: run `47243144996`, artifact `15793415151` (46,067-byte ZIP; artifact SHA-256 `859e30f222d8491510c3e84dd468e05a79bd9661285ed53219dcb7cbfd4ca961`). Across the combined inventory there are 737 archive/CHECKSUM pairs; 734 are HTTP 200/200 and 3 are HTTP 404/404. The monthly spot fallback checks 13 symbol-month pairs: 10/13 exist (10,122,632 compressed bytes), while ZEREBROUSDT monthly spot archives are absent for 2025-06, 2026-07 and 2026-09. FUSDT 2025-10 monthly archive is present, so its three missing daily files may be covered by the monthly archive. The 12 missing ZEREBRO daily files in those three months have no matching monthly archive in this metadata audit. This is archive availability only; no ZIP members were read, so exact candle recovery/completeness is unverified.
- Schema remains unverified: HEAD metadata does not reveal CSV columns, timestamp units or measurement semantics. No ZIP was downloaded or opened.
- Official Binance public-data README checked without downloading market files (source: https://github.com/binance/binance-public-data/blob/master/README.md). It explicitly states Spot timestamps from 2025-01-01 onward are in microseconds, while its USD-M Futures kline example uses milliseconds. Therefore any spot/futures join must use source-specific timestamp normalization and tests; do not infer units from the date or numeric magnitude alone. The README states daily archives appear the next day and monthly archives on the first Monday.
- The official README sample does not document the historical USD-M `metrics` archive schema, column units, measurement-window labels or exact publication availability. Those remain unresolved; no field-level OI/long-short feature is approved until actual file contents and temporal semantics are inspected.

- First run `47242662990` briefly showed an API `in_progress` status after its artifact appeared; the follow-up run `47243144996` finished `completed / success` and its artifact was retrieved. Treat the first status discrepancy as a transient Actions status anomaly, not an inventory failure.

- Code commits: script `6bc59de8eaeedd9922db973aa53daf1f09367638`; workflow `87da8a5808e93e339582c870cddf4fbc9e6d8024`.
- The initial implementation's run/artifact had not been confirmed at the time of that earlier historical log entry; this is superseded by the completed runs and results above.
- Binance's README says daily archives become available the next day and monthly archives on the first Monday. Public issue #491 reports a 5-minute metrics timestamp/measurement convention change from 2026-06-25; issues #509 and #513 ask for unresolved historical unit, timestamp, population and availability definitions. These are data-quality blockers, not confirmed Binance corrections. Historical archive timestamps must not be treated as proof of real-time availability.
- **No market ZIP was downloaded.** Any extraction remains subject to separate user approval. MEAFLOW72 remains untouched.


## 11. Coverage-based execution adjustment (2026-12-04)

The user confirmed that the research may proceed even if some coins have incomplete data. Replace the all-coins-complete requirement with **feature-specific coverage cohorts**:

- Do not discard the entire panel because a small number of symbols or Spot dates are missing.
- For each candidate feature, build the eligible symbol-time rows only where that feature's required sources are present and valid. Example: Futures-only feature cohort may use complete Futures data; Spot/Futures basis cohort requires both Spot and Futures.
- Keep a missingness/coverage manifest by symbol, date, source and feature. Missing data is null/excluded, never silently zero-filled.
- Report event/control counts and continuous coin-days after exclusions; compare excluded vs included symbols for survivorship/liquidity bias.
- Use a broad available-data cohort for exploratory tests, but do not call it a full-universe confirmatory result. Confirmatory claims require predeclared minimum coverage and point-in-time availability.
- The currently inventoried 4-symbol/16-anchor sample remains **metadata feasibility only**; it is not sufficient by itself to establish a general pump predictor. Existing PUMP-08 anchors are inspected and cannot be treated as untouched OOS.
- Next low-cost action: reuse already-present project/repository data and produce a coverage manifest before requesting any additional archive bytes. No download/extraction is authorized by this adjustment.
- Metrics-based H1/H2 still has the timestamp/schema/availability blocker. Kline-only H3/H5 exploratory work may proceed only if an already-existing local dataset covers the required intervals and its timestamps are validated; do not fetch missing data without explicit approval.
