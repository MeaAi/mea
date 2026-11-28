# MEAFLOW72 Research Ledger

Last updated: 2026-11-28
Protected strategy base: `MEAFLOW-72` at `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`

## Operating rules
- Never modify the protected `MEAFLOW-72` strategy branch for experiments.
- Run all experiments on isolated research branches/copies.
- Every experiment must be preregistered in this ledger (hypothesis, data, timing, metrics, decision gates) before code execution; after execution append exact run/artifact IDs, results, limitations, and decision.
- Initial capital: 100 USDT; default leverage: 1x; baseline costs: 5 bp commission + 2 bp slippage per side unless an experiment explicitly specifies otherwise.
- Promotion gate: net return must increase AND hourly adverse-mark maximum drawdown must become less negative versus the matched baseline. If either condition fails, reject.
- Report test dates, data source, initial/final capital, net return, hourly adverse-mark max drawdown, rebalance/trade counts (label accurately), fees, slippage, liquidation status, and bull/bear/sideways breakdown where available.
- A signal-screen/regression experiment is NOT a portfolio backtest. Do not invent final equity or account drawdown for such tests.
- Do not repeat prior experiments without checking this ledger and repository history first.
- Preserve scripts, reports, useful data, and failed experiment records. Do not delete useful files just to reduce repository size.
- Only public/free data sources unless the user explicitly changes this constraint.

## Frozen strategy context
- MEAFLOW-72 rules are defined in the strategy branch; research summary: 7-day trailing funding score, weekly rebalance, 20% tails, BTC 30-day regime threshold +/-5%; bull both legs, bear short-only, sideways hold existing positions, unknown flat.
- Universe: BTC, ETH, BNB, XRP, ADA, DOGE, SOL, LINK, LTC, BCH, DOT, TRX, AVAX (13 symbols).
- Baseline accounting: 100 USDT, 1x; 5 bp commission + 2 bp slippage per side; hourly adverse-mark drawdown.
- Main branch SHA remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`. MEAFLOW-52 remains separately preserved.

## Completed experiments and current decisions

### EXP-038 — STH-SOPR (REJECT)
- Branch `research/exp038-sth-sopr`; run 46145537743; artifact 15263277954.
- Matched OOS 2025-09-09T04:00Z–2026-10-31T16:00Z; 100 USDT; 1x; 5bp fee + 2bp slippage per side.
- Baseline final 172.942810 USDT (+72.9428%), hourly adverse-mark DD -26.5454%.
- Variants: flat below 7d SOPR 1 -> 116.038297 (+16.0383%), same DD; half exposure -> 137.965532 (+37.9655%), same DD; freeze new positions -> 113.155573 (+13.1556%), same DD; wait 2d recovery -> 115.112158 (+15.1122%), same DD.
- Decision: reject all; neither improves both return and DD. Do not repeat STH-SOPR overlay.

### EXP-039 — Binance VWAP overlay (PROMISING, NOT PROMOTED)
- Branch `research/exp039-binance-vwap`.
- Full OOS 2025-10-23 06:24Z–2026-10-31 16:00Z. 155d VWAP short-only below reference.
- Baseline final 186.708376 USDT (+86.7084%), DD -22.9746%; candidate final 205.279758 (+105.2798%), DD -20.5861%.
- 84 rebalances; 8,944 hourly checks; no liquidation.
- VWAP is a Binance market-volume weighted price proxy, NOT actual on-chain holder cost basis.

### EXP-040 — VWAP robustness (REJECT / NOT ROBUST)
- Branch `research/exp040-vwap-robustness`; run 46147976996; artifact 15264148254.
- Full OOS result matched EXP039. Cost stress 5+2, 10+4, 15+6 bp fee+slippage per side: full period candidate beat baseline on both measures.
- Chronological blocks: first block failed (baseline +61.8047%, candidate +58.6641%, both DD -20.5861%); blocks 2/3 passed.
- Regime PnL attribution is not regime-specific account drawdown: baseline bull +24.739364, bear +63.214552, sideways -1.245540 USDT; candidate bull +41.041415, bear +65.217312, sideways -0.978968.
- Decision: do not promote; block robustness failed.

### EXP-041 — isolated regime VWAP attempt (INVALID / INCOMPLETE)
- Branch `research/exp041-regime-isolated-robustness`.
- Segmented independent regime blocks broke VWAP warmup and the 100 aligned funding-event guard. Do not repeat by merely lowering thresholds.

### EXP-042 — multi-period VWAP (REJECT / NOT ROBUST)
- Branch `research/exp042-multi-period-vwap`; run 46157998375; artifact 15268283261; commit 6cb0729a9af602bf010025ea5b1e745e6d0f3f82.
- 2023-07–2024-07: baseline final 165.946813 (+65.9468%), DD -27.3765%; VWAP variants final 161.298949 (+61.2989%), same DD.
- 2024-07–2025-07: baseline 101.655989 (+1.6560%), DD -45.6233%; 135d 98.545538 (-1.4545%), DD -45.5170%; 155d 101.487072 (+1.4871%), DD -45.5170%; 175d 97.717943 (-2.2821%), DD -46.2352%.
- 2025-07–2026-10: baseline 139.790161 (+39.7902%), DD -41.8225%; VWAP variants +52.95% to +53.69%, but DD unchanged.
- Latest 30% OOS: baseline 187.594152 (+87.5942%), DD -22.9746%; 135d 203.030798 (+103.0308%), DD -20.5861%; 155d 206.253641 (+106.2536%), DD -20.5861%; 175d 205.255750 (+105.2557%), DD -20.5861%.
- Decision: no promotion; VWAP advantage not robust across calendar periods.

### EXP-043 — spot/perpetual basis screen (REJECTED AT SCREEN GATES)
- Branch `research/exp043-basis-factor-screen`; preregistered script `research/exp043_basis_screen.py`.
- Binance Vision spot + USD-M futures 1h klines; Jan 2023–Oct 2026; 13 symbols; 1,400 paired daily dates, 1,395 cross-sections.
- Definition used: (perpetual close / spot close - 1) * 10,000 at completed UTC 23:00 candle.
- 1d mean IC +0.005704; median -0.005903; 95% 7-day block bootstrap CI [-0.010362,+0.022331].
- 5d mean IC +0.005295; CI [-0.020645,+0.035103].
- Long high-basis / short low-basis quintile gross daily proxy +0.013602%; after assumed 10bp round-trip cost -0.086398%; positive fraction 46.81%.
- Annual 1d IC: 2023 -0.004619; 2024 +0.004365; 2025 +0.007194; 2026 +0.018125. Regime 1d IC: bull -0.012665; sideways +0.021072; bear +0.020616.
- Decision: reject at preregistered gates (CI lower bound >0 failed; cost-adjusted spread positive failed). This was a signal screen, NOT a portfolio backtest; no final capital or account DD.
- Important limitation: EXP043 did NOT test basis incremental to existing funding score. It also used perp/spot premium sign, which is opposite the quarterly-futures basis convention in Chi et al. (2023). Do not compare directions without reconciling definitions.

### EXP-044 — cross-crypto lead-lag screen (DIAGNOSTIC ONLY)
- Branch `research/exp044-cross-crypto-leadlag`; prereg commit 3eee502727798bf8fc5a6a876e839a7c0b6b5123; corrected run 46167682895; artifact 15272273830.
- Jan 2023–Oct 2026; 13 symbols; 33,600 common hours; 598 archives SHA256 verified.
- OOS mean cross-sectional IC: 1h +0.01627195 (95% 24h block CI [+0.00876059,+0.02396250]); 4h +0.01658947 (CI [+0.00904420,+0.02383730]); 24h +0.00095802 (CI [-0.00603225,+0.00795479]).
- Regime IC positive for 1h/4h across bull/bear/sideways; 24h weak/mixed. Target correlations positive for 12/13 at 1h and 10/13 at 4h.
- Limitation: no funding-adjusted model and no portfolio simulation; do not integrate based on this diagnostic alone.

### EXP-045 — peer return incremental to funding (REJECT / NOT IDENTIFIABLE)
- Branch `research/exp045-leadlag-funding-incremental`; corrected run 46171072438; artifact 15273284997; code SHA 0ee8407dfbc678fb8942f8a6b69ae108d2d6b19b.
- Jan 2023–Oct 2026; 13 symbols; 33,552 common hourly timestamps; 1,196 archives verified.
- After correcting signal timing to t-1, incremental OOS R² M2 over M1 = 0 for 1h and 4h; 0/13 positive train-only peer slopes.
- Critical design limitation: peer-ex-target arithmetic mean after cross-sectional demeaning is algebraically collinear with own demeaned return (peer mean = - own demeaned return / 12). This does not disprove all cross-asset effects; it invalidates this feature under timestamp FE.
- No portfolio simulation; no final equity or account DD. Do not repeat this exact peer-mean design.

### EXP-046 — large-coin leader/follower diagnostic (REJECT)
- Branch `research/exp046-large-coin-leadership`; final corrected run 46176178879; artifact 15275856936; code commit 25aab78585f299aa5d26cea47aa3fa9cdebe5c85.
- 13-symbol universe; 33,552 common hours 2023-01-01–2026-10-31; 1,196 archives/checksums verified.
- Model: baseline own lag + trailing 7d funding; candidate standardized LASSO adds five fixed leader lags (BTC, ETH, BNB, XRP, LTC); 8 follower symbols; chronological 50/20/30 split.
- 1h incremental OOS R² +0.0006422; paired 24h block CI [-0.0001562,+0.0014583] crosses zero; candidate lower MSE for 5/8 followers.
- 4h incremental OOS R² -0.0017966; paired CI [-0.0031657,-0.0002245]; candidate lower MSE for 1/8.
- Regime 1h increment: bull +0.0004336, bear +0.0001790, sideways +0.0013486; 4h all negative.
- Decision: reject; pooled significance and cross-horizon robustness gates fail. No portfolio simulation, final equity, or account DD.

## Literature review — basis and perpetual futures (2026-11-28)
1. Chi, Sang, Tu & Wang (2023), “An empirical investigation on risk factors in cryptocurrency futures,” Journal of Futures Markets, DOI: 10.1002/fut.22425. Uses dated current-quarter futures (not perpetuals), 12 largest OKEx coins, Nov 2017–Mar 2021. Basis convention is (spot - futures)/futures. Tests 1/3/5/7-day lookbacks; 5-day lookback/1-day holding strongest in their setup; effect weakened for week/month holding periods. This is a hypothesis source, not direct validation for Binance perpetuals.
2. Cao, Zhai & Luo (2024), “Anatomy of cryptocurrency perpetual futures returns,” Journal of Futures Markets. Directly studies perpetual futures and cost-of-carry/basis-related predictors; abstract reports 134 predictors and basis + price-volume factors explaining 48 strategies. Abstract alone does not establish basis incremental to MEAFLOW's trailing funding score.
3. PERP3 / funding-anchored perpetual futures asset-pricing paper surfaced with Dec 2026 metadata, which is after this ledger date (2026-11-28); treat publication timing cautiously and do not rely on it as an established published result.
4. Binance official public data: Binance Vision provides spot and USD-M archives; USD-M API documents funding history, mark-price klines, index-price klines and premium index. Binance defines Price Index as weighted spot prices; mark price incorporates index, funding and order-book-related components. Binance announced a funding/mark calculation change effective 2025-09-18 08:01 UTC. This is a structural-break candidate to explicitly audit.
5. Source references from web review: Chi et al. full text/methodology (web refs `turn585544view0`, `turn593878view2`); Edinburgh official research page for 2024 perpetual paper (`turn585544view1`); Binance public data/API/FAQ/announcement refs `turn266020search4`, `turn266020search0`, `turn700212search1`, `turn700212search2`, `turn700212search4`, `turn700212search3`.

## EXP-047 — preregistered next experiment; NOT YET RUN**Title:** Does spot/perpetual basis add out-of-sample information beyond MEAFLOW-72's trailing 7-day funding score?

**Why this experiment is distinct:** EXP043 was only a univariate screen and did not condition on the existing funding score. EXP044–046 studied peer-return features, not basis. This experiment tests the unresolved incremental hypothesis, with basis convention and Binance structural break explicitly controlled.

**Hypothesis:** Point-in-time basis level and/or its 1/3/5/7-day changes may add incremental cross-sectional predictive information to the existing 7-day settled funding score for next 1-day and 7-day perpetual returns. Null: no stable incremental OOS improvement after controls and costs.

**Data:** Free official Binance Vision spot and USD-M hourly klines for the same 13-symbol frozen universe, Jan 2023–Oct 2026, checksums verified. Use only fully completed UTC hourly bars. Do not use mark-price spread as the primary basis because Binance mark incorporates funding and order-book components. Primary price: USD-M contract close vs spot close, clearly define premium = (perp/spot - 1)*10,000; secondary robustness uses inverse convention only as a sign transform, not an independently tuned feature. If official historical index-price archives are available, record as a separate robustness series, not silently substitute.

**Feature timing:** At each weekly MEAFLOW rebalance timestamp, features must use only data completed by that timestamp. Baseline model: existing trailing 7-day settled funding score (same definition as strategy). Candidate models: funding + basis level; funding + basis changes over 1/3/5/7d, tested as prespecified separate features; no broad hyperparameter search. Targets: next 1d and 7d cross-sectional perpetual returns. Use chronological train/validation/OOS; preserve a final untouched OOS. Explicitly report pre-2025-09-18 and post-2025-09-18 results due Binance formula change.

**Primary gates:** (1) incremental OOS R² > 0 with paired time-block bootstrap 95% CI lower bound >0 for at least one preregistered horizon; (2) sign/benefit not solely concentrated in one calendar year or one market regime; (3) candidate must improve net cross-sectional long/short proxy after conservative 10bp round-trip costs; (4) no leakage, sample alignment, survivorship or structural-break QA failure. If any critical gate fails, reject without parameter tuning.

**Second stage only if screen passes:** integrate the single passing feature into a copy of MEAFLOW-72, preserve weekly rebalance and all existing portfolio rules, then compare matched 100 USDT portfolios at 1x with 5bp fee + 2bp slippage per side. Report final capital, net return, hourly adverse-mark max DD, fees, slippage, rebalances, liquidation, and bull/bear/sideways attribution. Promotion still requires both higher net return AND lower DD.

**Expected limitations:** fixed-universe survivorship; daily studies in literature are not direct evidence for weekly portfolio; hourly Binance archive quality and symbol listing histories; basis can be mechanically related to funding; 2025-09-18 methodology change; signal screen does not create account-level equity/DD.

**Status:** Preregistered before implementation. Research branch created from protected SHA. Preregistration commit `0f0f33fdda3f63f9132bcc99857367b3c074c344`; analysis script commit `c07db05aad623469822d76184645e700f271782e`; workflow commit `0fe1ef850b33986baa362d008eee8f3d828d0fee`. First run `46178535457` (2026-11-28 18:56:32Z) failed after successfully downloading/checksum-verifying all 13 symbols' archives. Root cause: funding timestamps were stored in epoch-hour units, but the 7-day event-window comparison mistakenly multiplied the snapshot hour by milliseconds/hour, producing zero valid funding windows and zero complete cross-sections. This is an implementation bug, not a negative signal result. Fixed comparison to use hour units in commit `8fec4e7b510c6c0aa44cb1f2aa63f30720160a80`. Corrected run `46181004123` queued at 2026-11-28 19:24:22Z. No valid experiment result/artifact yet.

## Current status / handoff
- EXP038–046 records above; EXP039 VWAP looked promising in one window but EXP040/042 failed robustness, so it is not promoted.
- EXP043 rejected at univariate screen gates; EXP047 is the distinct funding-conditional follow-up.
- EXP047 is in implementation on `research/exp047-basis-funding-incremental`; first run failed due to an hour-vs-millisecond timestamp unit bug; corrected run 46181004123 queued. Do not restart EXP043 or repeat EXP045 peer-mean/EXP046 leader-LASSO.
- Protected MEAFLOW-72 branch remains at `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`; no experiment changes it.


## EXP-047 — corrected run completed; preliminary screen result (2026-11-28)
- Corrected GitHub Actions run `46181004123` completed successfully (job `141090289305`); artifact `15277337754`, SHA-256 `3eab5b29b84345e3e9059ce3ddb73731d6384ee7e84628a0b5667e5ef16a0af0`. Run URL: https://github.com/MeaAi/mea/actions/runs/46181004123
- Data window: 2023-01-19 through 2026-10-22; 13 frozen symbols; 197 complete weekly cross-sections; chronological split 98 train / 39 validation / 60 OOS.
- Preliminary OOS incremental MSE reduction (positive is better) for basis added to funding-only model:
  - Basis level: -0.000011258; 95% block CI [-0.000028686, +0.000006518].
  - 1d change: -0.000023716; CI [-0.000051079, +0.000004581].
  - 3d change: +0.000000991; CI [-0.000000596, +0.000002533].
  - 5d change: +0.000001539; CI [-0.000003992, +0.000007076].
  - 7d change: -0.000005145; CI [-0.000013923, +0.000002989].
- None of the 95% intervals has a lower bound above zero. Therefore the preregistered primary statistical gate fails; no basis variant qualifies for portfolio-stage integration. This is a preliminary screen conclusion, not a MEAFLOW portfolio result.
- Regime OOS counts: bull 17, bear 17, sideways 26. Structural-break OOS counts: pre-2025-09-18 only 3, post-change 57; the pre-change slice is too small for a meaningful robustness conclusion.
- Critical QA limitations found on code review after run: the script only checks that at least 12 funding records exist in a 7-day window and sums `row[2]`; it does not emit rate-range / interval / timestamp diagnostics to prove the funding archive schema and settled-event semantics. The script's weekly snapshots are epoch-hour multiples of 168 (Thursday UTC alignment), which has not yet been verified against MEAFLOW-72's actual weekly rebalance timestamp. The preregistered next-1d target, per-year/per-symbol reports, validation-based regularization selection and cost-adjusted high-minus-low portfolio proxy are not present in this run. Validation is unused. Consequently this artifact is not sufficient to claim the complete preregistered protocol passed QA; do not promote or run a portfolio simulation from it.
- Decision: no promotion; no portfolio final capital or max drawdown exists for EXP-047 because this is a panel signal screen only. Keep MEAFLOW-72 protected and unchanged. If continuing EXP-047, first correct/verify the funding schema and align weekly timestamps to the strategy, then decide whether a strictly preregistered QA rerun is justified; do not tune basis parameters to rescue the failed OOS gate.
- Corrected run status supersedes the earlier “queued” status above. Main strategy base SHA remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.


## EXP-048 — MEAFLOW-72 leverage/regime sweep preregistered (2026-11-28)
- User requested 1.5x, 2x and 3x tests on a copy only, across bull/bear/sideways, reporting final equity and max drawdown. No changes to the protected strategy.
- Exact parent: MEAFLOW-72 SHA `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`. Created isolated branch `research/exp048-meaflow72-leverage-regimes`.
- Read the frozen strategy document: positions are normally rebalanced every 7 days and also on regime changes. There is no fixed 8-day maximum hold. In sideways, the rule is to hold existing positions and neither open nor add; therefore a standalone sideways test starting flat would be invalid.
- Test design: continuous portfolio through regime transitions, retaining the exact policy (bull both legs, bear short-only, sideways hold existing, unknown flat). Report whole-run final equity and hourly adverse-mark max DD per leverage, plus bull/bear/sideways PnL/cost attribution. This is the faithful way to assess sideways behavior; attribution by regime is not presented as a fresh independent 100-USDT portfolio.
- Leverage values: matched 1x baseline, 1.5x, 2x, 3x. Capital 100 USDT. Costs 5bp fee + 2bp slippage per side. Free Binance Vision fundingRate + 1h markPriceKlines; 13-symbol universe; 2023-01 through 2026-10.
- Liquidation model inherits the existing conservative hourly adverse-OHLC simulator (static 0.5% MMR and 1% liquidation fee assumptions). It is an approximation, not Binance's exact liquidation engine.
- Preregistration: `research/EXP048_meaflow72_leverage_regimes_preregistration.md`; script `research/exp048_meaflow72_leverage_regimes.py`; workflow `.github/workflows/exp048-meaflow72-leverage-regimes.yml`.
- Initial commits: branch creation from parent SHA; script `fe6dec047e9a4291ad6b7fa398589aa05acb9b57`; workflow `d0c099c5f3012755a2b96423b214650fac34f188`; preregistration `e88884dab98e0c9180a05782f8f6c7eaedc284b1`.
- Status at preregistration: awaiting Actions run. No performance result exists yet. Do not report final capital or DD until the run and output QA complete.


## EXP-048 — MEAFLOW-72 leverage/regime sweep (COMPLETED; ALL LEVERAGE VARIANTS REJECTED)
- Branch: `research/exp048-meaflow72-leverage-regimes`; protected parent SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- GitHub Actions run: `46182358522` (completed successfully).
- Data: free Binance Vision; 13 symbols; Jan 2023–Oct 2026; fundingRate + hourly markPriceKlines. Initial capital 100 USDT; costs 5bp fee + 2bp slippage per side. Continuous portfolio across regimes; bull both legs, bear short-only, sideways hold existing, unknown flat.
- Results:
  | Leverage | Final capital | Net return | Hourly adverse-mark max DD |
  |---:|---:|---:|---:|
  | 1x | 189.14 USDT | +89.14% | -53.02% |
  | 1.5x | 197.38 USDT | +97.38% | -71.27% |
  | 2x | 167.03 USDT | +67.03% | -85.09% |
  | 3x | 52.20 USDT | -47.80% | -97.98% |
- Liquidation flag: false for all variants; no liquidation timestamp. This is not a guarantee against real exchange liquidation.
- 1x regime PnL attribution: bull -26.14 USDT; bear +242.71 USDT; sideways -127.43 USDT; unknown 0. These are timestamp contributions in one continuous portfolio, not independent regime-only accounts.
- Simulator liquidation approximation: hourly adverse OHLC, static 0.5% MMR and 1% liquidation-fee proxy; not Binance's exact symbol-tier liquidation engine.
- Decision: reject leverage increases. Although 1.5x increased return, drawdown worsened materially; 2x/3x also fail the dual acceptance gate. Do not change MEAFLOW-72.

## EXP-049 — position-duration measurement (COMPLETED; DIAGNOSTIC)
- Branch: `research/exp049-position-duration`; parent SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Corrected successful Actions run: `46183733130`; job `141098862169`. URL: https://github.com/MeaAi/mea/actions/runs/46183733130
- Data: Binance Vision, 13 symbols, 2023-01-01 through 2026-10-31 16:00 UTC; initial capital 100 USDT; 1x; 5bp fee + 2bp slippage per side.
- Duration definition: one continuous non-zero symbol position; partial reductions/resizes do not reset the episode; full close or direction flip ends it; open positions at sample end are right-censored.
- Duration: 357 closed episodes; mean 12.3567 days; median 7.6667 days; max 65.3333 days; min 0.6667 days. Two open episodes at end (XRPUSDT short and SOLUSDT short), each 1.6667 days.
- Portfolio results (same simulator and costs):
  | Leverage | Final capital | Net return | Hourly adverse-mark max DD |
  |---:|---:|---:|---:|
  | 1x | 189.135548 USDT | +89.1355% | -53.0160% |
  | 1.5x | 197.382273 USDT | +97.3823% | -71.2732% |
  | 2x | 167.025193 USDT | +67.0252% | -85.0873% |
  | 3x | 52.199864 USDT | -47.8001% | -97.9772% |
- Liquidation flags false; timestamps null. Same approximate liquidation-model limitation as EXP-048.
- 1x regime PnL attribution: bull -26.142055 USDT; bear +242.711266 USDT; sideways -127.433664 USDT; unknown 0. This is continuous-portfolio timestamp attribution.
- Decision: diagnostic only. Holding time is not fixed at 7 days: median 7.67d, mean 12.36d, and maximum 65.33d due to the sideways hold-existing policy. EXP-049 did NOT calculate realized PnL/equity grouped into actual holding-duration cohorts (e.g. 1–3d, 3–7d, 7–14d, 14–30d, 30+d). Do not claim it answered that question.

## EXP-050 — maximum holding-duration cap sweep (COMPLETED; 14-DAY CANDIDATE, NOT PROMOTED)
- Branch: `research/exp050-duration-caps`; parent SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Actions run: `46184606552`; completed successfully. Artifact `research-results/exp050_duration_caps.json` was fetched and inspected.
- Data: Binance Vision; 13 symbols; 2023-01-01 through 2026-10-31 16:00 UTC. Initial capital 100 USDT; 1x; 5bp fee + 2bp slippage per side. Same continuous regime policy: bull both legs, bear short-only, sideways hold existing, unknown flat.
- Method: at each hourly mark, close a continuous symbol position at the first observed hourly mark at/after the selected cap. Regular rebalances may subsequently open new episodes. This is a causal maximum-duration-cap portfolio simulation, not retrospective PnL attribution by actual holding-duration cohort.
- Results:
  | Maximum holding cap | Final capital | Net return | Hourly adverse-mark max DD |
  |---|---:|---:|---:|
  | Unlimited reference | 189.135548 USDT | +89.1355% | -53.0160% |
  | 3 days | 173.906550 USDT | +73.9066% | -46.9426% |
  | 7 days | 184.955940 USDT | +84.9559% | -52.2234% |
  | 14 days | 235.387463 USDT | +135.3875% | -51.4973% |
  | 30 days | 168.974732 USDT | +68.9747% | -54.7639% |
- Liquidation flags false for all variants; timestamps null. Same approximate liquidation model limitation as EXP-048/049.- 14-day cap attribution: price PnL +146.206716 USDT; funding PnL +20.699280; fees -22.513238; slippage -9.005295; ending equity 235.387463 USDT. Regime timestamp attribution: bull -8.754564; bear +275.009706; sideways -130.867680 USDT (not separate regime-only accounts).
- Episode statistics: unlimited 357 closed (mean 12.36d, median 7.67d, max 65.33d); 3d cap 590 (mean 2.95d, median 3d, max 3d); 7d cap 477 (mean 6.38d, median 7d, max 7d); 14d cap 412 (mean 9.26d, median 8d, max 14d); 30d cap 367 (mean 11.69d, median 8d, max 30d). Each variant ended with two open positions: XRPUSDT short and SOLUSDT short, age 1.6667d.
- Decision: 14-day cap is a promising in-sample candidate versus unlimited reference: net return rose +89.14% to +135.39%, and DD improved from -53.02% to -51.50%, so it meets the dual metric gate on this historical run. However DD remains very high and no independent chronological OOS validation or complete simulator/source audit has been completed. Do NOT promote into MEAFLOW-72 yet.
- Limitations: hourly marks, not tick-level execution; static liquidation assumptions; full sequential portfolio is rerun for each cap, so turnover and future sizing change. Verify exit timing/order relative to mark updates and funding events, and check no double charging of exit turnover before further reliance.

## Current handoff / next work
- Protected MEAFLOW-72 remains unchanged at `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`. MEAFLOW-52 also remains separately preserved.
- EXP-048: leverage increase rejected due to drawdown deterioration.
- EXP-049: duration diagnostic only; actual holding-duration cohort PnL attribution remains uncomputed.
- EXP-050: 14-day maximum holding cap is a promising candidate, not promoted; requires chronological out-of-sample validation and simulator/source audit.
- Next logically distinct work: (1) audit EXP-050 simulator event ordering/fees against the frozen MEAFLOW-72 implementation; (2) preregister and run 14-day cap on a strictly later untouched OOS period / multiple chronological blocks; (3) separately implement realized episode PnL attribution by actual holding-duration buckets. Keep all work on isolated copies and record each experiment's plan before execution and results/decision after execution.


## EXP-051 — two-month duration-cap test at 1x (COMPLETED; NO VARIANT PASSED)
- Branch: `research/exp051-duration-caps-2month`; Actions run `46186331663` (success).
- Window: 2026-09-01 08:00 UTC–2026-10-31 16:00 UTC; August 2026 was warm-up only. 13 Binance Vision symbols; 100 USDT; 1x; 5bp fee + 2bp slippage per side.
- Results:
  | Cap | Final equity | Net return | Hourly adverse-mark max DD |
  |---|---:|---:|---:|
  | Unlimited | 110.95 | +10.95% | -8.70% |
  | 3d | 106.77 | +6.77% | -8.14% |
  | 7d | 106.61 | +6.61% | -7.71% |
  | 14d | 109.91 | +9.91% | -8.44% |
  | 30d | 110.74 | +10.74% | -8.70% |
- Decision: reject all caps under the dual gate. Some caps reduced DD but also reduced return; none improved both. Two-month sample is short and sample-dependent. No promotion.

## EXP-052 — two-month duration-cap test at 3x and 5x (COMPLETED; NO VARIANT PASSED)
- Branch: `research/exp052-duration-caps-3x-5x`; Actions run `46186600478` (success).
- Window: 2026-09-01 08:00 UTC–2026-10-31 16:00 UTC; August 2026 warm-up only. 13 Binance Vision symbols; 100 USDT; 5bp fee + 2bp slippage per side. Leverage 3x and 5x; caps unlimited/3/7/14/30d.
- 3x results (final equity / net return / max DD): unlimited 134.21 / +34.21% / -22.41%; 3d 120.64 / +20.64% / -21.08%; 7d 119.39 / +19.39% / -20.02%; 14d 130.51 / +30.51% / -21.78%; 30d 133.50 / +33.50% / -22.41%.
- 5x results: unlimited 158.69 / +58.69% / -32.84%; 3d 134.78 / +34.78% / -31.02%; 7d 130.99 / +30.99% / -31.70%; 14d 151.57 / +51.57% / -31.99%; 30d 157.35 / +57.35% / -32.84%.
- No liquidation flags under the simulator's static proxy; this is not a Binance liquidation guarantee.
- Decision: no cap passed the dual gate at either leverage. Higher leverage produces materially larger DD; no promotion. Two-month sample is short.
- Method caveat: the inherited EXP-052 workflow uses `bull=both, bear=short_only, sideways=flat, unknown=flat`; this is not the frozen MEAFLOW-72 sideways hold-existing rule. Results are matched to this test family, not a faithful standalone reproduction of every main-strategy regime behavior.

## EXP-053 — Jul-Aug 2026 duration-cap repeat at 3x and 5x (COMPLETED; NO VARIANT PASSED)
- Branch: `research/exp053-duration-caps-jul-aug-2026`; parent strategy SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Actions run `46187149234` (success); job `141109493621`. Workflow: https://github.com/MeaAi/mea/actions/runs/46187149234
- Result file: https://github.com/MeaAi/mea/blob/research/exp053-duration-caps-jul-aug-2026/research-results/exp053_duration_caps_jul_aug_2026.json
- Data: free Binance Vision, 13 symbols; requested window 2026-07-01 00:00 UTC–2026-09-01 00:00 UTC (last aligned event 2026-08-30 08:00 UTC); June 2026 loaded only for 30-day BTC regime warm-up. Initial equity 100 USDT; 3x and 5x; 5bp fee + 2bp slippage per side; caps unlimited/3/7/14/30d.
- Results (final equity / net return / hourly adverse-mark max DD):
  | Leverage | Cap | Final equity | Net return | Max DD |
  |---|---|---:|---:|---:|
  | 3x | Unlimited | 98.45 | -1.55% | -18.30% |
  | 3x | 3d | 107.29 | +7.29% | -18.30% |
  | 3x | 7d | 97.53 | -2.47% | -18.30% |
  | 3x | 14d | 98.45 | -1.55% | -18.30% |
  | 3x | 30d | 98.45 | -1.55% | -18.30% |
  | 5x | Unlimited | 96.69 | -3.31% | -28.03% |
  | 5x | 3d | 111.34 | +11.34% | -28.03% |
  | 5x | 7d | 95.25 | -4.75% | -28.03% |
  | 5x | 14d | 96.69 | -3.31% | -28.03% |
  | 5x | 30d | 96.69 | -3.31% | -28.03% |
- Rebalance count: 11 for every variant. Liquidation flag false for all; no timestamp. Regime attribution: this window had bull and sideways periods but no bear attribution; 3x unlimited net contributions bull -0.5623 USDT and sideways -0.9894 USDT; 3x 3d bull +8.3596 and sideways -1.0711; 5x unlimited bull -1.6611 and sideways -1.6460; 5x 3d bull +13.1174 and sideways -1.7817. These are contributions within continuous runs, not separate regime-only portfolios.
- Fees/slippage for 3x unlimited: 0.9533 / 0.3813 USDT; 3x 3d: 1.0382 / 0.4153. For 5x unlimited: 1.5493 / 0.6197; 5x 3d: 1.6998 / 0.6799.
- Decision: reject all variants under the dual gate. 3d cap improved final equity/return versus unlimited, but max DD was exactly unchanged at each leverage; therefore it did not reduce DD. 7d reduced neither risk nor return; 14d/30d matched unlimited because the sample did not reach those caps. No promotion.
- Critical method caveat: EXP-053 exactly reproduces EXP-052's policy: `bull=both, bear=short_only, sideways=flat, unknown=flat`. This differs from frozen MEAFLOW-72's sideways hold-existing policy. Treat it only as a repeat of the EXP-052 test family, not a full main-strategy replication. The two-month window is short; hourly marks and static 0.5% MMR / 1% liquidation-fee proxy are not Binance's exact liquidation engine. No liquidation flag is not a guarantee against exchange liquidation.
- Main strategy remains unchanged and protected at `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.


## EXP-054 — per-position +30% ROE take-profit (CORRECTED RUN; NOT PROMOTED)
- Branch: `research/exp054-roe30-takeprofit`; protected parent strategy SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`. MEAFLOW-72 main was not modified.
- Corrected GitHub Actions run: `46189271815` (success; job `141116138920`). Workflow: https://github.com/MeaAi/mea/actions/runs/46189271815
- Corrected result artifact: https://github.com/MeaAi/mea/blob/research/exp054-roe30-takeprofit/research-results/exp054_roe30_takeprofit.json
- IMPORTANT: The first run `46188685472` is superseded. Audit found that the take-profit exit branch added exit slippage to the reported slippage total but failed to deduct it from equity. The isolated experiment simulator was patched to deduct both exit fee and exit slippage, then the matched 1x/3x/5x test was rerun. Do not use the first-run metrics.
- Data/window: Binance Vision; 13 symbols; 2023-01-01 00:00 UTC–2026-10-31 16:00 UTC. Initial equity 100 USDT; leverage 1x/3x/5x; 5bp commission + 2bp slippage per side. Policy: bull both, bear short-only, sideways hold existing/no new additions, unknown flat.
- Rule: close a symbol episode when price-based ROE reaches +30% of the episode's original allocated margin. Original margin persists through partial reductions/additions; average entry is quantity-weighted on adds. Target price is adjusted for current quantity; hourly mark OHLC high/low touch fills at target with adverse slippage and one exit commission. Funding cashflows do not trigger target. Conservative adverse liquidation stress is checked first in each candle.
- Corrected results (final equity / net return / hourly adverse-mark max DD):
  | Leverage | No target | +30% ROE target |
  |---|---:|---:|
  | 1x | 181.957700 / +81.9577% / -53.0160% | 301.458465 / +201.4585% / -53.0134% |
  | 3x | 45.661969 / -54.3380% / -97.9911% | 618.060402 / +518.0604% / -88.6176% |
  | 5x | 1.352541 / -98.6475% / -96.3688% | 4.914880 / -95.0851% / -97.1758% |
- Matched target deltas (target minus baseline): 1x final equity +119.500765 USDT, return +119.5008 percentage points, DD improvement +0.0026 percentage points; 3x +572.398433 USDT, +572.3984 pp, DD improvement +9.3735 pp; 5x +3.562339 USDT, +3.5624 pp, DD worsened by 0.8070 pp.
- Take-profit exit counts: 1x 20; 3x 158; 5x 81. Liquidation: 1x and 3x false in both matched runs. 5x baseline liquidated 2024-03-15 15:00 UTC; +30% target run liquidated 2024-03-16 06:00 UTC. Static proxy only; not Binance's exact liquidation engine.
- Accounting reconciliation after patch: for non-liquidated 1x/3x runs, ending equity reconciles to 100 + price PnL + funding PnL - trading fees - slippage (within rounding). 5x scenarios liquidate and require a separate liquidation write-off; raw PnL component identity alone does not reconcile to terminal equity. Preserve this distinction in future audits.
- Regime attribution for the +30% target scenarios (continuous-portfolio timestamp contributions, not separate regime-only accounts):
  - 1x: bull -36.233757; bear +342.367502; sideways -104.675280 USDT.
  - 3x: bull -313.301241; bear +1,684.224403; sideways -852.862760 USDT.
  - 5x: bull -431.540027; bear +509.348267; sideways -108.853422 USDT.
- Decision: 1x passes the numeric dual gate, but DD improvement is negligible (0.0026 pp), so it is not a robust risk improvement. 3x passes the numeric dual gate but the very large equity jump (45.66 to 618.06 USDT) is an anomaly that requires independent simulator, sizing, and event-order review and chronological OOS validation. 5x fails the dual gate because DD worsens; both matched 5x runs liquidate. **Do not promote any variant. MEAFLOW-72 remains unchanged.**
- Limitations: hourly OHLC cannot resolve exact intrabar event order; static 0.5% maintenance-margin and 1% liquidation-fee proxy is not Binance's symbol/leverage bracket engine; cross-portfolio simulation is not the exact exchange isolated/cross margin engine; funding does not trigger the price-based ROE target. Corrected accounting removes the identified exit-slippage omission but does not independently validate the entire simulator or the extraordinary 3x outcome.


## EXP-055 — independent +10% and +20% ROE take-profit tests (COMPLETED; NOT PROMOTED)
- Branch: `research/exp055-roe10-roe20-takeprofit`; protected MEAFLOW-72 parent SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`. Main strategy untouched.
- GitHub Actions run `46190091764` completed successfully; job `141118680388`. Workflow: https://github.com/MeaAi/mea/actions/runs/46190091764
- Result JSON: https://github.com/MeaAi/mea/blob/research/exp055-roe10-roe20-takeprofit/research-results/exp055_roe10_roe20_takeprofit.json (blob SHA `34fe1e5f40248a7625874c560696caba4c722027`). No separate Actions artifact was attached; the committed branch result file was fetched and inspected directly.
- Preregistration: `research/EXP055_roe10_roe20_preregistration.md`; runner: `research/exp055_roe10_roe20_takeprofit.py`; workflow: `.github/workflows/exp055-roe10-roe20-takeprofit.yml`. Tests are independent: +10% and +20% each compared to the same leverage-matched no-target baseline; they are not sequential exits.
- Data/window: free Binance Vision USD-M fundingRate + 1h markPriceKlines; 13-symbol universe; 2023-01-01 00:00 UTC–2026-10-31 16:00 UTC. Initial equity 100 USDT; 1x/3x/5x; 5bp commission + 2bp slippage per side. Policy matches MEAFLOW-72: bull both legs, bear short-only, sideways hold existing/no new entries or additions, unknown flat.
- Rule: price-based ROE target equals +10% or +20% of each symbol episode's original allocated margin. Original margin persists through partial reductions/additions; weighted average entry updates on adds. Funding cashflows do not trigger the target. Hourly mark OHLC high/low touch inferred; fill at target with adverse slippage and one exit commission; conservative adverse liquidation stress checked first. Inherits corrected EXP-054 exit-slippage deduction.
- Results (final equity / net return / hourly adverse-mark max DD):
  | Leverage | No target baseline | +10% ROE | +20% ROE |
  |---|---:|---:|---:|
  | 1x | 180.925618 / +80.9256% / -53.0160% | 304.398575 / +204.3986% / -40.7488% | 251.613942 / +151.6139% / -51.8234% |
  | 3x | 44.967903 / -55.0321% / -97.9772% | 380.952239 / +280.9522% / -87.5699% | 367.357078 / +267.3571% / -92.8192% |
  | 5x | 1.306873 / -98.6931% / -96.4914% | 0 / -100.0000% / -99.6730% | 0 / -100.0000% / -100.0551% |
- Matched deltas (target minus baseline):
  - 1x +10%: final equity +123.472957 USDT; return +123.4730 percentage points; DD improvement +12.2672 pp; dual numeric gate passes.
  - 1x +20%: +70.688324 USDT; +70.6883 pp; DD improvement +1.1926 pp; dual numeric gate passes.  - 3x +10%: +335.984336 USDT; +335.9843 pp; DD improvement +10.4073 pp; dual numeric gate passes.
  - 3x +20%: +322.389175 USDT; +322.3892 pp; DD improvement +5.1580 pp; dual numeric gate passes.
  - 5x +10%: final equity -1.306873 USDT; return -1.3069 pp; DD worsened by 3.1816 pp; fails.
  - 5x +20%: final equity -1.306873 USDT; return -1.3069 pp; DD worsened by 3.5637 pp; fails.
- TP exit counts: 1x +10% 155, +20% 46; 3x +10% 393, +20% 240; 5x +10% 272, +20% 176.
- Liquidation: all 1x and 3x runs not liquidated. 5x baseline liquidated 2024-03-15 15:00 UTC; both 5x target variants liquidated 2024-11-16 13:00 UTC. Terminal equity zero for target variants. Static proxy only; not Binance's exact liquidation engine.
- Fees/slippage (USDT): 1x baseline 17.252754 / 6.901102; 1x +10% 27.210467 / 10.884040; 1x +20% 20.752579 / 8.301014. 3x baseline 36.555100 / 14.622040; 3x +10% 167.504573 / 66.999888; 3x +20% 111.432006 / 44.571964. 5x baseline 28.897665 / 11.559066; 5x +10% 243.098932 / 97.236458; 5x +20% 152.787626 / 61.113710.
- Accounting reconciliation: all non-liquidated 1x/3x rows reconcile within rounding to 100 + price PnL + funding PnL - fees - slippage. Liquidated 5x terminal equity includes liquidation write-off; do not expect simple PnL component identity to reconcile without that write-off.
- Regime attribution (net USDT contributions within each continuous portfolio, NOT independent regime-only accounts):
  - No-target baseline: 1x bull -27.720661 / bear +234.559580 / sideways -125.913301; 3x bull -131.346498 / bear +460.370662 / sideways -384.056262; 5x bull -265.820838 / bear +345.321030 / sideways -144.484374.
  - +10% target: 1x bull -19.356067 / bear +329.665503 / sideways -105.910861; 3x bull -308.754901 / bear +946.584225 / sideways -356.877085; 5x bull -455.718422 / bear +667.835824 / sideways -266.966331.
  - +20% target: 1x bull -46.338414 / bear +293.722050 / sideways -95.769694; 3x bull -237.268924 / bear +1,020.661814 / sideways -516.035811; 5x bull -575.494147 / bear +655.437556 / sideways -162.867957.
- Decision: +10% is the strongest full-history numerical candidate at 1x and 3x; it beats +20% on both final equity and DD at each of those leverage levels. However 3x's jump from 44.97 to 380.95 USDT is unusually large and, like EXP-054's +30% result, requires independent sizing/event-order/simulator audit plus chronological OOS before any promotion. 1x +10% is the preferred candidate for the next validation stage, not production promotion. +20% is numerically dual-gate positive at 1x/3x but weaker than +10%; 5x fails and liquidates. **No variant promoted; MEAFLOW-72 remains unchanged.**
- Limitations: hourly OHLC cannot establish exact intrabar order; static 0.5% maintenance-margin and 1% liquidation-fee assumptions are not Binance's exact symbol/leverage brackets; cross-portfolio approximation rather than exact exchange margin engine; fixed universe may carry survivorship/listing-history bias. Full-history results are in-sample for this experiment and are not OOS proof.

## EXP-056 — independent +50% ROE take-profit test (COMPLETED; NOT PROMOTED)
- Branch: `research/exp056-roe50-takeprofit`; isolated copy from corrected EXP-055. Protected MEAFLOW-72 parent SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`; main strategy untouched.
- GitHub Actions run `46191314719` completed successfully; job `141122488645`. Workflow: https://github.com/MeaAi/mea/actions/runs/46191314719
- Result JSON: https://github.com/MeaAi/mea/blob/research/exp056-roe50-takeprofit/research-results/exp056_roe50_takeprofit.json (blob SHA `5e298d440a77385a72c129f55f276f1993225d4d`).
- Data/window: free Binance Vision USD-M fundingRate + 1h markPriceKlines; 13 symbols; 2023-01-01 00:00 UTC–2026-10-31 16:00 UTC. Initial equity 100 USDT; 1x/3x/5x; 5bp commission + 2bp slippage per side. MEAFLOW-72 policy: bull both, bear short-only, sideways hold existing/no new entries or additions, unknown flat.
- Rule: independent per-symbol episode price-ROE target of +50% of original allocated margin; matched against a separate no-target baseline at each leverage. Original margin persists through partial reductions/additions; quantity-weighted average entry updates on adds; funding does not trigger target. Hourly mark OHLC high/low touch inferred; target fills include adverse slippage and one exit commission; adverse liquidation stress checked first.
- Results (final equity / net return / hourly adverse-mark max DD):
  | Leverage | No-target baseline | +50% ROE target |
  |---|---:|---:|
  | 1x | 191.453769 / +91.4538% / -53.0160% | 234.660162 / +134.6602% / -53.0160% |
  | 3x | 53.624066 / -46.3759% / -97.9220% | 133.841043 / +33.8410% / -96.4885% |
  | 5x | 1.745035 / -98.2550% / -95.5326% | 0 / -100.0000% / -96.2734% |
- Matched deltas (target minus baseline): 1x final equity +43.206393 USDT and return +43.2064 pp, but DD improvement 0.0000 pp (fails dual gate); 3x final equity +80.216977 USDT and return +80.2169 pp, DD improvement +1.4335 pp (passes numeric dual gate); 5x final equity -1.745035 USDT and return -1.7450 pp, DD worsened by 0.7408 pp (fails).
- Target exit counts: 1x 5; 3x 71; 5x 52. Liquidation: 1x and 3x both matched runs not liquidated. 5x baseline liquidated 2024-03-15 15:00 UTC; +50% target liquidated 2024-03-16 07:00 UTC. Liquidation uses static proxy, not Binance's exact engine.
- Fees/slippage (USDT): 1x baseline 17.910434 / 7.164174; +50% 19.977961 / 7.991188. 3x baseline 39.867552 / 15.947021; +50% 48.095816 / 19.238251. 5x baseline 28.927527 / 11.571011; +50% 87.906230 / 35.162516.
- Net market-regime contributions for the +50% target (bull / bear / sideways; continuous-portfolio attribution, not independent regime-only accounts): 1x -9.865488 / +269.392368 / -124.866718 USDT; 3x -129.357398 / +551.219281 / -388.020840; 5x -680.786071 / +675.774321 / +52.647817. These contributions are not independent account returns.
- Accounting: non-liquidated 1x and 3x terminal equity reconciles within rounding to 100 + price PnL + funding PnL - fees - slippage. 5x rows liquidate and terminal equity includes liquidation write-off; do not interpret component PnL without that write-off.
- Decision: +50% improves final equity at 1x and 3x, but 1x has no DD improvement and fails the required dual gate. 3x passes the numeric gate (+33.84% vs -46.38%, DD -96.49% vs -97.92%) but DD remains catastrophic and requires independent sizing/event-order/simulator audit plus chronological OOS validation. 5x fails and both matched runs liquidate. **Do not promote any variant; MEAFLOW-72 remains unchanged.**
- Limitations: hourly OHLC cannot determine exact intrabar ordering; static 0.5% maintenance-margin and 1% liquidation-fee assumptions are not Binance's exact symbol/leverage brackets; cross-portfolio approximation rather than exact exchange margin engine; funding cashflows do not trigger price-based target; fixed universe may carry survivorship/listing-history risk. Full-history results are in-sample, not OOS proof.

## Current status / handoff
- EXP-056 completed: +50% ROE target failed the dual gate at 1x and 5x; 3x passed numerically but is not a promotion candidate pending independent audit and chronological OOS validation.
- MEAFLOW-72 remains protected and unchanged at `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.


## EXP-057 — bear-regime-only ROE take-profit (COMPLETED; NUMERIC DUAL GATE PASSED; NOT PROMOTED)
- Isolated branch: `research/exp057-bear-only-takeprofit`; protected MEAFLOW-72 parent SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`. Main strategy was not modified.
- GitHub Actions run `46192152510` completed successfully; job `141125173610`. Workflow: https://github.com/MeaAi/mea/actions/runs/46192152510
- Result JSON: https://github.com/MeaAi/mea/blob/research/exp057-bear-only-takeprofit/research-results/exp057_bear_only_takeprofit.json
- Data: free Binance Vision USD-M fundingRate + 1h markPriceKlines; 13-symbol universe; 2023-01-01 00:00 UTC–2026-10-31 16:00 UTC. Initial equity 100 USDT; costs 5bp commission + 2bp slippage per side. Policy matches MEAFLOW-72: bull both, bear short-only, sideways hold existing/no new additions, unknown flat. Regime uses trailing 30-day BTC mark-price return: bull >+5%, bear <-5%, otherwise sideways.
- Rule: only the per-position price-ROE take-profit is restricted to bear regime. +10% ROE at 1x and +30% ROE at 3x; if target touched outside bear, no TP exit occurs then. Each candidate is matched to a no-target baseline at the same leverage. Hourly mark OHLC high/low touch inferred; target fill includes adverse slippage and one exit commission; conservative adverse liquidation stress checked first.
- Results (final equity / net return / hourly adverse-mark max DD):
  | Leverage | Matched baseline | Bear-only TP |
  |---|---:|---:|
  | 1x (+10% ROE) | 191.004500 / +91.0045% / -53.0160% | 238.090760 / +138.0908% / -45.0963% |
  | 3x (+30% ROE) | 53.255239 / -46.7448% / -97.9363% | 261.155087 / +161.1551% / -90.9223% |
- Matched deltas: 1x final equity +47.086260 USDT, net return +47.0863 percentage points, DD improvement +7.9197 pp; 3x final equity +207.899848 USDT, net return +207.8999 pp, DD improvement +7.0140 pp. Both pass the numerical dual gate.
- TP exits: 65 at 1x and 65 at 3x. No liquidation flag in any matched run under the simulator proxy.
- Bear-only target regime PnL attribution (net contributions in continuous portfolios, not independent regime-only accounts):
  - 1x: bull -8.247835; bear +212.222378; sideways -65.883783 USDT.
  - 3x: bull -170.620339; bear +647.834552; sideways -316.059126 USDT.
- Costs (bear-only target): 1x fees 21.334270 / slippage 8.533566 USDT; 3x fees 73.312772 / slippage 29.324665 USDT. Non-liquidated terminal equity reconciles to 100 + price PnL + funding PnL - fees - slippage within rounding.
- Decision: both candidates pass the numeric dual gate, and the bear-only constraint materially improves both return and drawdown versus matched no-target baselines. **Do not promote yet.** The 3x drawdown remains severe (-90.92%); the very large equity improvement warrants independent simulator/sizing/event-order audit and chronological OOS validation. The 1x candidate is the lower-risk validation priority.
- Limitations: hourly OHLC cannot establish exact intrabar ordering; static 0.5% maintenance-margin and 1% liquidation-fee assumptions are not Binance's exact symbol/leverage brackets; cross-portfolio approximation is not the exact exchange margin engine; fixed universe may carry survivorship/listing-history risk; full-history results are in-sample and not OOS proof.

## Current status / handoff (updated after EXP-057)
- EXP-057 completed; both bear-only TP candidates passed the numerical dual gate, but neither is promoted. Next: independently audit TP execution ordering, episode margin sizing, exit fee/slippage accounting, and equity reconciliation; then run chronological untouched OOS blocks. Prioritize 1x +10% ROE for risk validation; retain 3x +30% only as a high-risk research candidate.
- MEAFLOW-72 remains protected and unchanged at `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.


### EXP-057 follow-up audit note — event timestamp deduplication
- Code review found that EXP-055 runner constructed `events` with a sorted generator over every symbol's funding timestamps, without deduplicating timestamps shared by symbols. EXP-057 runner uses `sorted(set(...))`, so each funding timestamp is processed once.
- This is a material reproducibility difference. Do not compare EXP-055 absolute baseline/candidate equity directly with EXP-057. Re-run any EXP-055 candidate used as a benchmark with a deduplicated event list before treating its historical metrics as validated.
- EXP-057's matched baseline and bear-only target are both generated from the same deduplicated `period` and event list inside the same simulator call sequence, so its within-experiment matched deltas remain the relevant preliminary comparison. Nevertheless, audit the simulator's hourly event ordering, funding settlement timing, target exit accounting, and position sizing before OOS validation or promotion.
- EXP-057 remains completed but NOT promoted. Main branch remains protected at the SHA above.
