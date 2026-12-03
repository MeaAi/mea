# Experiment ledger — MEAFLOW-72

## Protected main
- Protected parent SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`
- Main strategy and MEAFLOW-52 are not modified by EXP-060.

## EXP-060 — stop-loss ROE grid
- Branch: `research/exp060-stop-loss-roe-grid`
- Status: implementation committed; workflow result pending.
- Tests: 1x; no stop baseline vs 5%, 10%, 15%, 20%, 30% position ROE stop-loss.
- Data: Binance Vision USD-M fundingRate + 1h markPriceKlines; 13 symbols; Jan 2023–Oct 2026.
- Costs: 5 bp commission + 2 bp slippage per side.
- Acceptance: both net return and hourly adverse-mark maximum drawdown must improve.
- Do not promote any in-sample result without chronological OOS validation.

## EXP-061 — matched stop-loss / take-profit / leverage grid
- Branch: `research/exp061-stop-takeprofit-leverage-grid`
- Base: isolated EXP-060 research branch; protected strategy parent remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Status: implementation committed; workflow pending.
- Matrix: 1x and 3x; same-leverage no-SL/no-TP controls; SL-only 5/10/15% ROE; TP-only 10/30% ROE; all six combined SL x TP pairs.
- Data: Binance Vision USD-M fundingRate + 1h markPriceKlines; same 13-symbol universe; Jan 2023–Oct 2026.
- Costs: 5 bp one-way commission + 2 bp one-way slippage.
- Execution: liquidation check first; SL uses adverse hourly extreme; TP uses favorable hourly extreme; SL wins if both touched in same hourly candle.
- Acceptance: compare each candidate to baseline at the same leverage; both net return and hourly adverse-mark maximum drawdown must improve.
- No candidate promotion without chronological OOS and accounting audit.


## EXP-060 — stop-loss ROE grid (result note)
- Reported 1x results: baseline 184.27 USDT (+84.27%, DD -53.02%); SL5 196.80 (+96.80%, DD -33.00%); SL10 181.38 (+81.38%, DD -45.31%); SL15 209.17 (+109.17%, DD -51.38%); SL20 229.20 (+129.20%, DD -52.85%); SL30 179.18 (+79.18%, DD -58.78%).
- Reported SL5 regime attribution: bull +18.83, bear +172.53, sideways -94.56 USDT.
- Workflow initially failed (run 46249546107; undefined `position_started`); corrected run 46249738199 succeeded.
- Important unresolved reproducibility issue: EXP-060 baseline 184.27 differs from EXP-061 matched baseline 185.656971. Do not compare the two experiments directly until code/data/accounting inputs are reconciled.

## EXP-061 — matched stop-loss / take-profit / leverage grid (final result)
- Branch: `research/exp061-stop-takeprofit-leverage-grid`
- Workflow: completed successfully; run [46250715509](https://github.com/MeaAi/mea/actions/runs/46250715509); artifact ID `15305693304`.
- Commit recorded during implementation: `2854f0f53a570d78cfd4c6094bedc214f3bf8078`; ledger update lineage included `0f05ef681ff5191ea5367073438017fe981a2add`.
- Period: 2023-01-01 00:00 UTC through 2026-10-31 16:00 UTC; initial capital 100 USDT; 13-symbol universe; 5 bp commission + 2 bp slippage per side.
- Result columns below: final equity USDT / net return / hourly adverse-mark max DD / SL exits / TP exits / liquidation flag.

| Leverage | Variant | Final USDT | Net return | Max DD | SL exits | TP exits | Liquidated |
|---:|---|---:|---:|---:|---:|---:|---|
| 1x | Baseline | 185.656971 | +85.6570% | -53.0160% | 0 | 0 | No |
| 1x | SL5 | 190.318095 | +90.3181% | -33.0033% | 246 | 0 | No |
| 1x | SL10 | 183.565695 | +83.5657% | -45.3129% | 114 | 0 | No |
| 1x | SL15 | 213.725121 | +113.7251% | -51.3790% | 56 | 0 | No |
| 1x | TP10 | 318.125508 | +218.1255% | -41.6478% | 0 | 149 | No |
| 1x | TP30 | 258.761581 | +158.7616% | -53.0134% | 0 | 16 | No |
| 1x | SL5+TP10 | 155.647228 | +55.6472% | -28.2437% | 279 | 138 | No |
| 1x | SL5+TP30 | 194.468257 | +94.4683% | -33.1862% | 257 | 14 | No |
| 1x | SL10+TP10 | 210.166874 | +110.1669% | -40.4887% | 126 | 153 | No |
| 1x | SL10+TP30 | 184.131975 | +84.1320% | -43.5038% | 120 | 16 | No |
| 1x | SL15+TP10 | 382.390127 | +282.3901% | -42.7530% | 54 | 157 | No |
| 1x | SL15+TP30 | 286.723388 | +186.7234% | -51.3769% | 57 | 15 | No |
| 3x | Baseline | 49.374662 | -50.6253% | -97.9901% | 0 | 0 | No |
| 3x | SL5 | 93.991119 | -6.0089% | -67.4547% | 459 | 0 | No |
| 3x | SL10 | 124.929865 | +24.9299% | -83.7513% | 342 | 0 | No |
| 3x | SL15 | 172.158477 | +72.1585% | -78.7509% | 246 | 0 | No |
| 3x | TP10 | 581.035727 | +481.0357% | -88.7773% | 0 | 387 | No |
| 3x | TP30 | 695.591246 | +595.5912% | -89.0474% | 0 | 149 | No |
| 3x | SL5+TP10 | 102.127742 | +2.1277% | -52.6903% | 403 | 223 | No |
| 3x | SL5+TP30 | 146.448851 | +46.4489% | -47.9820% | 479 | 79 | No |
| 3x | SL10+TP10 | 106.585645 | +6.5856% | -77.0377% | 291 | 306 | No |
| 3x | SL10+TP30 | 111.711057 | +11.7111% | -77.4743% | 367 | 112 | No |
| 3x | SL15+TP10 | 145.558248 | +45.5582% | -72.6500% | 210 | 355 | No |
| 3x | SL15+TP30 | 155.479017 | +55.4790% | -71.5942% | 278 | 138 | No |

### EXP-061 interpretation and disposition
- 1x same-leverage baseline: 185.656971 USDT, +85.6570%, DD -53.0160%.
- Numerically passes the strict two-part gate (higher return AND less-negative DD): SL5; SL15; TP10; SL5+TP30; SL10+TP10; SL15+TP10; SL15+TP30. TP30-only technically passes by a negligible DD difference (~0.0026 percentage points), so it is not a meaningful risk improvement.
- 1x SL10-only, SL5+TP10, and SL10+TP30 fail the two-part gate.
- Best 1x final equity: SL15+TP10 = 382.390127 USDT (+282.3901%, DD -42.7530%).
- Best 1x DD reduction: SL5+TP10 = 155.647228 USDT (+55.6472%, DD -28.2437%); rejected by the return gate.
- Balanced 1x candidate: SL5+TP30 = 194.468257 USDT (+94.4683%, DD -33.1862%); passes the numerical dual gate.
- TP10-only: 318.125508 USDT (+218.1255%, DD -41.6478%); passes the numerical dual gate.
- 3x candidates all improve both metrics relative to the very poor 3x baseline, but absolute DD remains severe: best is SL5+TP30 at -47.9820%; other candidates range roughly -52.69% to -89.05%. Do not treat 3x as acceptable under the current risk objective.
- No candidate promoted. Results are in-sample and remain provisional pending chronological out-of-sample validation and accounting audit.

### EXP-061 execution/accounting caveats
- SL thresholds are ROE percentages of position initial margin; SL checks adverse hourly mark extremes (long low / short high); TP checks favorable hourly extremes (long high / short low).
- Liquidation stress check precedes SL/TP; when SL and TP are both touched in one hourly candle, SL takes precedence.
- Exit applies adverse slippage and commission. Exit counts are per-symbol exits, not necessarily portfolio-level stop events.
- Hourly OHLC cannot resolve intrabar ordering or gaps. Simulator uses approximate cross-portfolio margin and static 0.5% maintenance-margin / 1% liquidation-fee proxy, not Binance's exact liquidation engine.
- Fixed universe may contain survivorship/listing-history bias. No liquidation flags were emitted, but this does not establish safety under the real exchange engine.
- No same-candle re-entry inside the exit loop; later rebalance can re-enter.
- Required next work: reconcile EXP-060/061 baseline mismatch; audit equity, margin, exit, fee and drawdown accounting; then run chronological OOS on isolated copies. Keep MEAFLOW-72 main and archived MEAFLOW-52 unchanged.


## EXP-062 — 1.5x SL/TP grid (pre-registered)
- Branch: `research/exp062-1p5x-sl-tp-grid`; isolated from EXP-061; protected MEAFLOW-72 parent SHA remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Status: completed successfully; final results recorded below.
- Leverage: 1.5x only; initial equity 100 USDT.
- Matrix: same-leverage no-SL/no-TP baseline; SL-only 10% and 30% ROE; TP-only 10% and 30% ROE; combined SL10+TP10, SL10+TP30, SL30+TP10, SL30+TP30 (9 configurations total).
- Data/costs: same 13-symbol Binance Vision USD-M fundingRate + 1h markPriceKlines; Jan 2023–Oct 2026; 5 bp commission + 2 bp slippage per side.
- Execution convention unchanged from EXP-061: liquidation stress first; stop uses adverse hourly mark extreme; target uses favorable hourly mark extreme; if both touched in one candle, SL takes precedence.
- Compare all candidates against the 1.5x baseline. Acceptance requires both higher net return and less-negative hourly adverse-mark max drawdown. No promotion without accounting audit and chronological OOS validation.

## EXP-062 — 1.5x SL/TP grid (completed result)
- Branch actually used by GitHub Actions: `research/exp062-1p5x-sl-tp-grid`; run [46261004362](https://github.com/MeaAi/mea/actions/runs/46261004362), conclusion: success; artifact ID `15309139954`.
- Workflow commit: `07ac1c3f50a12a5e06d24f2f0e092745b85256d1`; driver commit: `3dbdabe12bd280a2f9f7af75bb1401a7f1cfb853`; preregistration commit: `8c49e9262e5fb3cdbe9b08e88930f374f5a895d2`.
- Period: 2023-01-01 00:00 UTC to 2026-10-31 16:00 UTC; initial capital 100 USDT; 13 symbols; 1.5x leverage; 5 bp commission + 2 bp slippage per side.
- Data: Binance Vision USD-M fundingRate + 1h markPriceKlines. Regime policy in artifact: bull both sides; bear short-only; sideways hold; unknown flat. Regime: trailing 30-day BTC mark-price return > +5% bull, < -5% bear, otherwise sideways.
- Artifact fields report hourly adverse-mark max DD, stop/target exits and liquidation flag. All nine configurations report `liquidated=false`.
- Table: final equity / net return / max DD / SL exits / TP exits.

| Variant | Final USDT | Net return | Max DD | SL exits | TP exits | Liquidated |
|---|---:|---:|---:|---:|---:|---|
| Baseline | 192.633096 | +92.6331% | -71.3666% | 0 | 0 | No |
| SL10 | 182.762295 | +82.7623% | -49.7179% | 189 | 0 | No |
| SL30 | 281.282331 | +181.2823% | -69.6498% | 31 | 0 | No |
| TP10 | 345.512781 | +245.5128% | -59.9276% | 0 | 232 | No |
| TP30 | 282.334037 | +182.3340% | -68.6194% | 0 | 39 | No |
| SL10+TP10 | 145.307022 | +45.3070% | -43.4435% | 201 | 224 | No |
| SL10+TP30 | 166.745807 | +66.7458% | -43.5240% | 209 | 40 | No |
| SL30+TP10 | 556.307540 | +456.3075% | -57.6401% | 26 | 241 | No |
| SL30+TP30 | 525.556688 | +425.5567% | -67.4770% | 31 | 43 | No |

### EXP-062 strict gate vs 1.5x control
- Control: 192.633096 USDT, +92.6331%, DD -71.3666%.
- Dual gate requires higher net return AND less-negative max DD. Artifact comparison flags `passes_dual_gate=true` for SL30, TP10, TP30, SL30+TP10, SL30+TP30. It flags false for SL10, SL10+TP10, SL10+TP30.
- Best ending equity: SL30+TP10 = 556.307540 USDT (+456.3075%, DD -57.6401%); vs control final equity +363.674444 USDT and max-DD improvement 13.7265 percentage points.
- SL30-only passes numerically but DD improves by only 1.7168 percentage points (-71.3666% to -69.6498%), which is a weak risk improvement.
- TP10-only: 345.512781 USDT (+245.5128%, DD -59.9276%); TP30-only: 282.334037 USDT (+182.3340%, DD -68.6194%).
- SL10+TP10 and SL10+TP30 improve drawdown materially but fail the return requirement; final equity is below the control.
- Regime net contribution for the leading SL30+TP10 candidate: bull +85.794896 USDT; bear +747.279852 USDT; sideways -376.767208 USDT; unknown 0. The sideways loss remains a significant weakness.
- Disposition: research candidate only; do NOT promote to MEAFLOW-72. Despite dual-gate pass, absolute max DD of -57.6401% is still severe. Require accounting audit and chronological out-of-sample validation before any promotion or live consideration.

### EXP-062 data integrity note
- The artifact's metadata `branch` field incorrectly says `research/exp062-stop-takeprofit-leverage-grid`, while GitHub Actions run metadata confirms the actual branch was `research/exp062-1p5x-sl-tp-grid`. Record this as a metadata-label defect; do not confuse the experiment branch with the artifact's internal label.
- This result is an in-sample historical simulation, not an exchange-verified live result. Simulator uses hourly OHLC stress approximation and static 0.5% maintenance-margin / 1% liquidation-fee assumptions, not Binance's exact liquidation engine. No liquidation flags do not prove real-world liquidation safety.
- Main MEAFLOW-72 and archived MEAFLOW-52 remain untouched.


## EXP-063 — 3x SL30 + TP10 matched test (REGISTERED; RESULT PENDING)
- Isolated branch: `research/exp063-3x-sl30-tp10`, created from `research/exp062-1p5x-sl-tp-grid`; protected MEAFLOW-72 parent remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Test: 3x leverage, 30% position-margin ROE stop-loss + 10% position-margin ROE take-profit, matched against a 3x no-SL/no-TP baseline.
- Initial capital: 100 USDT; 13-symbol Binance Vision USD-M universe; Jan 2023–Oct 2026; 5 bp one-way commission + 2 bp one-way slippage.
- Policy: bull both sides, bear short-only, sideways hold, unknown flat; trailing 30-day BTC mark-price return thresholds ±5%.
- Execution convention: liquidation stress first; SL uses adverse hourly mark extreme; TP favorable hourly mark extreme; SL takes precedence if both thresholds touched in one hourly candle.
- Determinism: symbols are reinserted in fixed declared order after concurrent data loading to avoid asynchronous load-order tie-breaking.
- Workflow: `.github/workflows/exp063-3x-sl30-tp10.yml`; result artifact expected at `research-results/exp063_3x_sl30_tp10.json`.
- Acceptance: candidate must beat its same-3x baseline on both net return and hourly adverse-mark maximum drawdown. Absolute drawdown and liquidation risk must also be considered; no promotion from in-sample results.
- Status at registration: workflow trigger commit created; result not yet inspected. MEAFLOW-72 main and archived MEAFLOW-52 remain untouched.


## EXP-063 — 3x SL30 + TP10 matched test (COMPLETED; RESEARCH ONLY)
- GitHub Actions run: [46265311837](https://github.com/MeaAi/mea/actions/runs/46265311837), conclusion success; job `matched-3x-test` completed; artifact ID `15311751436`.
- Isolated branch: `research/exp063-3x-sl30-tp10`; protected MEAFLOW-72 parent SHA `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Period: 2023-01-01 00:00 UTC to 2026-10-31 16:00 UTC; 100 USDT start; 13 symbols; 3x; 5 bp one-way commission + 2 bp one-way slippage.
- Candidate: SL 30% ROE + TP 10% ROE. Matched control: same 3x settings with no SL/TP. Regime policy bull both sides, bear short-only, sideways hold, unknown flat; trailing 30-day BTC mark return thresholds ±5%.
- Control: final equity 52.199864 USDT; net return -47.8001%; hourly adverse-mark max DD -97.9772%; no SL/TP exits; liquidated=false.
- Candidate: final equity 357.183891 USDT; net return +257.1839%; hourly adverse-mark max DD -79.4088%; 84 SL exits; 393 TP exits; liquidated=false.
- Matched deltas: final equity +304.984027 USDT; net-return improvement +304.9840 percentage points; max-DD improvement +18.5684 percentage points; dual-gate=true versus same-3x control.
- Accounting reconciliation: true for both control and candidate (end equity equals initial + price PnL + funding PnL - fees - slippage within 0.02 USDT).
- Candidate regime net contributions: bull +183.988945 USDT; bear +514.311059 USDT; sideways -441.116113 USDT; unknown 0. Sideways losses remain a major weakness.
- Disposition: NOT PROMOTED. Despite beating the same-3x control on both relative metrics, absolute max DD of -79.4088% is unacceptable under the project's risk objective. No liquidation flag in this approximate simulator is not proof of real Binance liquidation safety.
- Important cross-leverage note: EXP-062's 1.5x SL30+TP10 in-sample result was 556.307540 USDT (+456.3075%, DD -57.6401%). EXP-063 at 3x is worse on both final equity and max DD than that 1.5x candidate. This is not a clean isolated leverage comparison because EXP-062 used asynchronous symbol insertion and its branch/artifact metadata has defects; EXP-063 corrected deterministic symbol order. Re-run matched 1.5x and 3x on the same corrected deterministic driver before drawing a firm leverage conclusion.
- Next required work: (1) rerun 1.5x SL30+TP10 with the corrected deterministic driver; (2) independently audit hourly adverse-mark DD, stop/target fill logic and position sizing; (3) chronological OOS validation with frozen parameters. Keep MEAFLOW-72 and archived MEAFLOW-52 unchanged.
- Artifact retained in Actions: `exp063-3x-sl30-tp10`, ID `15311751436`, SHA256 `b36a8154390e31acce19bd54d660e87119100e7dd032d5759cc073565532dda6`.


## EXP-064 — 1.5x SL30 + TP10 on unseen altcoins (REGISTERED)
- Isolated branch: `research/exp064-1p5x-unseen-coins`; created from EXP-063 research branch. Protected MEAFLOW-72 parent SHA remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`; MEAFLOW-72 and archived MEAFLOW-52 are unchanged.
- Question: does the fixed 1.5x + 30% position-margin ROE stop + 10% position-margin ROE target configuration transfer to tradable coins absent from the earlier 13-symbol universe?
- Tradable unseen universe: ARB, SUI, SEI, TIA, WIF, PEPE, JUP, ONDO (USDT perpetuals). BTCUSDT is loaded only as the causal 30-day market-regime benchmark and is excluded from trading.
- Data: official Binance Vision USD-M monthly fundingRate + 1h markPriceKlines; each symbol is loaded from its documented start month through 2026-10. The common test window starts at the first aligned funding event with at least 80% of the nine loaded symbols available.
- Initial equity 100 USDT; leverage 1.5x; 5 bp one-way commission + 2 bp one-way slippage; same regime policy as EXP-063 (bull both, bear short-only, sideways hold, unknown flat).
- Matched control: same 1.5x unseen-coin universe and costs, without SL/TP. Acceptance requires candidate net return AND hourly adverse-mark max DD to improve versus this same-universe control.
- Deterministic symbol insertion order is fixed. Missing pre-listing monthly archives are tolerated; the workflow aborts if any required symbol has insufficient data or common aligned events.
- Status at registration: workflow result pending. Result must be inspected before interpretation. This is an in-sample transfer test on previously unused symbols, not a future OOS test. Simulator retains hourly OHLC and approximate cross-margin/liquidation limitations.


### EXP-064 execution note — first run failed safely
- First GitHub Actions run `46265744105` failed before simulation because the requested Binance USD-M contract was incorrectly named `PEPEUSDT`; Binance Vision returned no monthly archives for that symbol. No result artifact was produced and no performance figures are reported from that run.
- Corrected the contract identifier to Binance's `1000PEPEUSDT` and re-triggered the isolated workflow. This is a data-symbol correction only; leverage, SL/TP, remaining universe, benchmark and comparison protocol are unchanged.


## EXP-064 — 1.5x SL30 + TP10 on unseen altcoins (COMPLETED; RESEARCH ONLY)
- Corrected workflow run: [46266824951](https://github.com/MeaAi/mea/actions/runs/46266824951), conclusion success; artifact ID `15312780732`; artifact SHA256 `49cdb7bf3245a34599a622b14008d5848e2750c86bab6b8b162bdb7ae141d122`.
- Branch: `research/exp064-1p5x-unseen-coins`; tested code commit `fae9d0ea860ffb87320206f1b6390527dc458433`; protected MEAFLOW-72 parent SHA remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Correct Binance USD-M contract for PEPE exposure is `1000PEPEUSDT`; first attempt using `PEPEUSDT` failed before simulation and produced no performance result.
- Period: 2024-01-20 16:00 UTC to 2026-10-31 16:00 UTC; common aligned funding event count 1,927; at least 8 of 9 symbols per event. Tradable symbols: ARB, SUI, SEI, TIA, WIF, 1000PEPE, JUP, ONDO; BTC is benchmark-only. All 8 alts were absent from the earlier 13-symbol EXP-063 tradable universe.
- Settings: 100 USDT initial equity; 1.5x; SL 30% and TP 10% position-margin ROE; 5 bp one-way commission + 2 bp one-way slippage; bull both sides, bear short-only, sideways hold, unknown flat.
- Matched control (no SL/TP): final equity 1.032459 USDT; net return -98.9675%; hourly adverse-mark max DD -99.9075%; 0 SL exits, 0 TP exits; liquidated=false.
- Candidate: final equity 144.990411 USDT; net return +44.9904%; hourly adverse-mark max DD -83.7352%; 32 SL exits, 135 TP exits; liquidated=false.
- Matched deltas: final equity +143.957952 USDT; net-return improvement +143.9579 percentage points; max-DD improvement 16.1723 percentage points; artifact dual-gate flag=true versus the same-universe 1.5x control.
- Candidate market-regime net contributions: bull -30.573504 USDT; bear +167.803276 USDT; sideways -92.239360 USDT; unknown 0. Sideways remains materially loss-making; bear regime generated nearly all net gains.
- Candidate symbol net contributions: ARB +26.833855; SUI -20.766657; SEI +17.085665; TIA +17.990662; WIF +58.843969; 1000PEPE +41.333707; JUP -7.309425; ONDO -89.021365 USDT. ONDO and SUI/JUP are material drags; WIF and ONDO contributed substantial absolute swings.
- Disposition: NOT PROMOTED. The candidate passes only the relative two-part gate against an extremely poor matched control, but absolute max DD -83.7352% is unacceptable. The result does not meet the project's practical risk objective and is not suitable for live trading or main-strategy promotion.
- Caveats: this is in-sample transfer to previously unused symbols, not future chronological OOS. Common window starts in Jan 2024 because the new universe did not have sufficient aligned data earlier. Hourly OHLC execution and static 0.5% maintenance-margin / 1% liquidation-fee proxy are approximate, not Binance's exact liquidation engine. Fixed 2 bp slippage has no market-impact model. No liquidation flag does not prove real exchange liquidation safety.
- Main MEAFLOW-72 and archived MEAFLOW-52 remain unchanged.


## EXP-065 — Binance USD-M Futures daily Top-10 Gainers / Top-10 Losers
- Branch: `research/exp065-binance-gainers-losers`; isolated from the EXP-064 research lineage. Protected MEAFLOW-72 parent remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Preregistration: `research/exp065_binance_gainers_losers_preregistration.md`.
- Strategy: at 00:00 UTC, rank eligible USDT-margined perpetual contracts by trailing 24h return; long top 10 and short bottom 10; enter at next available bar open; rebalance daily; 1.0x gross exposure, 50% long / 50% short; initial equity 100 USDT.
- Planned costs: 5 bp taker commission and 2 bp slippage per side; include historical funding.
- Critical data gate: EXP-064's fixed 8-alt universe is not a valid proxy for Binance's full historical Top-10 rankings. Historical contract membership/listing/delisting coverage must be audited before the definitive test. A current-contract-only universe is survivorship-biased and may only be labelled a preliminary proxy.
- Status: methodology registered; **performance simulation NOT RUN**. No final-equity, return, or drawdown figures exist yet. No claims of strategy profitability are made.
- Required next step: build and validate timestamped historical USD-M contract universe plus complete daily/hourly price and funding data; then run causally lagged rankings and report full costs, turnover and adverse-mark drawdown.
- Disposition: no promotion. MEAFLOW-72 main and archived MEAFLOW-52 remain unchanged.


## EXP-065 data-universe audit update — 2026-11-29
- GitHub Actions audit run: [46268500656](https://github.com/MeaAi/mea/actions/runs/46268500656), conclusion: success.
- Source: public Binance Vision USD-M monthly archive index.
- Enumerated 923 USDT-suffixed symbol directories; inspected all 923 successfully; 0 symbol inspection errors.
- All 923 had at least one monthly archive for each of daily klines, hourly klines, and fundingRate.
- Artifact: `exp065-universe-audit`, SHA-256 `8be7c27871ef7a276846da9db661bae3ef7ca21c566670c1d12193438d9a327a`.
- This confirms archive presence only. It does NOT yet establish exact contract-status timelines, continuous bar coverage, or absence of monthly gaps. The performance simulation has NOT been run.
- Do not interpret 923 as 923 simultaneously listed contracts. Eligibility must be timestamped from first available archive/bar and validated before each ranking.
- Protected MEAFLOW72 and archived MEAFLOW-52 remain unchanged; no promotion.


## EXP-065 — archived-universe Gainers/Losers executable pass (in progress)
- Performance simulator: `research/exp065_gainers_losers_sim.py`; workflow: `.github/workflows/exp065-gainers-losers-sim.yml`.
- Implementation commit: `8b4498b12931868fbc112d5d76e917baefbbd3be`; workflow commit: `9215fa6ed77fe5aaa3ac2149be2d776cc290e876`; trigger commit: `df7c3caeaea849c6dee606edc73b026f369a8b21`.
- GitHub Actions run: [46273397071](https://github.com/MeaAi/mea/actions/runs/46273397071), status observed: in progress.
- Method: daily top 10 trailing 24h close-to-close return long / bottom 10 short; signal uses only prior completed daily bars; execute at current UTC daily open; equal 5% equity weights per side; 1x gross; initial 100 USDT; 5 bp commission + 2 bp slippage per side; historical funding files applied where available.
- Period: 2025-01-01 to 2026-10-31.
- Important limitations of this first executable pass: archive presence is only a listing proxy, not verified historical exchangeInfo/perpetual status; DD is daily adverse OHLC, not hourly adverse mark; no random control in this pass. Results must not be compared directly to hourly-DD experiments.
- Final performance metrics: PENDING artifact and accounting review. No result figures are asserted yet.
- Protected MEAFLOW-72 and archived MEAFLOW-52 remain unchanged.


### EXP-065 executable pass — completed, INVALID / NOT ACCEPTED
- Corrected workflow run: [46283697040](https://github.com/MeaAi/mea/actions/runs/46283697040), conclusion: success; artifact ID `15321909825`; artifact SHA-256 `b5e9c67663b669e030fb75d013306c75ee44cefad8ae731e9ad7d94512c5ec14`.
- Tested code commit: `d9a11ede9acd4f04685b3c42621dc06cfad37205`. Runtime: 5,408.17 seconds (about 90.1 minutes).
- Period: 2025-01-01 through 2026-10-31; initial equity 100 USDT; 921 symbols discovered, 890 with daily data, 729 selected at least once; 667 ranking days; 666 executed daily rebalance intervals; average 20 holdings.
- Raw simulator output: final equity approximately -0.000000034 USDT; net return approximately -100.0000%; reported daily adverse-OHLC DD -693.8068%; BTC buy-and-hold reference 82.8686 USDT. These are raw output only and MUST NOT be treated as valid strategy performance.
- Accounting audit FAILED: the simulation allows portfolio equity to pass below zero without modeling Binance liquidation / margin closeout. Once equity becomes negative, the script calculates negative turnover, commission and slippage (reported turnover -255,948.75 USDT; fees -127.97 USDT; slippage -51.19 USDT), which is economically impossible. Therefore final equity, DD, cost totals and contributor ranking are invalid after the first insolvency event.
- Further limitations: this is an archive-universe proxy, not historical exchangeInfo-verified membership; adverse DD is daily OHLC, not hourly mark-price DD; no random control. Data errors list was empty but does not cure universe/market-microstructure limitations.
- Disposition: FAIL / INVALID MODEL — do not compare with MEAFLOW72 or EXP-060–064, do not promote, and do not use for live decisions. The workflow's green status means code execution and artifact upload completed, not that the simulation passed accounting validation.
- Required correction before rerun: implement cross-margin equity / maintenance-margin and liquidation mechanics that prevent equity going negative; stop opening/rebalancing when insolvent; ensure turnover, fees and slippage are nonnegative; add accounting invariants and a deterministic control; then rerun on the isolated branch. Main MEAFLOW-72 and archived MEAFLOW-52 remain unchanged.

## EXP-065 correction / rerun — 2026-11-29

- The first performance artifact was **invalid**: equity could pass below zero without liquidation; after insolvency the simulator generated negative turnover, fees and slippage. Its near-zero ending equity and -693.81% adverse drawdown are not accepted as valid strategy results.
- Corrective code commit: `ad6ad3721b5c9bacd232a5165ec8f4934e3666cc` on isolated branch `research/exp065-binance-gainers-losers`.
- Added portfolio-level cross-margin liquidation proxy: 0.5% maintenance margin against gross notional and 1.0% liquidation-fee proxy; conservative daily adverse-OHLC trigger; halt all further rebalances after liquidation; floor equity at zero.
- Added hard guards against negative turnover, commission and slippage, plus output accounting-invariant flags.
- These are explicit approximations, not Binance's exact historical symbol-specific maintenance-margin tiers or liquidation engine.
- Corrected workflow run: [46292937364](https://github.com/MeaAi/mea/actions/runs/46292937364) — completed successfully as a workflow, but its artifact was later found invalid because funding interval hours were parsed as funding rates; see the funding-parser correction section below.
- The rerun remains a daily-OHLC archive-universe proxy, not an hourly mark-price DD result or a verified historical exchangeInfo universe. A deterministic random-selection control is still outstanding and must be completed before treating the strategy comparison as decision-grade.
- MEAFLOW72 main and archived MEAFLOW-52 remain untouched. No promotion.


## EXP-065 — funding parser correction and 90-day smoke test (2026-11-29)

- Root cause found in Binance USD-M funding archive parser: CSV columns are `calc_time, funding_interval_hours, last_funding_rate`; the prior parser mistakenly treated column 2 (interval hours) as the funding rate. Corrected parser now reads column 3 (`last_funding_rate`), validates interval/rate bounds, tolerates header rows, deduplicates events, and records event counts and observed rate extrema.
- Funding-parser correction commit: `226080aed6579ba1860d9433b12f8bb27695b9b6`.
- A full-period run using the corrected parser was started: [46302247530](https://github.com/MeaAi/mea/actions/runs/46302247530), tested SHA `226080aed6579ba1860d9433b12f8bb27695b9b6`. At this ledger update it is still **in progress**; no verified final artifact/result is available.
- A 90-day smoke test was run for 2026-08-03 through 2026-10-31: [46302257234](https://github.com/MeaAi/mea/actions/runs/46302257234). The simulation itself completed, but the workflow exited failure because a validation gate incorrectly required at least 100 rebalances although a 90-day window yields 89 executed daily rebalances. This was a gate/configuration failure, not a simulator crash.
- Provisional raw smoke-test metrics (not accepted as a final strategy result): initial equity 100 USDT; final equity 467.530231 USDT; net return +367.5302%; daily adverse-OHLC max DD -30.2629%; turnover 51,478.7451 USDT; commission 25.9733 USDT; slippage 10.3893 USDT; funding PnL +23.4915 USDT; 11,071 funding events across 428 symbols; 90 ranking days / 89 executed rebalances; average holdings 20; BTC buy-and-hold final 121.9868 USDT; no liquidation under the proxy.
- The smoke-test output reported observed funding-rate minimum -0.02 and maximum +0.02. These unusually wide extrema require distribution/outlier inspection and validation against source rows before relying on the funding contribution.
- Accounting invariants in the smoke-test output were all true (equity, turnover, commission and slippage nonnegative). However, this alone does not validate the return compounding, ranking universe, funding series or execution model.
- The smoke-test drawdown is daily adverse-OHLC approximation, not hourly adverse mark-price DD; it is not directly comparable with MEAFLOW72 or EXP-060–064 hourly-DD results.
- The 90-day run's workflow gate was corrected from 100 to 80 minimum rebalances in commit `98f798b66f83e60c7a6bc762e42c00e341a50d8c`. This commit triggered a new workflow run: [46303162094](https://github.com/MeaAi/mea/actions/runs/46303162094), tested SHA `98f798b66f83e60c7a6bc762e42c00e341a50d8c`; it is **in progress** at this update.
- Status/disposition: EXP-065 remains **PROVISIONAL / NOT ACCEPTED / NOT PROMOTED**. Before accepting any result: verify funding-rate distribution and raw samples; inspect completed corrected full-period artifact; verify compounding, sizing, ranking causality, contract eligibility and missing-data handling; add a deterministic comparison/control; and use a risk metric comparable to the main strategy. The 923-symbol archive audit only proves archive presence, not continuous coverage or historical perpetual listing status.
- All EXP-065 work remains on `research/exp065-binance-gainers-losers`. Protected MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.


## EXP-065 critical audit finding — overlapping holding-period PnL (2026-11-29)

- During source review after the corrected-funding 90-day smoke test, a material execution/accounting defect was identified in the daily price-PnL calculation.
- The strategy rebalances at each UTC daily open, but the prior implementation calculated each day's price PnL from today's open through the **next day's close**. The following rebalance interval then started again at that next day's open. This overlaps holding intervals and double-counts part of the price movement.
- Therefore the 90-day smoke-test result (final equity 467.530231 USDT, +367.5302%, daily adverse-OHLC DD -30.2629%) is **INVALID for performance interpretation** and must not be used as evidence of profitability. Its workflow success only confirms execution and artifact upload.
- Fix commit: `315b1eb536c002baae75809eda9c3c8c806739ad` on isolated branch `research/exp065-binance-gainers-losers`. Long and short price PnL now exits at the next UTC daily open, matching the next daily rebalance. Daily adverse OHLC remains measured over the held UTC day.
- The full-period corrected-funding run [46302247530](https://github.com/MeaAi/mea/actions/runs/46302247530) was still running against the pre-fix SHA when checked; it must be discarded for performance conclusions even if it completes. Rerun only after the corrected code is committed.
- Next required gates: rerun the 90-day smoke test with the non-overlapping interval; audit funding-rate distribution and source samples (observed extrema +/-2% remain suspicious); verify equity compounding, turnover and funding timing; add a deterministic control; then run the full period. Do not begin SL/TP optimization until these base-model checks pass.
- EXP-065 remains **INVALID / NOT ACCEPTED / NOT PROMOTED** pending corrected reruns. MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.


## EXP-065 corrected 90-day smoke test — non-overlapping daily PnL (2026-11-29)

- Corrected code SHA: `315b1eb536c002baae75809eda9c3c8c806739ad`; workflow run [46303796253](https://github.com/MeaAi/mea/actions/runs/46303796253), conclusion: success; artifact ID `15327018112`; artifact ZIP SHA-256 `e4485720b0a661c5c5a74236cc25d78f388d9067b5483694845a066c94984f5f`.
- Period: 2026-08-03 through 2026-10-31; initial equity 100 USDT; 921 symbols discovered, 885 with daily data, 428 selected at least once; 90 ranking days; 89 executed daily rebalances; average 20 holdings.
- Corrected result: final equity **117.708626 USDT**; net return **+17.7086%**; maximum drawdown **-37.3664%** using daily adverse OHLC; no liquidation under the portfolio-level proxy.
- Costs and funding: turnover 20,494.5955 USDT; commission 10.3062 USDT; slippage 4.1225 USDT; funding PnL +8.2554 USDT across 11,071 funding events and 428 symbols.
- BTC buy-and-hold reference: final 121.986782 USDT (+21.9868%), higher than the strategy over this smoke-test window.
- Accounting output invariants passed (equity, turnover, commission and slippage nonnegative). The result remains **provisional**, not accepted: historical contract membership is an archive-presence proxy; maintenance margin/liquidation is approximate; DD is daily adverse OHLC rather than hourly mark DD; no deterministic equal-risk/random control yet.
- Funding rate extrema remain exactly -0.02 and +0.02. This is unusually wide and requires raw source-row inspection and distribution analysis; funding contribution is not yet fully validated.
- Decision: no promotion and no SL/TP grid yet. The 90-day result is positive but its -37.37% adverse daily drawdown is severe and it underperforms BTC buy-and-hold in this period. Need validate funding and compounding, add deterministic control, then rerun full historical period on the corrected non-overlapping code.
- Previous overlapping-interval result (467.530231 USDT, +367.53%) remains marked invalid and must not be cited as performance.
- MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.



## EXP-067 — Gainers/Losers 1.5x, SL30% ROE + TP10% ROE (COMPLETED; REJECTED)
- Isolated branch: `research/exp067-gainers-losers-1p5x-sl30-tp10`; run [46305552913](https://github.com/MeaAi/mea/actions/runs/46305552913), conclusion: success; artifact ID `15327668603`; artifact SHA-256 `4fa9af10d01930b7f62a320ced271e315d137750b874faaf2b39997e1650c8ac`.
- Tested period: 2026-08-03 through 2026-10-31 UTC; initial equity 100 USDT; daily top-10 trailing 24h gainers long / bottom-10 losers short; 89 daily rebalances; 885 symbols with daily data; 428 selected at least once.
- Settings: 1.5x gross exposure split equally long/short; 30% position-margin ROE SL and 10% position-margin ROE TP. At 1.5x, underlying price thresholds are approximately -20%/+6.6667% for longs (reverse for shorts). If both thresholds touched in a daily candle, SL is prioritized.
- Result: final equity **9.013285 USDT**; net return **-90.9867%**; daily adverse-OHLC maximum DD **-92.4147%**; 291 SL exits; 816 TP exits; no liquidation under the approximate portfolio-level proxy.
- Costs/funding: turnover 6,796.0349 USDT; commission 5.0559 USDT; slippage 2.0224 USDT; SL/TP exit costs 2.3191 USDT; funding PnL +2.4316 USDT across 11,071 events.
- Reference from EXP-065 same-window 1x corrected base: final equity 117.708626 USDT (+17.7086%), daily adverse-OHLC DD -37.3664%; BTC buy-and-hold final 121.986782 USDT (+21.9868%). The 1.5x SL/TP candidate materially underperforms both references on final equity and drawdown.
- Accounting invariants in artifact report nonnegative equity, turnover, commission and slippage. However, the model remains approximate: daily OHLC cannot determine intraday SL/TP order or gap fills; funding events on the UTC day are applied before daily stop/target detection and may be charged after an intraday exit; liquidation is a portfolio-level 0.5% maintenance-margin / 1% fee proxy, not Binance's symbol-specific engine; historical exchangeInfo contract membership is not verified; DD is daily adverse OHLC, not hourly mark-price DD.
- Artifact metadata defect: output labels the experiment as `EXP-065` despite being executed on the EXP-067 branch and containing the 1.5x/SL/TP settings. Record this as an artifact-label defect; the run branch and tested code are the authoritative identity.
- Disposition: **REJECTED / NOT PROMOTED**. The result loses approximately 91% of starting equity and has -92.41% daily adverse DD. Do not run parameter tuning on this implementation until exit/funding timing and accounting are audited. MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.


## EXP-067-AUDIT-V2 — corrected hourly replay (REGISTERED; RESULT PENDING)
- Isolated branch: `research/exp067-audit-hourly-v2`; created from the prior EXP-067 reporting branch. MEAFLOW72 main and archived MEAFLOW-52 remain untouched.
- New implementation: `research/exp067_audited_hourly.py`; workflow: `.github/workflows/exp067-audited-hourly.yml`.
- Code commit: `f750c1e0ba62e2250c198473aef15c152ebf28e5`; workflow commit: `12f240e50c74e1e6515131390693756071e6c11c`.
- Fixed short price-return arithmetic to use signed linear-contract PnL (short: (previous price - current price) / entry price); prior implementation incorrectly used open/close - 1.
- Replaced daily OHLC stop/target checks with hourly markPriceKlines high/low triggers and hourly trade-kline prices for approximate fills. SL takes precedence if both SL and TP are touched within the same hourly candle; gap-through stop/target uses the worse hourly open where applicable.
- Funding is read from the documented `calc_time,funding_interval_hours,last_funding_rate` schema and applied at its timestamp only while the position remains active. If a position exits in the same hourly candle as a funding timestamp, event order is unknowable from hourly bars; that funding event is skipped and counted as ambiguous rather than charged after exit.
- Hourly adverse drawdown is measured from mark-price hourly extremes; report labels this as hourly adverse-mark approximation, not exact tick-level DD.
- Same test settings retained: 2026-08-03 through 2026-10-31 UTC; initial 100 USDT; daily top-10 gainers long / bottom-10 losers short; 1.5x gross (0.75x each side); SL 30% ROE and TP 10% ROE; 5 bp commission and 2 bp slippage per side.
- Result: **PENDING**. Workflow file was added on the isolated branch; execution status and artifact must be verified before reporting performance. Do not infer a result from a successful code commit.
- Remaining model limitations: hourly OHLC cannot resolve intrahour ordering or exact fills; simplified 0.5% maintenance-margin proxy is not Binance's symbol-specific liquidation engine; historical contract eligibility is still inferred from archive presence rather than timestamped exchangeInfo; linear PnL/cost accounting remains a research approximation.
- Prior EXP-067 result (9.013285 USDT, -90.9867%, daily adverse DD -92.4147%) remains **unverified/invalid for decision-making** and must not be treated as the corrected result.
- No parameter optimization or promotion until this audited replay finishes and accounting/data checks pass.

- Final code refinement: commit `293dedc1363be693d5acbb52f97604e4b9e7fba3` adds explicit portfolio PnL reconciliation (initial equity + price PnL + funding - commissions - slippage - liquidation fee) and a <=0.02 USDT invariant. Workflow is configured to execute on pushes to this isolated branch; result remains pending artifact verification.


## EXP-067-AUDIT-V2 — first execution failed in accounting instrumentation (2026-11-29)
- Latest tested code SHA: `293dedc1363be693d5acbb52f97604e4b9e7fba3`; isolated branch: `research/exp067-audit-hourly-v2`.
- GitHub Actions run [46308255876](https://github.com/MeaAi/mea/actions/runs/46308255876), run number 2, conclusion: **failure**; job `simulate` ID `141488494163`.
- Data-loading and ranking stages completed: 921 symbols discovered; 90 ranking days; 428 symbols selected at least once. Intraday processing began and progressed through at least 1,200 position/hour events.
- Failure: `UnboundLocalError: cannot access local variable 'price_delta' where it is not associated with a value`, at `research/exp067_audited_hourly.py` line 181. The PnL-reconciliation instrumentation has a variable-initialization/scope defect.
- Artifact upload step was skipped; run has **no artifact**. Therefore no valid final equity, net return, max drawdown, trade counts, or accounting reconciliation result exists for this run.
- This is a **code execution failure**, not evidence of strategy loss or gain. Do not use the previous daily-OHLC -90.9867% result as the corrected result; it remains invalid/unverified for decisions due the previously documented short-PnL and timing defects.
- Required next action: fix and unit-test initialization/accumulation of `price_delta` (including both long and short paths and liquidation path); verify the accounting identity on small deterministic fixtures before rerunning the full 90-day hourly replay. Then verify workflow completion, artifact presence, data coverage and reconciliation delta.
- Settings remain: 2026-08-03 to 2026-10-31 UTC; initial 100 USDT; top-10 daily gainers long / bottom-10 losers short; 1.5x gross split 0.75x/0.75x; SL 30% ROE; TP 10% ROE; 5 bp commission and 2 bp slippage per side.
- No promotion or parameter tuning. MEAFLOW72 main and archived MEAFLOW-52 remain untouched.


## EXP-068 — 90-day Gainer/Loser SL-TP grid (RUNNING)
- Isolated branch: `research/exp068-sl-tp-grid-90d`, based on audited hourly replay SHA `712f6f018fd35abee310295ab96d569fdc104d95`. Protected MEAFLOW72 main and archived MEAFLOW-52 remain untouched.
- Period: 2026-08-03 through 2026-10-31 UTC; initial equity 100 USDT; daily top-10 gainers long / bottom-10 losers short; 1.5x gross exposure (0.75x long + 0.75x short); hourly mark-price stop/target triggers and hourly trade-kline approximate fills.
- Costs: 5 bp commission + 2 bp slippage per side; same funding treatment, accounting reconciliation and hourly adverse/favorable mark equity bound implementation as audited EXP-067-AUDIT-V2.
- Grid: SL ROE = 5%, 10%, 15%, 30%; TP ROE = 10%, 20%, 30%, 40%, 50%; 20 combinations. Each matrix job runs the same simulator with only SL/TP parameters changed; max parallel jobs = 4.
- Workflow: [46311136826](https://github.com/MeaAi/mea/actions/runs/46311136826), code/workflow head SHA `c41b09bd8a7de5b242361c75be006348fb54aeeb`. At registration, 4 jobs were running and all five PnL/accounting unit tests passed in each started job; remaining jobs queued.
- Results: PENDING. Do not report or rank parameter combinations until each artifact is downloaded and checked for accounting reconciliation <= 0.02 USDT and successful complete 90-day replay.
- Model limitations inherited from EXP-067-AUDIT-V2: hourly OHLC cannot resolve intrahour ordering or exact fills; SL prioritized if SL and TP both touched in one hourly candle; funding event skipped and counted as ambiguous if same-hour exit; 0.5% maintenance margin and 1% liquidation fee are portfolio-level proxies; historical contract eligibility is archive-presence proxy rather than timestamped exchangeInfo.
- No promotion before OOS validation. MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.


## EXP-068 — 90-day Gainer/Loser SL-TP grid (COMPLETED; ALL 20 ARTIFACTS AUDITED; REJECTED)
- Isolated branch: `research/exp068-sl-tp-grid-90d`; workflow run [46311136826](https://github.com/MeaAi/mea/actions/runs/46311136826), conclusion **success**; tested head SHA `c41b09bd8a7de5b242361c75be006348fb54aeeb`.
- All 20 matrix jobs completed successfully and uploaded 20 artifacts. Each artifact JSON was inspected. All 20 report the full period 2026-08-03 through 2026-10-31 UTC, 100 USDT initial equity, 1.5x gross exposure, 90 daily ranking/rebalance sessions, and the requested SL/TP ROE pair.
- Fixed conditions: daily top-10 trailing-24h gainers long / bottom-10 losers short; 0.75x gross long + 0.75x gross short; 5 bp commission + 2 bp slippage per side; hourly mark-price adverse/favorable extremes for SL/TP triggers; hourly trade-kline approximate fills; same funding timestamp handling and hourly adverse-mark DD calculation as audited EXP-067-AUDIT-V2.
- Accounting check: all 20 artifacts satisfy equity reconciliation (initial + price PnL + funding - commission - slippage - liquidation fee); largest absolute reconciliation residual across the grid is approximately `3.49e-13 USDT`, well below the 0.02 USDT tolerance. No proxy liquidation flag was raised in any combination.
- Results table (final equity USDT / net return / hourly adverse-mark maximum DD):

| SL ROE | TP ROE | Final USDT | Net return | Max DD |
|---:|---:|---:|---:|---:|
| 5% | 10% | 47.155761 | -52.8442% | -57.1429% |
| 5% | 20% | 37.085596 | -62.9144% | -67.1758% |
| 5% | 30% | 33.206649 | -66.7934% | -70.9203% |
| 5% | 40% | 36.688442 | -63.3116% | -68.5387% |
| 5% | 50% | 34.556547 | -65.4435% | -70.7748% |
| 10% | 10% | 43.917099 | -56.0829% | -60.0923% |
| 10% | 20% | 35.909362 | -64.0906% | -68.5530% |
| 10% | 30% | 34.069760 | -65.9302% | -70.9497% |
| 10% | 40% | 35.688557 | -64.3114% | -70.2806% |
| 10% | 50% | 33.405447 | -66.5946% | -72.5297% |
| 15% | 10% | 55.761983 | -44.2380% | -54.0601% |
| 15% | 20% | 37.571656 | -62.4283% | -68.2083% |
| 15% | 30% | 35.218049 | -64.7820% | -71.1157% |
| 15% | 40% | 38.434233 | -61.5658% | -69.9442% |
| 15% | 50% | 37.257534 | -62.7425% | -71.8597% |
| 30% | 10% | 57.782032 | -42.2180% | -58.7838% |
| 30% | 20% | 43.762167 | -56.2378% | -70.6790% |
| 30% | 30% | 42.182575 | -57.8174% | -72.9729% |
| 30% | 40% | 46.107715 | -53.8923% | -70.2227% |
| 30% | 50% | 44.219641 | -55.7804% | -73.5282% |

### EXP-068 interpretation and disposition
- Best final equity in this grid: SL30% / TP10% ROE = 57.782032 USDT, net -42.2180%, max DD -58.7838%.
- Least severe maximum drawdown: SL15% / TP10% ROE = -54.0601%, but final equity is only 55.761983 USDT (net -44.2380%).
- Worst final equity: SL5% / TP30% ROE = 33.206649 USDT, net -66.7934%.
- All 20 configurations lost money; all ended below the 100 USDT starting capital. No combination is a viable candidate and none is promoted.
- The best-performing parameter pair is still deeply negative and has severe drawdown. Do not select it merely because it ranks first within a uniformly losing grid.
- This is an in-sample 90-day window. The result does not establish a robust SL/TP optimum. Any further parameter research should first address the underlying Gainer/Loser signal's adverse performance and then use a frozen chronological OOS window.
- Model limitations: hourly OHLC cannot resolve intrahour event order or exact fills; SL is prioritized when SL and TP are both touched in one hourly candle; same-hour funding/exit ambiguity is skipped and counted; 0.5% maintenance margin and 1% liquidation fee are portfolio-level proxies, not Binance's symbol-specific liquidation engine; historical contract eligibility is an archive-presence proxy rather than timestamped historical exchangeInfo.
- Protected MEAFLOW72 main and archived MEAFLOW-52 were not modified. EXP-068 remains research-only / rejected.


## EXP-069 — single-extreme reversal, 1.5x, TP30, no SL (REGISTERED; RUNNING)
- Isolated branch: `research/exp069-extreme-reversal-1p5x-tp30-no-sl`; based on audited hourly simulator SHA `712f6f018fd35abee310295ab96d569fdc104d95`. Protected MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.
- Signal: each UTC day, rank the full eligible USDT perpetual universe by the previous completed daily candle return (prior close / preceding close - 1). SHORT only the single #1 gainer; LONG only the single #1 loser. Deterministic alphabetical tie-break.
- Position sizing: exactly one long and one short, each 0.75x current equity notional (1.5x combined gross exposure); initial equity 100 USDT. Daily rebalance at 00:00 UTC.
- Risk exits: **no stop-loss**. Take-profit is 30% position-margin ROE; at 1.5x this corresponds to approximately 20% favorable underlying price movement. TP triggers use hourly mark-price extremes; approximate fills use hourly trade-kline OHLC.
- Period/costs: 2026-08-03 through 2026-10-31 UTC; 5 bp commission + 2 bp slippage per side; funding-rate cash flows; same audited hourly replay and adverse-mark drawdown accounting inherited from EXP-067-AUDIT-V2.
- Workflow: [46314660454](https://github.com/MeaAi/mea/actions/runs/46314660454), latest tested code SHA `fd8fcd367a6ad481602e047425ec424821eceb86`; unit tests passed and 90-day replay is running at this ledger update. A second duplicate workflow [46314660456](https://github.com/MeaAi/mea/actions/runs/46314660456) was also triggered by the same code push; use the first completed audited artifact as authoritative.
- Initial two attempts failed before simulation: first due a missing quote in result metadata; second exposed an incorrect tie-break expectation in the unit test. Both defects were corrected. The current run passed all four signal/parameter tests before starting the replay. No performance result is available from the failed attempts.
- Result fields required: final equity, net return, hourly adverse-mark max drawdown, TP exits, stop exits (expected zero), liquidation proxy, funding/cost breakdown, and accounting reconciliation <= 0.02 USDT.
- Acceptance: compare only after artifact inspection. This is a single in-sample 90-day experiment, not proof of robust edge; do not promote from this result alone. Intrahour ordering/fills, simplified maintenance-margin proxy, and archive-presence listing history limitations remain.


### EXP-069 run audit and correction (2026-11-30)
- First full replay run [46314660454](https://github.com/MeaAi/mea/actions/runs/46314660454) completed the data loop but failed the workflow gate. The provisional output showed final equity 0, reported DD -131.1148%, liquidation proxy on 2026-08-08 after 6 complete rebalances, 5 TP exits, 0 stop exits, and reconciliation delta +16.76495 USDT. **This result is invalid and must not be treated as a valid performance result.**
- Root cause in the simulator: liquidation was checked only against end-of-hour equity, not adverse hourly mark extremes; the wallet could be driven below zero and then clamped without a collateral-loss reconciliation term. Consequently DD could print below -100%.
- Corrected code commit: `a696447a105ed1fa88f3353aa9d55bce528cf771`. New logic triggers the conservative liquidation proxy on adverse mark equity vs maintenance margin, caps wallet equity at zero, records loss beyond collateral separately, and includes that term in reconciliation. Adverse-mark drawdown is floored at -100%.
- Corrected replay is running under code SHA `a696447a105ed1fa88f3353aa9d55bce528cf771`; three equivalent workflow executions were triggered by the branch's overlapping workflow files: [46315556269](https://github.com/MeaAi/mea/actions/runs/46315556269), [46315556268](https://github.com/MeaAi/mea/actions/runs/46315556268), and [46315556235](https://github.com/MeaAi/mea/actions/runs/46315556235). Use one completed artifact only; duplicates are redundant.
- The corrected workflow's four unit tests passed before the replay started. Final performance remains pending until the corrected artifact is inspected and reconciliation is <= 0.02 USDT.


### EXP-069 corrected replay result — REJECTED (2026-11-30)
- Authoritative corrected-code run: [46315556269](https://github.com/MeaAi/mea/actions/runs/46315556269), code SHA `a696447a105ed1fa88f3353aa9d55bce528cf771`. Four unit tests passed; replay completed but workflow gate failed because it achieved only 6 complete daily rebalances (<80 required). The two overlapping runs [46315556268](https://github.com/MeaAi/mea/actions/runs/46315556268) and [46315556235](https://github.com/MeaAi/mea/actions/runs/46315556235) are duplicate executions, not independent samples.
- Corrected output: initial 100.00 USDT; final equity **0.00 USDT**; net return **-100.00%**; hourly adverse-mark max DD **-100.00%**; liquidation proxy **2026-08-08**; 6 rebalances; 5 TP exits; 0 SL exits (SL disabled); 1.5x gross (0.75x long + 0.75x short).
- Costs/accounting: turnover 1,300.588681 USDT; commission 0.838624 USDT; slippage 0.335449 USDT; funding PnL +0.086563 USDT; price PnL -139.563712 USDT; loss beyond collateral 40.651221 USDT; accounting reconciliation delta 7.82e-14 USDT (passes <=0.02 tolerance).
- BTC buy-and-hold comparator for same period: 121.986782 USDT. This is context only; strategy and benchmark have different risk profiles.
- Interpretation: this reversal hypothesis is decisively rejected under the tested settings. It liquidated within five days despite no stop-loss and a 30% ROE TP. Do not retest the same setup or promote it. The result is an adverse-mark hourly OHLC approximation, not exact Binance liquidation execution; 0.5% maintenance-margin proxy and hourly event-order limitations remain.
- The corrected replay's result is valid for the simulator's stated model even though the workflow exits nonzero: the nonzero exit is the intentional 80-rebalance completeness gate, not an accounting failure. The earlier -131.1% DD run remains invalid and superseded.
- Protected MEAFLOW72 main and archived MEAFLOW-52 were not modified. EXP-069 remains isolated and rejected.


## EXP-070 — liquid-winner continuation confirmation (REGISTERED; IMPLEMENTATION PENDING)
- Isolated branch: `research/exp070-liquid-winner-confirmation`; created from the rejected EXP-069 research branch. Protected MEAFLOW72 main SHA `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1` and archived MEAFLOW-52 remain untouched.
- Research rationale: academic evidence finds short-horizon momentum is more evident in large/liquid cryptoassets, while daily reversal is concentrated among illiquid assets; more recent work finds momentum is regime-dependent and strongest in persistent up markets. Sources: Zaremba et al. (2021), DOI `10.1016/j.irfa.2021.101908`; Dobrynskaya (2023), DOI `10.3905/jai.2023.1.189`; Hsieh et al. (2025), DOI `10.1016/j.frl.2025.108356`; Mercik et al. (2025), DOI `10.1016/j.irfa.2024.103809`.
- Hypothesis: among liquid USDT perpetuals, a top-10 prior-24h winner is a better long candidate when its prior-7d return is also positive. This deliberately tests continuation, not contrarian reversal. No loser shorts in this experiment.
- Universe/causality: use Binance Vision USD-M daily klines; eligible symbols require prior completed daily observations. Liquidity score = trailing 30-calendar-day median quote-asset volume, calculated only through the previous completed UTC day. Keep the top quartile of eligible symbols by this score. Signal at UTC day t uses the previous completed daily candle only: 24h return = close[t-1]/close[t-2]-1; 7d confirmation = close[t-1]/close[t-8]-1. Deterministic alphabetical tie-break.
- Candidate: from the liquid top-quartile universe, select up to 10 highest 24h-return symbols with positive 7d confirmation; long-only, equal-weighted, 1.0x gross exposure. If fewer than 10 qualify, distribute exposure equally across those that qualify; if none qualify, stay flat. Daily rebalance at 00:00 UTC.
- Matched control: same liquid top-quartile universe, same dates, 1.0x gross long-only, same costs/funding/execution, but select the top 10 by 24h return without the positive-7d confirmation. This isolates the incremental value of the 7d confirmation filter. Also report BTC buy-and-hold as context, not as the matched control.
- Window: 2026-08-03 through 2026-10-31 UTC, initial equity 100 USDT. Costs: 5 bp commission + 2 bp slippage per side; include funding cash flows. Use hourly markPriceKlines adverse extremes for DD and conservative stop-free liquidation stress; hourly trade-klines for approximate fills. Do not add SL/TP tuning in this experiment.
- Required outputs separately for candidate and control: final equity, net return, hourly adverse-mark max DD, rebalances, selected-symbol counts, turnover, commission, slippage, funding PnL, price PnL, liquidation proxy, accounting reconciliation (absolute residual <=0.02 USDT), and regime attribution (BTC trailing 30d return >+5% bull, <-5% bear, otherwise sideways). Record candidate-minus-control deltas.
- Acceptance: candidate must have both higher net return and less-negative hourly adverse-mark max DD than matched control; absolute DD must also be reviewed. No promotion from one in-sample window; a pass requires a frozen chronological OOS replay before any integration consideration.
- Critical limitations: Binance archive presence is only a proxy for historical contract eligibility; hourly OHLC cannot resolve intrahour ordering/exact fills; maintenance margin/liquidation fee are simplified portfolio-level proxies; same-hour funding/exit ambiguity must be skipped and counted; avoid look-ahead in liquidity and return features. Abort on insufficient daily coverage or fewer than 80 complete daily rebalances for either candidate/control.
- Implementation: `research/exp070_liquid_winner_confirmation.py`; unit tests: `research/test_exp070_liquid_winner_confirmation.py`; single-path workflow: `.github/workflows/exp070-liquid-winner-confirmation.yml`. Implementation committed on the isolated branch (workflow commit `9c1301ea9f1351a64d777d1b81ffc04aa80d96a9`; prior implementation commits `5fc7bb89c0061b72ba2cbc970ddf767393dbce62` and `6d5cb36a2f4723861ed8b2f60dba7e117f8a79d2`). The push should trigger one EXP-070 workflow; inspect its unit-test result, replay, artifact and accounting before accepting any figures. **First replay audit (2026-11-30):** two runs completed but failed the 80-day completeness gate; the earlier code run `46319604722` is superseded by corrected matched-ranking run `46319687413` (code SHA `7f4a2d1f13f8a285a5345952623d612a5ff18bae`). Four unit tests passed. The corrected run loaded daily data for 885 symbols and intraday data for 185 symbols, but only 62 complete daily rebalance sessions were available for both portfolios; no result artifact was uploaded because the gate failed. Provisional 62-session figures from the run log: candidate final **53.9143 USDT**, return **-46.0857%**, adverse-mark DD **-57.4526%**; matched control final **53.6053 USDT**, return **-46.3947%**, DD **-52.7713%**. Candidate-control: final equity +0.3089 USDT / return +0.3089 percentage points, but drawdown is **4.6814 percentage points worse**. Candidate turnover 8,629.55 USDT; fees 4.3417; slippage 1.7367; funding +2.1198; price PnL -42.1272; no liquidation proxy; reconciliation residual 1.35e-13 USDT. Control turnover 7,908.61; fees 3.9811; slippage 1.5924; funding +2.1408; price PnL -42.9619; no liquidation; residual -1.85e-13. These are **partial-window diagnostic figures only**, not an accepted 90-day result: 28 of 90 calendar sessions did not meet complete hourly coverage. Candidate fails the two-part acceptance criterion because DD is worse, even before the completeness failure. Do not promote. Regime attribution is not validated/published in this partial run. Need fix completeness/data coverage handling and audit simulator accounting/execution assumptions before rerunning. Protected MEAFLOW72 and MEAFLOW-52 remain untouched. Important implementation note: candidate/control are long-only 1.0x daily portfolios, rebalanced at 00:00 UTC; the simulator uses hourly trade closes for PnL and hourly mark adverse extremes for DD/liquidation proxy. Same-day hourly ambiguity and simplified liquidation assumptions remain.


### EXP-070 audit correction and coverage-diagnostic follow-up (2026-11-30)
- **Correction:** An earlier assistant summary transcribed incorrect provisional figures (53.9143 / 53.6053 USDT). Those values are superseded by the actual corrected workflow log for run [46319687413](https://github.com/MeaAi/mea/actions/runs/46319687413), code SHA `7f4a2d1f13f8a285a5345952623d612a5ff18bae`.
- Authoritative 62-session log figures: candidate final equity **47.579507 USDT**, net return **-52.420493%**, hourly adverse-mark max DD **-62.451806%**; matched control final equity **50.037187 USDT**, net return **-49.962813%**, DD **-55.684765%**. Candidate-control: **-2.457680 USDT**, **-2.457680 percentage points** net return, and **-6.767041 percentage points** DD (worse). Both portfolios had 62 rebalances; 4 unit tests passed; accounting residuals were below 1e-12 USDT. Workflow failed the required 80-session completeness gate; no artifact was uploaded. These figures are partial diagnostics, not an accepted 90-day result.
- The prior incorrect provisional figures in the EXP-070 entry above must not be used; this correction is authoritative.
- Follow-up code commit `35ce33c10a896de3242511a1934c3a6d9268977e` adds per-day, per-symbol missing hourly trade-kline and mark-price-hour counts to skipped-day diagnostics. It deliberately retains the conservative all-or-nothing day-skip behavior; no new performance result is implied. Inspect the diagnostic workflow log before changing missing-data execution semantics.
- Still unresolved: whether missing bars arise from incomplete archives, contract listing/delisting dates, or timestamp gaps; cross-day position carry; inconsistent funding event handling; and adverse/favorable intrabar ordering in DD. Do not infer that a position can be safely liquidated at a stale price. Protected MEAFLOW72 and MEAFLOW-52 remain untouched.


- Diagnostic implementation check: the first coverage-diagnostic push (`35ce33c10a896de3242511a1934c3a6d9268977e`) failed at import due to an escaped-newline syntax error before unit tests; no replay occurred. The syntax was corrected in `af30bc2337522c56ad47282d32c13dac49b9b703`. The corrected commit has not yet produced a GitHub Actions run, so the diagnostic code is **not yet runtime-verified**. Do not treat the coverage diagnostics as completed or use them to alter execution semantics until a successful test run is available.


### EXP-070 rank-eligibility diagnosis (2026-11-30)
- Audit of completed run [46321056754](https://github.com/MeaAi/mea/actions/runs/46321056754), job log, shows **4/4 unit tests passed**, but the replay failed its 80-rebalance gate with 62 rebalances. Crucially, both candidate and control returned `skipped_day_diagnostics: []`. Therefore the prior working hypothesis that 28 days were skipped due to missing hourly trade/mark bars is **not supported by this run**; do not repeat it as the cause.
- Code inspection shows `rebalances` increments only when the daily target list is non-empty. A day with no qualifying rank selection is not counted as a rebalance. This points to daily rank eligibility/selection, not proven hourly coverage failure, as the immediate cause of the 62 count.
- Added daily diagnostics to `make_ranks`: universe count, return-history coverage, full 30-day positive quote-volume coverage, eligible count, top-quartile count, positive 7-day confirmation count, and selected candidate/control counts, by date. Code commit `b071c39b89b5a141778199adb83740d269c5303a`.
- Updated unit tests for the diagnostic return contract in commit `55646d89252a6bace9db9ad07e5a5d216412acfd`. The corresponding Actions run [46321737322](https://github.com/MeaAi/mea/actions/runs/46321737322) has passed unit tests and is currently running the full replay; no new rank-eligibility result is yet confirmed.
- No performance or 90-day acceptance conclusion changes. Protected MEAFLOW72 and MEAFLOW-52 remain untouched.


### EXP-070 root-cause fix — prior-month liquidity history omitted (2026-11-30)
- Root cause identified by inspecting the actual loader: `load_daily()` filters for `START - 35 days`, but `months()` downloaded only months from August 2026 onward. The required July 2026 daily archive was therefore never loaded. The first 28 signal dates (2026-08-03 through 2026-08-30) lacked the full trailing 30 completed daily quote-volume history, so both candidate and control had empty rankings. This explains the 62/90 count; it was not an hourly-bar gap.
- Fix committed on the isolated EXP-070 branch: `months()` now begins with the month containing `START - 35 days` (July 2026). No signal, portfolio sizing, execution, or risk rule was changed.
- Added a unit test asserting the loader includes July 2026 and runs through October 2026. Existing rank/pnl tests remain.
- Source fix commit: `08d34e3efd4440aa162c0fc3273d76b71108c74a`; test commit: `77e13ef50630807e10f35afe65d4a25c4b68f9e4`.
- New replay status: pending GitHub Actions after the test commit. Do not treat the 90-day result as verified until the workflow completes, artifacts are inspected, daily rebalances meet the 80-day gate, and accounting reconciles.
- This supersedes the earlier unresolved rank-eligibility explanation: missing prior-month daily history is the identified cause. It does not retroactively validate the earlier 62-day performance as a complete 90-day result.
- Protected MEAFLOW72 and archived MEAFLOW-52 were not modified.

- Test correction: the earliest archive month is June 2026 (because the loader's conservative data filter begins at `START - 35 days`, i.e. 2026-06-29), not July. The first assertion expected July and failed before replay in run [46423064918](https://github.com/MeaAi/mea/actions/runs/46423064918); this was a test expectation error, not a source/runtime failure. Corrected to June in commit `2663e6c51e20da562ca39eb56730401f513ca845`. The source-fix replay [46423041787](https://github.com/MeaAi/mea/actions/runs/46423041787) passed the four tests that existed at its commit and is running the full replay; await artifact audit.


## EXP-071 — spot/perpetual basis cross-section (REGISTERED; DATA COVERAGE DIAGNOSTIC PENDING)
- Isolated branch: `research/exp071-spot-perp-basis`; derived from the EXP-070 research branch. Protected MEAFLOW72 main SHA `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1` and archived MEAFLOW-52 are untouched.
- Research basis: Chi et al. (2023), *Journal of Futures Markets*, DOI `10.1002/fut.22425`, report that high-basis futures outperform low-basis futures in a daily long-short cross-section; basis is stronger than momentum and the premium weakens at longer holding periods. Cao, Zhai & Luo (2024), *Journal of Futures Markets*, identify basis and price-volume factors as key explanatory factors for perpetual futures returns.
- Signal: prior completed UTC daily basis = spot close / USD-M perpetual close - 1. Long top 3 basis symbols; short bottom 3. Daily rebalance at UTC 00:00. 1.0x gross exposure (0.5x long + 0.5x short), equal weight within each leg.
- Universe: fixed 13 major USDT pairs (BTC, ETH, SOL, BNB, XRP, ADA, DOGE, LTC, BCH, LINK, AVAX, DOT, TRX). Matched control: deterministic date-specific pseudo-random 3-long/3-short selection from the same aligned universe, same gross exposure, execution and costs.
- Window: 2026-08-03 through 2026-10-31 (90 calendar days); initial 100 USDT; 5 bp commission + 2 bp slippage per side; funding cash flows; hourly trade-kline PnL and hourly mark-price adverse-DD/liquidation proxy. Acceptance requires higher final equity AND less-negative hourly adverse-mark max DD than the matched control; at least 80 complete daily rebalances; accounting residual <=0.02 USDT.
- Implementation: `research/exp071_spot_perp_basis.py`; tests `research/test_exp071_spot_perp_basis.py`; workflow `.github/workflows/exp071-spot-perp-basis.yml`.
- Unit tests: 5/5 passed in run [46426432874](https://github.com/MeaAi/mea/actions/runs/46426432874) after correcting the expected UTC date in the microsecond timestamp test.
- Data-loader discovery: official Binance Spot archives use microsecond open-time timestamps from 2025-01-01 onward, unlike USD-M futures kline archives which use milliseconds. Spot parser was updated to branch by timestamp magnitude and unit-tested. Source: Binance's official public-data README (https://github.com/binance/binance-public-data).
- Initial diagnostic runs that produced zero or incomplete spot/perpetual pairs are invalid no-trade diagnostics and are superseded. The Spot timestamp parser was corrected for microseconds; the final verified monthly-archive replay and an independent REST-klines replay both loaded 92 spot daily rows per symbol (2026-08-01 through 2026-10-31), completed 90/90 candidate and control rebalances, and produced identical metrics.
- Authoritative monthly-archive workflow: [run 46426695578](https://github.com/MeaAi/mea/actions/runs/46426695578), code SHA `7f58c5b52661ec9da4e7346551684beda4168b24`, artifact `15380458715`. Independent REST-source replay: [run 46426876829](https://github.com/MeaAi/mea/actions/runs/46426876829), code SHA `9d5a5c16741bd796103eeb8a5137daacf7431b16`, artifact `15381771807`. Both completed successfully; all 5 unit tests passed; results match to floating-point precision.
- Final result: candidate 108.238404 USDT (+8.2384%, hourly adverse-mark DD -11.0036%); matched deterministic random control 92.197606 USDT (-7.8024%, DD -15.9967%). Candidate-minus-control: +16.040798 USDT / +16.0408 percentage points return; DD 4.9931 percentage points less negative. Dual numerical gate passed. Each portfolio had 90 rebalances and 540 symbol-days; no liquidation proxy; accounting residuals <4e-13 USDT. Regime attribution, detailed cost breakdown and caveats are in the completed result section below. This is an in-sample research candidate only, not promoted; chronological OOS validation is mandatory.
- Known model limitations: fixed 13-coin universe rather than a point-in-time historical universe; daily-close signal and hourly OHLC execution approximations; intrahour order/fill uncertainty; 0.5% maintenance margin and 1% liquidation fee are portfolio-level proxies. No promotion or integration without chronological OOS validation.


### EXP-071 — final audited 90-day result (2026-11-30; RESEARCH CANDIDATE, NOT PROMOTED)
- Authoritative archive-based run: [46426695578](https://github.com/MeaAi/mea/actions/runs/46426695578), artifact ID `15380458715`, tested source SHA `7f58c5b52661ec9da4e7346551684beda4168b24`. Independent replay using Binance public Spot REST klines: [46426876829](https://github.com/MeaAi/mea/actions/runs/46426876829), artifact ID `15381771807`, tested source SHA `9d5a5c16741bd796103eeb8a5137daacf7431b16`. Both workflows succeeded and all 5 unit tests passed; both artifacts match to floating-point precision.
- Data coverage: all 13 fixed symbols had 92 Spot daily rows each (2026-08-01 through 2026-10-31); all 90 signal days had 13 aligned spot/perpetual pairs; 90 candidate and 90 control rebalances; zero skipped days. Signal uses the prior completed UTC daily close; execution uses hourly futures trade/mark klines.
- Candidate (high spot/perpetual basis long, low basis short): final equity **108.2384038621 USDT**; net return **+8.2384038621%**; hourly adverse-mark max DD **-11.0035887382%**; turnover 10,566.399343 USDT; commission 5.337357; slippage 2.134943; funding PnL +0.480051; price PnL +15.230652; 1,620 funding events; no liquidation proxy; accounting residual `-1.56e-13 USDT`.
- Matched deterministic random control (same 13-symbol universe, 3 long + 3 short, 1x gross): final equity **92.1976058482 USDT**; net return **-7.8023941518%**; hourly adverse-mark max DD **-15.9966693838%**; turnover 13,440.372023 USDT; commission 6.766317; slippage 2.706527; funding PnL -0.025691; price PnL +1.696141; 1,620 funding events; no liquidation proxy; accounting residual `-3.41e-13 USDT`.
- Matched deltas: final equity **+16.0407980139 USDT**; net return **+16.0407980139 percentage points**; max DD **4.9930806456 percentage points less negative**. The experiment passes the registered two-part numerical gate versus this control.
- Regime attribution (portfolio PnL contribution, USDT): candidate bull (56 days) **+11.554811**, bear (4 days) **+3.679795**, sideways (30 days) **-6.920382**. Control bull **-4.833004**, bear **-0.398004**, sideways **-2.506802**. The 4-day bear sample is too small for a robust bear-regime inference; sideways remains negative.
- Disposition: **PROMISING RESEARCH CANDIDATE ONLY; NOT PROMOTED**. This is a single 90-day in-sample window and the control is deterministic pseudo-random, not a market benchmark. Before any integration consideration, freeze the signal and run chronological out-of-sample periods with the same costs and accounting audit; also test sensitivity to the fixed 13-symbol universe and basis definition.
- Limitations: fixed major-coin universe (not point-in-time historical exchangeInfo membership); daily basis signal and hourly OHLC execution/marking; intrahour event ordering and exact fills cannot be reconstructed; 0.5% maintenance margin and 1% liquidation fee are portfolio-level proxies, not Binance's exact liquidation engine. No liquidation proxy does not establish live liquidation safety. Protected MEAFLOW72 and archived MEAFLOW-52 remain unchanged.


## EXP-072 — EXP-071 basis vs frozen MEAFLOW72 (COMPLETED; REJECTED)
- Isolated branch: `research/exp072-basis-vs-meaflow72`; derived from EXP-071 research branch. Protected MEAFLOW72 snapshot `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1` was not modified.
- Final tested commit: `c7f5946f7e16b2d8278ba6b34fc5d4d2bfe2e059`. Report: [EXP072_FINAL_RESULT_2026-11-30.md](EXP072_FINAL_RESULT_2026-11-30.md).
- GitHub Actions run [46428339097](https://github.com/MeaAi/mea/actions/runs/46428339097) succeeded; 4/4 unit tests passed; full replay and artifact upload succeeded. Artifact ID `15382836940`; SHA256 `8b511796991bc7a9105ae02f15a57902bfb5a89d5c65a09d09c41789927b2f43`.
- First run [46428195369] had correct simulation metrics but failed the post-run completeness check because the gate incorrectly required at least 70 rebalances from MEAFLOW72, which is a weekly/regime-triggered strategy. Corrected the gate only (basis >=80 daily rebalances; MEAFLOW72 >=10 weekly/regime rebalances); no strategy logic changed. Corrected run completed successfully.
- Period: scored 2026-08-03 through 2026-10-31 UTC (90 days); MEAFLOW72 flat warm-up 2026-07-27 through 2026-08-02 to satisfy its 7-day lookback and begin scoring on Aug 3. Initial capital 100 USDT; same fixed 13 USDT pairs; 1x gross; 5 bp commission + 2 bp slippage per side. Both use hourly USD-M markPriceKlines for PnL and adverse-mark DD.
- MEAFLOW72 frozen settings: 7-day funding-score lookback; 7-day and regime-change rebalance; bottom 20% funding-score longs / top 20% shorts; bull both legs, bear short-only, sideways hold-existing, unknown flat.
- Basis settings: prior completed daily spot/perpetual basis; long top 3 / short bottom 3; 0.5x per leg; daily rebalance.
- MEAFLOW72: final equity **119.845984 USDT**, net return **+19.8460%**, max DD **-8.8677%**, 22 rebalances, no liquidation proxy. Price PnL +20.529026; funding +0.605685; fees 0.920520; slippage 0.368208 USDT.
- Basis: final equity **108.006328 USDT**, net return **+8.0063%**, max DD **-11.0411%**, 90 rebalances, no liquidation proxy. Price PnL +14.990262; funding +0.479600; fees 5.331096; slippage 2.132438 USDT. Basis accounting residual approximately 1.14e-13 USDT; MEAFLOW72 accounting reconciliation difference <0.02 USDT.
- Basis minus MEAFLOW72: final equity **-11.839656 USDT**; net return **-11.8397 percentage points**; DD **2.1734 percentage points worse**. Strict dual gate **FAIL**.
- Regime net contribution (USDT): MEAFLOW72 bull +14.460290, bear -5.339527, sideways +10.725221; basis bull +11.478787, bear +3.631678, sideways -7.028479. Basis' major weakness in this window is sideways performance; daily turnover/costs were materially higher.
- Interpretation: EXP-071's earlier pass versus deterministic random control did **not** translate into superiority over MEAFLOW72. Do not integrate basis into MEAFLOW72. Main strategy and archived MEAFLOW-52 remain unchanged.
- Limitations: hourly OHLC cannot resolve intrahour fills/event ordering; liquidation assumptions are simplified proxies; basis funding event accounting is interval-based while MEAFLOW72 applies funding at settlement before same-timestamp rebalance; daily vs weekly/regime cadence differs by design; one 90-day window is not pristine forward OOS.
- Next research lead: unsigned price-volume characteristics (including nonlinear/U-shaped relation) from Luo (University of Edinburgh thesis, 2024) and Cao, Zhai & Luo (Journal of Futures Markets, 2024). Do not retest signed price-volume imbalance as a new idea because it overlaps with already-tested OBI/OFI/order-flow. First verify precise unsigned PV formula, then test a standalone diagnostic and incremental value over frozen MEAFLOW72; no promotion without chronological OOS and the dual gate.


## EXP-073 — unsigned price-volume factor (LITERATURE REVIEW / PRE-REGISTERED; NOT YET TESTED)
- Research note: [EXP073_RESEARCH_NOTE_unsigned_price_volume.md](EXP073_RESEARCH_NOTE_unsigned_price_volume.md). No strategy code or MEAFLOW72 settings changed.
- Primary literature: Pengfei Luo, University of Edinburgh PhD thesis (2024), Chapter 3; related peer-reviewed article Yi Cao, Jia Zhai & Pengfei Luo, *Journal of Futures Markets* (2024).
- Exact paper variable from Table 23: `Mean(Price-Volume) (L*3,0)` = log mean of 8-hour price multiplied by volume over the previous L days; 3 eight-hour contracts per day; portfolios rebalanced every 8 hours. Formation horizons in the paper include 1, 7, 14, 21, 28, 56, 112, 350, 700 days.
- The paper reports nonlinear/U-shaped cross-sectional effects for unsigned price-volume; low-PV vs high-PV and low-PV vs second-highest-PV spreads are significant for multiple horizons. Raw volume and scaled volume are weaker. Signed price-volume imbalance is a separate taker-flow-like measure.
- Project exclusion: do not repeat signed price-volume imbalance / taker imbalance / OBI / OFI because these overlap with prior order-flow experiments. EXP-073 is limited to unsigned PV.
- Pre-registered operational feature: `log(mean(close_8h * base_volume_8h))` from completed Binance USD-M 8h candles strictly before each signal time; lookbacks 1, 7 and 28 days. Initial candidate portfolios: low PV quintile long / high PV quintile short (1-5) and low PV quintile long / second-highest PV quintile short (1-4). Same 13 major pairs, 1.0x gross, 100 USDT, 5 bp fee + 2 bp slippage per side, funding included.
- Required direct comparator: frozen MEAFLOW72, plus matched random control; same 90-day window, costs, mark-price PnL and hourly adverse DD. Strict dual gate remains net return higher AND DD less negative than MEAFLOW72. This remains only a research hypothesis until actually tested.
- Limitations to resolve before running: 13 symbols create thin quintile portfolios; point-in-time listing eligibility and survivorship bias; exact 8h price-volume proxy; no-lookahead rolling windows; event-ordering at 8h funding/rebalance boundaries. No promotion from one in-sample period.


## EXP-073 — unsigned price-volume cross-sectional test (COMPLETED; REJECTED)
- Branch: `research/exp073-unsigned-price-volume`; isolated research branch only. Protected MEAFLOW72 main snapshot `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1` unchanged.
- Literature verification: Luo, *Three Essays on Futures Expected Returns: From Dated Futures to Perpetual Futures*, University of Edinburgh PhD thesis (2024), Chapter 3, Table 23 / Table 28; related peer-reviewed Cao, Zhai & Luo, *Journal of Futures Markets* (2024). Table 23 defines Mean(Price-Volume) as log mean eight-hour price times volume over previous L days; three rolling 8h contracts/day; rebalance every 8h. Table 28 reports non-monotonic negatively U-shaped cross-sectional relation: Q1 low PV earns strong returns and Q4 (second-highest PV) is often weakest. Signed PV imbalance has a separate monotonic relation and was excluded as overlapping prior OBI/OFI/order-flow work.
- Final GitHub Actions run [46432746758](https://github.com/MeaAi/mea/actions/runs/46432746758) succeeded; unit tests 4/4 passed; full replay and artifact upload succeeded. Tested source SHA `b2130497b5b2fe422c6195d9eff2f8e81499d3fe`; artifact ID `15385985636`; SHA256 `abb4f191856b01c368e32bc207819e629e36d4bcf83238f163dde561739d8308`. Report: [EXP073_FINAL_RESULT_2026-11-30.md](EXP073_FINAL_RESULT_2026-11-30.md).
- Period: 2026-08-03 00:00 UTC to 2026-11-01 00:00 UTC (90 days); 100 USDT start. Feature warm-up 28 days; frozen MEAFLOW72 comparator had its separate 7-day flat warm-up and first scoring/rebalance on Aug 3. Same fixed 13 USDT perpetuals; 1.0x gross; 5 bp commission + 2 bp slippage per side; funding included.
- Operational feature proxy: aggregate eight complete Binance USD-M hourly klines into an 8h bar; compute `log(mean(close_8h * summed_base_volume_8h))` over prior L completed days. Signals use bars ending <= rebalance timestamp. This is a close-times-volume proxy, not an exact replication of authors' price construction.
- Portfolios: low-PV Q1 long 0.5x gross; either highest-PV Q5 short or second-highest-PV Q4 short; equal weight within legs; rebalance every 8h. Lookbacks 1, 7, 28 days. All six variants had 270/270 valid signal intervals and 13/13 eligible symbols per interval. Quintile sizes only 2-3 coins, a significant limitation.
- Frozen MEAFLOW72: final **119.845984 USDT**, net **+19.8460%**, max DD **-8.8677%**, 22 rebalances, no liquidation proxy.
- Results table (final equity / net return / hourly adverse-mark DD):
  * 1d Q1-Q5: **96.997411 / -3.0026% / -13.8906%**.
  * 1d Q1-Q4: **98.743584 / -1.2564% / -15.2370%**.
  * 7d Q1-Q5: **98.031705 / -1.9683% / -13.2789%**.
  * 7d Q1-Q4: **102.824822 / +2.8248% / -13.4181%**.
  * 28d Q1-Q5: **92.979570 / -7.0204% / -14.4229%**.
  * 28d Q1-Q4: **96.251221 / -3.7488% / -14.6128%**.
- Best PV candidate was 7d Q1-Q4: final 102.824822, +2.8248%, DD -13.4181%. Versus MEAFLOW72 it was 17.021162 USDT lower, +17.0212 percentage points lower net return, and DD 4.5504 pp worse. **All six fail the strict dual gate.**
- Best candidate accounting: price PnL +3.062680, funding +0.591771, fees 0.592592, slippage 0.237037 USDT; residual 5.68e-14 USDT. Candidate turnover ranged 403.92–4,153.24 USDT. No candidate liquidation proxy; this does not prove live safety.
- Caveats: only 13 symbols means 2-3 symbols per quintile; one 90-day in-sample window; operational close*base-volume proxy not exact author variable; hourly mark OHLC execution/adverse-DD approximation; static 0.5% MMR / 1% liquidation fee proxy.
- Disposition: REJECT all six variants; do not add unsigned PV to MEAFLOW72. Do not retest signed PV imbalance / taker-flow / OBI / OFI. Main MEAFLOW72 and archived MEAFLOW-52 untouched.
- Next research step: only revisit unsigned PV after building point-in-time eligible wider universe and continuous data coverage. EXP-065's 923-symbol archive-presence audit is not enough to establish historical listing eligibility or complete bar history; build and validate timestamped listing/contract eligibility and data coverage before a wider-universe replay. No promotion without chronological OOS and the strict dual gate.


## EXP-074 — point-in-time USD-M universe and monthly archive continuity (REGISTERED; AUDIT RUN PENDING)
- Isolated branch: `research/exp074-point-in-time-universe-audit`; based on completed EXP-073 research lineage. Protected MEAFLOW72 SHA `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`; MEAFLOW72 and archived MEAFLOW-52 remain untouched.
- Preregistration: `research/EXP074_point_in_time_universe_audit_preregistration.md`.
- Implementation: `research/exp074_point_in_time_universe_audit.py`; workflow: `.github/workflows/exp074-point-in-time-universe-audit.yml`.
- Motivation: EXP-065 enumerated 923 USDT-suffixed archive directories and confirmed at least one daily, hourly, and funding archive per inspected symbol, but it did not verify month-by-month archive continuity or exact historical listing/delisting status.
- EXP-074 records all observed YYYY-MM archive keys separately for daily klines, hourly klines, and fundingRate; reports missing months between each dataset's first and last archive; computes a conservative archive-first-observed month proxy; and emits deterministic sorted symbol/month coverage.
- Important terminology: archive-first-observed month is NOT an official Binance listing timestamp or exchangeInfo status history. Monthly archive continuity does NOT prove intramonth candle continuity or valid OHLCV. The audit alone cannot authorize a strategy backtest.
- Acceptance: inspect at least 95% of enumerated prefixes; report all errors and missing months; no duplicate symbols/months; no silent dropping of partial symbols. Performance simulation is explicitly disabled.
- Status at registration: source and workflow committed; GitHub Actions result/artifact not yet verified. No performance figures exist. No candidate is promoted.

- Initial GitHub Actions execution: [run 46433893888](https://github.com/MeaAi/mea/actions/runs/46433893888), tested workflow/source commit `90f714f74b31fc974d8b4f4723552092d6b3e34b`; observed status: in progress. Artifact and counts are not yet available; do not infer results from a running job.

- Final verified result: workflow succeeded, 918/918 symbol prefixes inspected (100%), 0 errors. All 918 had at least one monthly archive in each dataset; 914/918 had no internal missing month in any dataset. All 918 had at least one common daily/hourly/funding month, but overlap ranged from 1 to 82 months.
- Archive totals: daily 23,108; hourly 23,108; fundingRate 21,818. October 2026 coverage: daily/hourly 887 symbols each; funding 761.
- Funding gaps: BNTUSDT (2021-05 to 2023-07), BTCSTUSDT (2022-01), LITUSDT (2025-07 to 2025-11), MDTUSDT (2025-07 to 2026-09).
- Interpretation: inventory scan only; monthly archive presence is not proof of historical listing status, intramonth candle continuity, or valid funding/candle rows. USDT-suffix filter can include non-crypto/tokenized-equity instruments. Some symbols have only one month of three-way overlap; not enough for multi-year testing.
- Decision: technical scan threshold passed, but no performance simulation and no promotion. Next: crypto/non-crypto classification, historical contract-status metadata, and exact hourly candle/funding timestamp validation before any wider-universe backtest.
- Final report: `research/EXP074_FINAL_RESULT_2026-11-30.md`; workflow `46433893888`; artifact `15386117255` SHA256 `7ce403174e12c09aa7ffd4ca1aa1ccfc525a768090735f40ec4fc2155033f01b`.

## EXP-075 — historical contract classification and hourly archive validation (IN PROGRESS; DATA AUDIT ONLY)
- Isolated branch: `research/exp075-contract-classification-hourly-validation`, based on EXP-074 final ledger commit `d1282b690a9d445fb3038aa74ecdd859a9047ee3`.
- Protected MEAFLOW72 SHA remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`; MEAFLOW72 and archived MEAFLOW-52 are not modified.
- Question: can the 918-symbol USDT-suffixed Binance USD-M archive inventory be classified as crypto/non-crypto and validated against actual hourly rows without claiming survivorship-free historical membership?
- Preregistration: `research/exp075_contract_classification_hourly_validation_preregistration.md`.
- Implementation: `research/exp075_contract_classification_hourly_validation.py`; workflow: `.github/workflows/exp075-contract-classification-hourly-validation.yml`.
- Official Binance USD-M `/fapi/v1/exchangeInfo` is documented to expose current `contractType`, `status`, `onboardDate`, `underlyingType`, and `underlyingSubType`; see Binance developer docs. However, the first GitHub Actions attempt was blocked with HTTP 451 from the runner. No official current symbol metadata or onboardDate values were inferred from that failed request.
- The script was revised to preserve this access failure explicitly and independently inspect actual 1h kline ZIP/CSV rows for Aug, Sep, and Oct 2026 across the EXP-074 archive symbol inventory. This is recent data-quality validation only, not proof of 2023–2026 completeness.
- Initial run `46441613330` failed at exchangeInfo access (HTTP 451) before any artifact. Corrected fallback runs: `46441803950` and `46441858889`; status pending at ledger update time. These duplicate runs were triggered by sequential commits; do not treat them as independent experiments.
- Performance simulation: NOT RUN. No final equity, net return, or drawdown exists for EXP-075.
- Historical-universe acceptance remains blocked until official contract metadata / historical delisting timelines are available. Archive presence and recent hourly candle integrity alone do not establish a point-in-time complete universe.
- No candidate promoted. MEAFLOW72 and MEAFLOW-52 remain unchanged.


### EXP-075 first completed audit and correction (2026-11-30)
- Corrected fallback workflow run [46441858889](https://github.com/MeaAi/mea/actions/runs/46441858889) succeeded; artifact `15391075241` (SHA256 `6ded21aaabf466c416dd443b058224b9e05bc9cb0743db192f02873302b2e89d`). Duplicate run `46441803950` / artifact `15389986489` is redundant, not an independent sample.
- Actual archive inventory in this run: 923 symbols; 2,769 requested monthly checks (Aug–Oct 2026); 2,594 archives present and 175 missing. Binance official `/fapi/v1/exchangeInfo` remained inaccessible from the runner (HTTP 451), so all 923 classifications are unresolved; current contract type/status/onboardDate and historical listing status must not be inferred.
- Initial parser defect: every present monthly CSV's header row was counted as one bad-numeric row (2,594 total). The 36,930 "missing expected hours" also cannot be interpreted as genuine gaps because `onboardDate` was unavailable and the validator incorrectly expected data from the first day of each month for contracts that may have launched later. The 175 missing archives were also included in the parse-error counter. Thus the initial `all_present_hourly_archives_clean=false` is not a valid clean/unclean verdict for actual candle rows.
- Code correction committed to this isolated branch: `7605d5314810370094152fe217e4f1fa05bf8be7`. It explicitly skips the documented `open_time` CSV header, counts missing archives separately from parse errors, and prevents invalid numeric rows from entering timestamp coverage. **The corrected run is not yet verified**; await the resulting Actions artifact before making a candle-integrity claim.
- Even after parser correction, the historical-universe gate remains FAIL until authoritative contract classification and historical eligibility/delisting timelines are available. EXP-075 is a data audit only; no strategy simulation, final equity, return or drawdown exists.
- Next: inspect the corrected rerun; separately source authoritative contract metadata/history or retain a conservative crypto-only point-in-time universe. Do not launch a wider-universe performance backtest from archive presence alone. Protected MEAFLOW72 and archived MEAFLOW-52 remain unchanged.

- Follow-up correction commit: `8acf21941f6bba2f520ea8349e5eff70c0987c58`. When official `onboardDate` is unavailable, expected-hour checks now begin at the first observed archive row and explicitly mark leading-month coverage as unverifiable; this avoids treating pre-listing hours as missing. This is intentionally conservative and does not establish complete month coverage. The corrected Actions run/artifact still needs inspection.

- Corrected validator retrigger commit: `81d8d8576a9bf90cdad780983fb47360541b1c5c` (workflow-file comment-only change; push trigger path matched). The GitHub integration available during this review did not expose this push-triggered run through its commit-run listing (wrapper returns PR-triggered runs only), and commit combined status returned no status entries. Therefore corrected execution is **not yet verified**; do not infer it ran or passed. No performance backtest was launched.


## EXP-076 — liquidation / volatility cross-sectional proxy (REGISTERED; REPLAY RUNNING)
- Isolated branch: research/exp076-liquidation-volatility-crosssection; parent research/exp075-contract-classification-hourly-validation.
- Protected MEAFLOW72 main SHA remains a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1; archived MEAFLOW-52 unchanged.
- Preregistration: research/EXP076_PREREGISTRATION.md; implementation research/exp076_liquidation_volatility_crosssection.py; unit tests research/test_exp076_liquidation_volatility_crosssection.py; workflow .github/workflows/exp076-liquidation-volatility-crosssection.yml.
- Research distinction from EXP-070: EXP-070 tested daily liquid-winner continuation from 1d/1h price returns; EXP-076 tests 5m OI contraction concurrent with 15m price shock, abnormal 5m quote volume, realized-volatility expansion and mark/index basis dislocation. Signal direction follows price during OI contraction and enters next 5m open.
- Universe: each UTC day, top 15 symbols by median quote volume over the prior 30 completed daily bars; union of daily selections used for 5m data. 90-day scoring window 2026-08-03 through 2026-10-31; 100 USDT initial equity.
- Grid: three signal thresholds (loose/medium/strict) × 1x/3x/5x gross leverage; max three concurrent slots; 1% underlying stop, 2% take-profit, 60m max hold, UTC day-end flat; 5 bp commission and 2 bp slippage per side; funding included.
- Binance USD-M historical liquidationSnapshot is retired/unavailable; OI contraction is explicitly a liquidation-like deleveraging proxy, not observed liquidation prints.
- Metrics timestamp caveat: for the scored period, implementation uses create_time T as OI observation at T+5m based on public archive issue #491. Signals are delayed to that availability time. This is community-observed archive behavior, not an official Binance guarantee; raw timestamp convention requires audit.
- Frozen MEAFLOW72 comparator from EXP-073 same period: final 119.845984 USDT, +19.845984%, hourly adverse-mark DD -8.8677%. Candidate must improve both return and max DD; no main-branch change.
- Initial GitHub Actions run 46450520467 failed because the unit-test import path was not configured; corrected workflow run 46450578093 passed unit tests but used pre-audit entry-bar handling and must not be used for final PnL.
- Corrected run 46450738757 includes same-bar entry stop/target checks, entry+exit slippage accounting, and adverse-mark DD measured before exits. Unit tests passed; full 90-day replay was still running at this ledger update.
- Status at ledger update: no final equity, return, DD, or daily +10% hit-rate result may be claimed yet.
- No candidate promoted; no MEAFLOW72 or MEAFLOW-52 files changed.


## EXP-076 — liquidation / volatility cross-sectional proxy (COMPLETED; REJECTED; DATA-UNIVERSE CAVEAT)
- Final GitHub Actions run [46452833512](https://github.com/MeaAi/mea/actions/runs/46452833512), conclusion success; unit tests passed and full 90-day replay plus artifact upload completed. Tested source commit `ca188681c17104ab6504ba2f16f875253df5b775`; artifact ID `15395311306`; artifact SHA256 `72d4072ba379d81ec3c6f72e6194d0c9f463239a15940e63fda46f3de79dbb31`.
- Period: 2026-08-03 through 2026-10-31 UTC (90 days); initial equity 100 USDT; 5 bp commission + 2 bp slippage per side; 5m adverse-mark DD; SL 1% underlying, TP 2%, 60m max hold, max 3 simultaneous positions, force-flat UTC day-end.
- Frozen MEAFLOW72 comparator: final 119.845984 USDT; net +19.845984%; adverse-mark max DD -8.8677%.
- Results (final USDT / net return / max DD / entries / days reaching +10%):
  * Loose 1x: 29.08 / -70.92% / -72.56% / 2,589 / 0 of 90.
  * Loose 3x: 2.23 / -97.77% / -98.12% / 2,589 / 0 of 90.
  * Loose 5x: 0.15 / -99.85% / -99.89% / 2,589 / 3 of 90.
  * Medium 1x: 70.32 / -29.68% / -31.62% / 732 / 0 of 90.
  * Medium 3x: 33.56 / -66.44% / -69.10% / 732 / 1 of 90.
  * Medium 5x: 15.28 / -84.72% / -86.65% / 732 / 3 of 90.
  * Strict 1x: 93.04 / -6.96% / -7.54% / 107 / 0 of 90.
  * Strict 3x: 80.05 / -19.95% / -21.45% / 107 / 0 of 90.
  * Strict 5x: 68.31 / -31.69% / -33.83% / 107 / 1 of 90.
- Strict 1x had the least-negative candidate DD (-7.54%), but this is a 5-minute adverse-mark DD while the frozen MEAFLOW72 comparator's -8.8677% is hourly adverse-mark DD. These DD figures are not directly comparable; the apparently smaller candidate DD must not be described as a verified risk improvement. Its final equity is 26.805984 USDT lower and return is 26.805984 percentage points lower in any case, so it fails the required return gate. No variant qualifies for promotion; `strict_dual_gate_passes=[]`. A fair DD comparison requires recomputing MEAFLOW72 on the same 5-minute adverse-mark methodology.
- Daily stats: strict 1x had 14 positive days, average daily return -0.08%, best +1.96%, worst -1.51%; no +10% day. Strict 3x: 14 positive days, average -0.24%, best +5.95%, worst -4.49%; no +10% day. Strict 5x: 14 positive days, average -0.40%, best +10.01%, worst -7.39%; one +10% day. Loose/medium variants had 17–19 positive days depending on variant but substantially negative compound return. The best single day does not offset persistent losses.
- Costs for strict 1x: commission 3.43 USDT, slippage 1.37 USDT, funding approximately 0.00 USDT; 54 stop exits, 18 take exits, 32 time exits, 3 day-end exits. For loose 1x: commission 47.87 USDT and slippage 19.15 USDT, showing very high turnover/cost drag.
- Data coverage: 90/90 daily universes ranked; 15 selected symbol-days/day, union of 21 symbols. Trade, mark and index data each had 25,920 5m bars for every selected symbol; metrics had approximately 25,877–25,907 rows/symbol. Eight requested June 2026 monthly archives returned HTTP 404 and were explicitly recorded/skipped.
- Critical universe caveat: the top-volume USDT-suffixed archive universe included symbols such as SKHYNIXUSDT, SOXLUSDT, XAUUSDT, XAGUSDT and other nonstandard/tokenized equity or commodity exposures. EXP-074/075 had already shown that a USDT suffix and archive presence do not establish a crypto-only, point-in-time eligible universe. Therefore this run is not a clean crypto-only strategy verdict; universe classification must be corrected before any follow-up performance claim.
- Signal caveat: Binance historical liquidationSnapshot is retired; OI contraction is only a proxy, not actual liquidation prints. Metrics timestamp alignment uses a community-observed convention, not an official Binance guarantee. 5m OHLC cannot resolve intrabar stop/target ordering (stop prioritized); margin/liquidation model is simplified. One 90-day in-sample window only.
- Disposition: REJECT all nine current variants; do not integrate or promote. Strict 1x only improved DD while losing capital; every other configuration failed both metrics or had much worse DD. Do not interpret +10% hit count as evidence of a profitable daily-return strategy. Next valid step, if revisited, is a separately preregistered point-in-time crypto-only universe audit and verified liquidation/metrics timestamps, not parameter tuning on this contaminated universe.
- Protected branch check after the run: `MEAFLOW-72` still points to `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`; main strategy and archived MEAFLOW-52 remain unchanged.


## EXP-077 — frozen MEAFLOW72 matched 5m drawdown remeasurement (IN PROGRESS; INTERMEDIATE RUNS INVALID)
- Isolated branch: `research/exp077-meaflow72-5m-drawdown`, created directly from protected MEAFLOW-72 SHA `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`. Protected branch was rechecked and remains at that SHA.
- Purpose: recompute the frozen MEAFLOW72 portfolio's adverse-mark maximum DD on the same 5m mark sampling interval used by EXP-076, so candidate DDs are compared at equal sampling frequency.
- Frozen strategy rules copied from EXP-073 comparator: 7d funding lookback, 7d rebalance or regime-change rebalance, bottom 20% funding-score long / top 20% short, 1x, BTC trailing 30d completed-hour mark regime; bull both, bear short-only, sideways HOLD existing positions, unknown flat; 5bp fee + 2bp slippage per side; 100 USDT. Scoring 2026-08-03 through 2026-10-31 UTC; 7d flat warm-up before scoring.
- Data gate: 13-symbol MEAFLOW72 universe; 25,920/25,920 5m bars and 2,160/2,160 hourly bars per symbol in the scoring window. No missing 5m bars were found.
- Run [46467042573](https://github.com/MeaAi/mea/actions/runs/46467042573): INVALID; initial implementation duplicated each funding timestamp once per symbol (used a list rather than a set), inflating event count to 3,510. Discard all PnL.
- Run [46467299117](https://github.com/MeaAi/mea/actions/runs/46467299117): INVALID; funding timestamps were deduplicated, but the copy incorrectly used sideways-flat rather than frozen sideways-hold and started the 7d warm-up at the scoring start. Discard all PnL.
- Run [46467556574](https://github.com/MeaAi/mea/actions/runs/46467556574): INVALID as a comparator; strategy policy and warm-up were corrected, but the custom hourly control still failed to reproduce the established comparator (110.660288 USDT, +10.6603%, DD -6.1130% versus frozen 119.845984 USDT, +19.845984%, DD -8.8677%). It used hourly bars aggregated from 5m data and custom hourly accounting; do not use these numbers.
- Current corrected run [46467804157](https://github.com/MeaAi/mea/actions/runs/46467804157): uses the exact frozen `funding_carry_liquidation_causal.run` implementation with original Binance 1h mark archives for the hourly control; the 5m measurement uses 5m mark bars while retaining the original hourly regime data. At time of this ledger update the full replay is still running and no valid 5m result is available.
- Required validation: exact hourly control should reproduce EXP-073's frozen MEAFLOW72 comparator (119.845984 USDT, +19.845984%, hourly adverse DD -8.8677%, 22 rebalances). If not, stop and diagnose; do not compare 5m DD to EXP-076. If reproduced, compare EXP-076 candidates only against the resulting MEAFLOW72 5m DD.
- No parameters or main strategy files changed. MEAFLOW-72 remains protected and archived MEAFLOW-52 unchanged. No candidate promotion.


### EXP-077 — FINAL VERIFIED RESULT (2026-11-30)
- Corrected exact-control workflow [46467804157](https://github.com/MeaAi/mea/actions/runs/46467804157) completed successfully; tested code SHA `735a55e8a5e168f3728ac9a9bad085023d212175`; artifact ID `15400399163`; SHA256 `5ba6b01475042222acaf47cb30b168120cc1d127346e898dbb93194fed5e7007`.
- Validation passed: hourly control used the exact frozen `funding_carry_liquidation_causal.run` with original 1h Binance mark archives and reproduced the EXP-073 frozen comparator exactly: final **119.845984 USDT**, net **+19.8460%**, hourly adverse-mark DD **-8.8677%**, 22 rebalances; price PnL 20.529026, funding PnL 0.605685, commission 0.920520, slippage 0.368208 USDT.
- Matched 5m MEAFLOW72 copy: final equity **119.027937 USDT**, net return **+19.0279%**, 5m adverse-mark max DD **-8.6869%**, 22 rebalances, 148 aligned funding events, 27,744 adverse-mark checks; price PnL 19.641595, funding PnL 0.550435, commission 0.831495, slippage 0.332598 USDT; no liquidation proxy.
- Coverage: all 13 MEAFLOW72 symbols had 25,920/25,920 expected 5m bars and 2,160/2,160 hourly bars in the 90-day scoring window. No missing 5m bars.
- Sampling effect versus exact hourly control: 5m replay ended 0.818047 USDT lower (-0.8181 percentage points net return); 5m adverse DD is 0.1808 percentage points less negative than the hourly DD. These are different sampling/execution approximations, not a strategy improvement.
- Same-frequency comparison to EXP-076: MEAFLOW72 5m DD **-8.6869%**, final **119.027937 USDT**. EXP-076 strict 1x had final 93.04 USDT, net -6.96%, 5m DD -7.54%; it had a numerically less-negative DD by 1.1469 percentage points but finished 25.9879 percentage points lower in net return. It fails the dual gate. Caution: EXP-076 used a dynamically selected 21-symbol top-volume universe that included nonstandard/tokenized equity and commodity symbols, whereas MEAFLOW72 uses its fixed 13 crypto-perpetual universe; this is not a fully matched universe comparison. Every EXP-076 variant also finished below MEAFLOW72's 5m final equity.
- Disposition: EXP-077 is a measurement/validation experiment only; no strategy parameters changed and no promotion. Use **119.027937 USDT / +19.0279% / -8.6869% (5m adverse DD)** as the MEAFLOW72 comparator when comparing to EXP-076's 5m DD, with the universe caveat above.
- Earlier EXP-077 runs 46467042573, 46467299117, and 46467556574 remain explicitly invalid for the reasons recorded above; only 46467804157 is the final verified run.
- Protected branch `MEAFLOW-72` remains at `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`; archived MEAFLOW-52 unchanged.


## EXP-078 — 2x SL30 TP10 vs TP15 (FINAL VERIFIED 90-DAY RESULT)
- Isolated branch: `research/exp078-2x-sl30-tp10-tp15`; run [46470400019](https://github.com/MeaAi/mea/actions/runs/46470400019), completed successfully; artifact ID `15403420634`; artifact SHA256 `97b533fe8083caf739f0b6da0a2b9065b86ec5e4f5dd4f734d179f3a6dedad6e`.
- Protected parent/main SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`; main branch remained unchanged after the experiment. Archived MEAFLOW-52 unchanged.
- Period: 2026-08-03 00:00 UTC through 2026-11-01 00:00 UTC exclusive (90 scoring days); July archives supplied 30-day BTC regime and funding-lookback warmup.
- Start capital 100 USDT; 2x leverage; fixed 13-symbol MEAFLOW72 universe; Binance Vision USD-M fundingRate + 1h markPriceKlines; 5 bp commission + 2 bp slippage per side.
- Strategy logic unchanged: 7d funding lookback, 7d rebalance / regime-change rebalance, bottom 20% funding-score longs and top 20% shorts; trailing 30d BTC mark regime; bull both, bear short-only, sideways hold, unknown flat.
- SL/TP are position-margin ROE thresholds (not underlying price moves). Liquidation stress check precedes exits; SL uses adverse hourly mark extreme, TP favorable extreme; SL takes precedence if both thresholds touched in one hourly candle.
- Results (final equity / net return / hourly adverse-mark max DD / SL exits / TP exits / liquidation):
  - 2x baseline, no SL/TP: **135.324909 USDT / +35.3249% / -16.0655% / 0 / 0 / No**.
  - 2x SL30 only: **130.567562 USDT / +30.5676% / -15.9767% / 4 / 0 / No**.
  - 2x SL30+TP10: **118.606176 USDT / +18.6062% / -14.9474% / 3 / 21 / No**.
  - 2x SL30+TP15: **111.320003 USDT / +11.3200% / -14.1419% / 4 / 12 / No**.
- Same-2x-control comparison:
  - SL30 only: final equity -4.757347 USDT, return -4.7573 pp, DD improvement +0.0888 pp; fails dual gate.
  - SL30+TP10: final equity -16.718733 USDT, return -16.7187 pp, DD improvement +1.1181 pp; fails dual gate.
  - SL30+TP15: final equity -24.004906 USDT, return -24.0049 pp, DD improvement +1.9236 pp; fails dual gate.
- Interpretation: TP15 reduces drawdown more than TP10, but sacrifices more return. Neither combined configuration improves both return and drawdown versus the same 2x baseline. Neither passes the project's strict acceptance rule; do not promote.
- Regime net contributions (USDT): baseline bull +23.6903, bear +9.3381, sideways +2.2965; SL30+TP10 bull +13.3359, bear +7.4677, sideways -2.1975; SL30+TP15 bull +5.1685, bear +7.6821, sideways -1.5305.
- Supplementary superseded full-history run [46470216119](https://github.com/MeaAi/mea/actions/runs/46470216119), artifact `15402973029`, used Jan 2023–Oct 2026 rather than the requested 90-day window; retain only as a separate long-window reference, not as the primary decision. Its 2x baseline was 167.025193 USDT (+67.0252%, DD -85.0873%); SL30+TP10 814.859569 USDT (+714.8596%, DD -61.3399%); SL30+TP15 656.093958 USDT (+556.0940%, DD -74.0726%). These figures must not be mixed with the 90-day results.
- Model caveats: hourly OHLC cannot reconstruct intrabar order/gaps; simulator uses static 0.5% maintenance margin and 1% liquidation-fee proxies, not Binance's exact symbol-specific liquidation engine; cross-portfolio margin approximation; fixed-universe survivorship/listing-history risk. Research only, not live trading.


## EXP-079 — 1.5x and 1x SL30 TP10 TP15 (registered; results pending)
- Isolated branch: `research/exp079-1p5x-1x-sl30-tp10-tp15`, copied from the verified EXP-078 research line; protected MEAFLOW-72 SHA remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- 90-day scoring window: 2026-08-03 through 2026-10-31 UTC; July archives supply regime/funding warmup.
- For both 1.5x and 1x, test no-SL/no-TP baseline, SL30-only diagnostic, SL30+TP10, SL30+TP15.
- Fixed 13-symbol MEAFLOW72 universe, 100 USDT, Binance Vision fundingRate + 1h markPriceKlines, 5bp commission + 2bp slippage per side.
- Strategy and regime policy unchanged from EXP-078. SL/TP thresholds are position-margin ROE percentages.
- Strict gate: TP10 and TP15 each must improve both net return and adverse-mark max DD versus same-leverage baseline. No promotion without OOS and accounting validation.


### EXP-079 — FINAL VERIFIED RESULT
- GitHub Actions run [46472730455](https://github.com/MeaAi/mea/actions/runs/46472730455) completed successfully; artifact ID `15402484615`; SHA256 `f82c0d4d4b663637e2143ff566386e2aa6de459113cac7ee4631c0a0231aa116`.
- Period: 2026-08-03 00:00 UTC through 2026-11-01 00:00 UTC exclusive; 90 scoring days. July warmup loaded.
- Start capital 100 USDT; fixed 13-symbol MEAFLOW72 universe; 5bp commission + 2bp slippage per side; same frozen MEAFLOW72 strategy/regime rules as EXP-078.
- 1.5x results (final equity / net return / adverse-mark max DD / SL exits / TP exits / liquidation):
  - Baseline: **125.801316 / +25.8013% / -12.5267% / 0 / 0 / No**.
  - SL30 only: **123.643691 / +23.6437% / -14.0275% / 1 / 0 / No**.
  - SL30+TP10: **111.479107 / +11.4791% / -13.1723% / 1 / 16 / No**.
  - SL30+TP15: **113.928512 / +13.9285% / -13.9486% / 1 / 9 / No**.
- 1x results:
  - Baseline: **116.742784 / +16.7428% / -8.6984% / 0 / 0 / No**.
  - SL30 only: **116.742784 / +16.7428% / -8.6984% / 0 / 0 / No** (stop never triggered; identical to baseline).
  - SL30+TP10: **110.636540 / +10.6365% / -8.3924% / 0 / 9 / No**.
  - SL30+TP15: **114.821716 / +14.8217% / -7.9046% / 0 / 6 / No**.
- Same-leverage baseline comparison:
  - 1.5x SL30-only: return -2.1576 pp, DD worsens by 1.5008 pp; fails.
  - 1.5x SL30+TP10: return -14.3222 pp, DD worsens by 0.6456 pp; fails.
  - 1.5x SL30+TP15: return -11.8728 pp, DD worsens by 1.4219 pp; fails.
  - 1x SL30-only: unchanged; no SL event; fails strict improvement gate.
  - 1x SL30+TP10: return -6.1063 pp, DD improves by 0.3060 pp; fails because return falls.
  - 1x SL30+TP15: return -1.9211 pp, DD improves by 0.7938 pp; fails because return falls.
- Decision: none of the requested SL30+TP10/TP15 variants at 1.5x or 1x passed the dual gate. Do not promote any. Best risk-adjusted DD in this set was 1x SL30+TP15 (-7.9046%), but it ended at 114.821716 USDT, below the 1x baseline's 116.742784 USDT.
- Caveats: hourly OHLC cannot reconstruct intrabar ordering/gaps; static maintenance/liquidation proxy and cross-portfolio margin approximation are not Binance's exact liquidation engine; fixed universe has survivorship/listing-history risk; 90-day in-sample result only.
- Protected main branch remains at SHA `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`; archived MEAFLOW-52 untouched.


## EXP-080 — 2x take-profit grid (pre-registered)
- Branch: `research/exp080-2x-tp5-tp10-tp15-tp30-sl30`; isolated from EXP-079 research copy. Protected MEAFLOW-72 parent SHA remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`; archived MEAFLOW-52 is untouched.
- Matrix: 2x no-SL TP-only at 5%, 10%, 15%, 30%; plus 2x SL30+TP5 and SL30+TP10. Includes same-leverage no-SL/no-TP baseline and SL30-only diagnostic.
- Period: 2026-08-03 00:00 UTC through 2026-11-01 00:00 UTC exclusive (90 days); initial equity 100 USDT; fixed 13-symbol MEAFLOW72 universe; July warmup.
- Costs: 5 bp commission + 2 bp slippage per side. Regime policy: bull both sides, bear short-only, sideways hold, unknown flat.
- SL/TP thresholds are ROE percentages of position initial margin, not underlying-price percentages. Hourly mark OHLC; liquidation stress first; SL adverse extreme, TP favorable extreme; SL wins if both touched in one hourly candle.
- Acceptance: each candidate must improve both net return and adverse-mark max drawdown against the same 2x no-SL/no-TP control. No promotion without accounting audit and chronological OOS validation.
- Status at preregistration: implementation committed; workflow execution pending.


## EXP-080 — 2x take-profit grid (completed)
- Workflow: [run 46474051989](https://github.com/MeaAi/mea/actions/runs/46474051989), conclusion: success; artifact ID `15404003643`; artifact SHA-256 `8a5bc9a40dd6560e088155385183bb8645923d57462c7c6d9e8fa76a8d8660d2`.
- Branch: `research/exp080-2x-tp5-tp10-tp15-tp30-sl30`; isolated test only. Protected MEAFLOW-72 main SHA independently rechecked as `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- All results below: final equity / net return / hourly adverse-mark max DD / SL exits / TP exits / liquidation.
  
| 2x variant | Final USDT | Net return | Max DD | SL exits | TP exits | Liquidated |
|---|---:|---:|---:|---:|---:|---|
| Baseline (no SL/TP) | 135.324909 | +35.3249% | -16.0655% | 0 | 0 | No |
| SL30 only (diagnostic) | 130.567562 | +30.5676% | -15.9767% | 4 | 0 | No |
| TP5 only | 125.598404 | +25.5984% | -14.1915% | 0 | 33 | No |
| TP10 only | 123.058817 | +23.0588% | -14.4816% | 0 | 20 | No |
| TP15 only | 113.910349 | +13.9103% | -14.6039% | 0 | 11 | No |
| TP30 only | 130.434735 | +30.4347% | -15.3725% | 0 | 6 | No |
| SL30 + TP5 | 121.256993 | +21.2570% | -15.3292% | 2 | 33 | No |
| SL30 + TP10 | 118.606176 | +18.6062% | -14.9474% | 3 | 21 | No |

### EXP-080 matched 2x comparison and disposition
- Matched control: 135.324909 USDT, +35.3249%, DD -16.0655%.
- TP5 only: final equity -9.726505 USDT vs control; return -9.7265 percentage points; DD improved 1.8740 pp. Fails return gate.
- TP10 only: final equity -12.266092; return -12.2661 pp; DD improved 1.5839 pp. Fails return gate.
- TP15 only: final equity -21.414560; return -21.4146 pp; DD improved 1.4616 pp. Fails return gate.
- TP30 only: final equity -4.890174; return -4.8902 pp; DD improved 0.6930 pp. Fails return gate.
- SL30+TP5: final equity -14.067916; return -14.0679 pp; DD improved 0.7363 pp. Fails return gate.
- SL30+TP10: final equity -16.718733; return -16.7187 pp; DD improved 1.1181 pp. Fails return gate.
- SL30-only diagnostic also fails: return -4.7573 pp, DD improves only 0.0888 pp.
- No tested candidate passed the strict dual gate (higher net return AND less-negative maximum drawdown). No promotion; MEAFLOW72 and MEAFLOW-52 remain unchanged.
- Regime observation: TP5-only net contribution was bull +16.884730 USDT, bear +17.158981, sideways -8.445307. Frequent small profit-taking reduced return, with sideways performance especially weak. TP30-only had bull +23.224590, bear +9.001171, sideways -1.791026.
- Thresholds are ROE percentages of position initial margin, not raw price percentage moves. This remains a 90-day in-sample hourly-OHLC replay; static maintenance-margin/liquidation-fee proxy and cross-portfolio margin approximation are not Binance's exact liquidation engine. No liquidation flags do not guarantee live safety.


## EXP-081 — EXP-080 exact 2x TP grid, full-history replay (pre-registered)
- Branch: `research/exp081-2x-tp-grid-full-history`; separate isolated research branch. Parent is the completed EXP-080 research branch; protected MEAFLOW-72 main SHA remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`; archived MEAFLOW-52 untouched.
- Purpose: repeat the exact EXP-080 configuration matrix across the full historical data period, not just the 90-day test.
- Matrix unchanged: 2x baseline (no SL/no TP); SL30-only diagnostic; TP-only 5/10/15/30; SL30+TP5 and SL30+TP10.
- Scoring period: 2023-01-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (last complete month October 2026); December 2022 loaded solely for 30-day BTC regime and 7-day funding warmup.
- Fixed 13-symbol universe: BTC, ETH, BNB, XRP, ADA, DOGE, SOL, LINK, LTC, BCH, DOT, TRX, AVAX (USDT perpetuals); abort if any symbol's required archives are unavailable rather than silently changing universe.
- Initial equity 100 USDT; leverage 2x; commission 5 bp one-way + slippage 2 bp one-way; bull both sides, bear short-only, sideways hold, unknown flat.
- Same EXP-080 simulator, regime thresholds, ROE-based SL/TP semantics, hourly mark OHLC execution ordering, margin/liquidation approximation, and strict dual gate. Only the date range is extended.
- Acceptance: candidate must beat full-history 2x no-SL/no-TP baseline on BOTH net return and less-negative hourly adverse-mark maximum drawdown. No promotion without accounting audit and chronological OOS review.
- Status at registration: workflow execution pending.


## EXP-081 — EXP-080 exact 2x TP grid, full-history results
- Workflow: [run 46481188380](https://github.com/MeaAi/mea/actions/runs/46481188380), conclusion: success; artifact ID `15407960638`; artifact SHA-256 `e2b35ef18d803b61285a0233809ccde5b4adde658fc74168434d1cb5e814c139`.
- Branch: `research/exp081-2x-tp-grid-full-history`; full run completed for all 13 fixed symbols; workflow aborted on any symbol archive failure, so the full 13-symbol matrix ran. Protected MEAFLOW-72 main SHA rechecked separately and remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Period: 2023-01-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (1,400 calendar days); December 2022 loaded for warmup. 100 USDT start, 2x, 5 bp one-way commission + 2 bp one-way slippage, same 13 symbols and exact EXP-080 simulator/execution/regime rules.
- Results below: final equity / net return / hourly adverse-mark max DD / SL exits / TP exits / liquidation.
  
| 2x variant | Final USDT | Net return | Max DD | SL exits | TP exits | Liquidated |
|---|---:|---:|---:|---:|---:|---|
| Baseline (no SL/TP) | 184.723483 | +84.7235% | -85.0873% | 0 | 0 | No |
| SL30 only (diagnostic) | 326.983480 | +226.9835% | -80.8126% | 57 | 0 | No |
| TP5 only | 301.994386 | +201.9944% | -68.8172% | 0 | 445 | No |
| TP10 only | 539.771640 | +439.7716% | -77.4333% | 0 | 304 | No |
| TP15 only | 452.065806 | +352.0658% | -71.3486% | 0 | 206 | No |
| TP30 only | 486.306070 | +386.3061% | -80.5203% | 0 | 82 | No |
| SL30 + TP5 | 366.966978 | +266.9670% | -61.1882% | 32 | 449 | No |
| SL30 + TP10 | 848.524764 | +748.5248% | -61.3399% | 46 | 314 | No |

### EXP-081 full-history matched comparison
- Full-history 2x control: 184.723483 USDT, +84.7235%, max DD -85.0873%.
- All six user-requested TP candidates numerically pass the strict dual gate against this full-history control:
  - TP5: +117.270903 USDT final equity delta; +117.2709 return pp; DD improves 16.2701 pp.
  - TP10: +355.048157 USDT; +355.0481 return pp; DD improves 7.6540 pp.
  - TP15: +267.342323 USDT; +267.3423 return pp; DD improves 13.7387 pp.
  - TP30: +301.582587 USDT; +301.5826 return pp; DD improves 4.5670 pp.
  - SL30+TP5: +182.243495 USDT; +182.2435 return pp; DD improves 23.8991 pp.
  - SL30+TP10: +663.801281 USDT; +663.8013 return pp; DD improves 23.7474 pp.
- SL30-only diagnostic also numerically passes (+142.2600 return pp; DD improves 4.2747 pp), but is not a requested promotion candidate.
- Best final equity: SL30+TP10 = 848.524764 USDT (+748.5248%), DD -61.3399%.
- Best drawdown: SL30+TP5 = -61.1882%, final equity 366.966978 USDT (+266.9670%).
- Important interpretation: all candidates have very severe absolute drawdowns (-61.19% to -80.52%); the control itself reaches -85.09%. These are relative improvements over a very high-risk 2x baseline, not acceptable risk levels for live deployment. No liquidation flags under the static proxy do not prove real Binance liquidation safety.
- Regime attribution shows sideways regime was materially negative for every configuration (e.g. SL30+TP10: -494.296379 USDT; SL30+TP5: -287.601765 USDT). Most positive contribution came from bear regime. Full-period aggregate performance therefore depends strongly on market-regime mix.
- Window sensitivity: the same six candidate configurations failed the return gate in EXP-080's recent 90-day replay, but pass both metrics in this 1,400-day aggregate. Treat this as a significant sample-period dependence warning, not robust confirmation.
- Disposition: research-only; no promotion. Next validation required: chronological train/validation/OOS or rolling-window testing, and independent accounting/margin audit. Hourly OHLC, static 0.5% MMR and 1% liquidation-fee proxy, and cross-portfolio margin approximation remain non-exchange-exact.


## EXP-082 — 2x SL5/40/50/60/70 + TP10, full-history replay (REGISTERED)
- Isolated branch: `research/exp082-2x-sl5-40-50-60-70-tp10-full-history`, created from the completed EXP-081 research copy; protected MEAFLOW-72 main SHA remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`; archived MEAFLOW-52 untouched.
- Matrix: same-2x no-SL/no-TP baseline plus SL5+TP10, SL40+TP10, SL50+TP10, SL60+TP10, SL70+TP10.
- Period: 2023-01-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (1,400 days); December 2022 warmup.
- Initial capital 100 USDT; fixed 13-symbol MEAFLOW72 universe; 2x leverage; 5 bp one-way commission + 2 bp one-way slippage.
- Strategy, regime policy, simulator, hourly mark OHLC execution ordering, ROE threshold semantics and liquidation/margin approximation copied unchanged from EXP-081. Only the SL grid, output/cache names and report identity changed.
- Acceptance: each SLx+TP10 candidate must beat the same-2x no-SL/no-TP baseline on BOTH net return and less-negative hourly adverse-mark maximum drawdown.
- Workflow: `.github/workflows/exp082-2x-sl-grid-tp10-full-history.yml`; driver: `research/exp082_2x_sl_grid_tp10_full_history.py`.
- Status: registered; workflow execution/result pending. Research only; no promotion.


### EXP-082 results — completed (2026-11-30)
- Workflow run `46483486826` succeeded; artifact `15409406149`; ZIP SHA256 `b45b3e13176787331de7655d6402e1ddfa696c914b1fd39e5600f6783cf5df07`.
- Matched baseline (2x, no SL/TP): final 184.723483 USDT; net +84.7235%; hourly adverse-mark max DD -85.0873%.
- SL5+TP10: final 127.846178; +27.8462%; DD -55.7084%; 387 SL exits, 205 TP exits; no simulated liquidation. Fails return gate.
- SL40+TP10: final 937.418119; +837.4181%; DD -56.5217%; 24 SL exits, 310 TP exits; no simulated liquidation. Numerically passes dual gate.
- SL50+TP10: final 697.331211; +597.3312%; DD -62.0941%; 16 SL exits, 310 TP exits; no simulated liquidation. Numerically passes dual gate.
- SL60+TP10: final 564.104813; +464.1048%; DD -64.5676%; 12 SL exits, 309 TP exits; no simulated liquidation. Numerically passes dual gate.
- SL70+TP10: final 581.320629; +481.3206%; DD -63.6198%; 7 SL exits, 306 TP exits; no simulated liquidation. Numerically passes dual gate.
- All five candidate configurations had improved DD relative to baseline; SL5 failed because net return was lower. SL40+TP10 led both final equity and return among tested candidates; SL5+TP10 had least-negative DD.
- Regime attribution remains highly adverse in sideways: net contribution SL40+TP10 -434.451424 USDT; SL50 -354.698891; SL60 -349.939341; SL70 -357.662769. Bear regime contributes most of profits. 
- Important qualification: DD remains severe (-55.7% to -64.6%); results are full-window in-sample aggregate, and EXP-081 recent 90-day results showed this parameter family was not robust across windows. Hourly OHLC and static margin/liquidation proxy limitations remain. No promotion; require chronological OOS/rolling validation and margin/accounting audit.


## EXP-083 — 1.5x SL5/40/50/60/70 + TP10, full-history replay (REGISTERED)
- Isolated branch: `research/exp083-1p5x-sl5-40-50-60-70-tp10-full-history`, copied from the completed EXP-082 research copy; protected MEAFLOW-72 main SHA remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`; archived MEAFLOW-52 untouched.
- Matrix: same-1.5x no-SL/no-TP baseline plus SL5+TP10, SL40+TP10, SL50+TP10, SL60+TP10, SL70+TP10.
- Period: 2023-01-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (1,400 days); December 2022 warmup.
- Initial capital 100 USDT; fixed 13-symbol MEAFLOW72 universe; 1.5x leverage; 5 bp one-way commission + 2 bp one-way slippage.
- Strategy, regime policy, simulator, hourly mark OHLC execution ordering, ROE threshold semantics and liquidation/margin approximation copied unchanged from EXP-082; only leverage and experiment/cache/output identity changed.
- Acceptance: each SLx+TP10 candidate must beat the same-1.5x no-SL/no-TP baseline on BOTH net return and less-negative hourly adverse-mark maximum drawdown.
- Workflow run: [46485188076](https://github.com/MeaAi/mea/actions/runs/46485188076); execution currently in progress at registration update.
- Research only; no promotion. Results pending.

### EXP-083 results (verified from successful simulator output; artifact-path retry pending)
- 1.5x baseline no SL/TP: final 213.434174 USDT; net +113.4342%; hourly adverse-mark max DD -71.2732%; SL 0; TP 0; no simulated liquidation.
- SL5+TP10: final 94.850534; net -5.1495%; DD -47.9155%; SL 360; TP 173; no simulated liquidation. DD improves but return fails.
- SL40+TP10: final 444.452911; net +344.4529%; DD -59.9859%; SL 15; TP 237; no simulated liquidation. Passes both numeric gates.
- SL50+TP10: final 325.110730; net +225.1107%; DD -62.3421%; SL 11; TP 237; no simulated liquidation. Passes both numeric gates.
- SL60+TP10: final 442.520996; net +342.5210%; DD -56.0485%; SL 4; TP 234; no simulated liquidation. Passes both numeric gates; best drawdown among the candidates.
- SL70+TP10: final 391.632902; net +291.6329%; DD -56.0485%; SL 4; TP 234; no simulated liquidation.
- Numeric dual-gate candidates: SL40, SL50, SL60, SL70. SL60 has the strongest final equity after SL40 (442.52 vs 444.45) and the least-negative DD (-56.05%). SL5 fails the return gate.
- Regime attribution remains concerning: SL60+TP10 sideways contribution -272.670747 USDT; SL40+TP10 sideways -327.562060 USDT. Bear regime contributed +613.741041 and +638.425339 USDT respectively.
- Caveat: the first workflow simulator step succeeded, but artifact upload failed because workflow expected the wrong filename. The output file path was corrected and workflow run #2 (46485636232) was started to verify artifact publication. Values above are read directly from the first run's completed simulator stdout, not inferred.
- No promotion. Full-period results remain in-sample and drawdown is still severe (-56% to -62% for the dual-gate candidates); sideways regime losses and liquidation proxy limitations require independent out-of-sample validation and margin audit.


## EXP-084 — 1.5x SL5/40/50/60/70 + TP10; yatay rejime girince tüm pozisyonları kapat (REGISTERED)
- İzole dal: `research/exp084-1p5x-sl-grid-tp10-sideways-flat-full-history`; EXP-083 araştırma kopyasından türetildi. MEAFLOW72 ana sürümü ve MEAFLOW-52 arşivi değiştirilmedi.
- Kural: BTC'nin son 30 günlük getirisi +5% üstüyse boğa, -5% altındaysa ayı; aradaysa yatay. Yatay rejim ilk saatlik gözlemde algılandığında açık tüm pozisyonlar kapatılacak; yatay rejimde yeni pozisyon açılmayacak. Bilinmeyen rejimde de pozisyon açılmayacak.
- Matris: aynı koşullu 1.5x no-SL/no-TP kontrolü ve SL5/40/50/60/70 + TP10; tümü aynı anında-flat davranışıyla test edilecek.
- Dönem: 2023-01-01 00:00 UTC – 2026-11-01 00:00 UTC (bitiş hariç), 1.400 gün; Aralık 2022 ısınma verisi.
- Sermaye 100 USDT; sabit 13 sembol; 1.5x kaldıraç; tek yön 5 bp komisyon + 2 bp kayma. SL/TP eşikleri pozisyon başlangıç marjına göre ROE yüzdesi.
- Uygulama: `sideways_action="immediate_flat"`; rejim politikası `sideways="flat"`. İlk yatay saatlik işarette tüm miktarlar sıfırlanır ve çıkış komisyon/kayması hesaba katılır.
- Kabul kapısı: her SL/TP adayı aynı anında-flat kontrolüne göre hem net getiriyi artırmalı hem saatlik adverse-mark maksimum düşüşü azaltmalı.
- Workflow: `.github/workflows/exp084-1p5x-sl-grid-tp10-sideways-flat-full-history.yml`; driver: `research/exp084_1p5x_sl_grid_tp10_sideways_flat_full_history.py`.
- Sonuçlar bekleniyor. Araştırma amaçlı; sonuçlar ana sürüme aktarılmayacak.


### EXP-084 results — simulator completed; artifact-path repair triggered (2026-11-30)
- Initial workflow run [46487199351](https://github.com/MeaAi/mea/actions/runs/46487199351): simulator step completed successfully across all 13 symbols and all six configurations. Artifact upload failed solely because workflow expected `exp084_1.5x_sl_grid_tp10_sideways_flat_full_history.json`, while the driver wrote `exp084_1.5x_sl_grid_tp10_full_history.json`. Simulator stdout contains the complete compact metrics; no values below are estimates.
- Workflow path corrected in commit `ddd1d956291822b2125212b1677bee5be201b3b3`; push triggers a second run to publish the JSON artifact. Artifact publication/checksum still pending.
- Period: 2023-01-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (1,400 days); December 2022 warmup. 100 USDT start; 1.5x; fixed 13-symbol universe; 5 bp one-way commission + 2 bp one-way slippage.
- All variants use the identical immediate-flat sideways rule: when trailing 30-day BTC regime enters +/-5% sideways band, close all open positions on the first hourly observation and open no new positions while sideways. Bull/bear rules unchanged; unknown flat. SL/TP thresholds are ROE % of initial position margin.

| 1.5x variant | Final USDT | Net return | Hourly adverse-mark max DD | SL exits | TP exits | Liquidated |
|---|---:|---:|---:|---:|---:|---|
| Immediate-flat baseline, no SL/TP | 157.668082 | +57.6681% | -46.8749% | 0 | 0 | No |
| SL5 + TP10 | 97.854789 | -2.1452% | -36.9912% | 244 | 116 | No |
| SL40 + TP10 | 238.400796 | +138.4008% | -38.9354% | 8 | 160 | No |
| SL50 + TP10 | 203.993401 | +103.9934% | -46.8080% | 6 | 160 | No |
| SL60 + TP10 | 206.906480 | +106.9065% | -46.0485% | 4 | 157 | No |
| SL70 + TP10 | 188.311181 | +88.3112% | -50.8972% | 3 | 157 | No |

- Dual-gate comparison is against the matched immediate-flat baseline, not the EXP-083 non-flat baseline. SL40 passes with +80.7327 return pp and 7.9395 pp less-negative DD; SL50 passes narrowly (+46.3253 return pp; 0.0669 pp DD improvement); SL60 passes (+49.2384 return pp; 0.8264 pp DD improvement). SL5 fails return; SL70 fails DD.
- SL40+TP10 is the strongest candidate in this matrix: highest final equity (238.400796 USDT) and least-negative DD (-38.9354%). No simulated liquidation under the same approximate model.
- Regime net contributions for SL40+TP10: bull +48.285494 USDT; bear +163.787467 USDT; sideways -73.672165 USDT; unknown 0. Sideways remains a material loss contributor despite flattening immediately at regime entry (the positions held during sideways regime observations and costs/close-out effects remain adverse).
- All candidates incur 366 rebalances and 33,592 hourly adverse checks. The run does not report a separate count for sideways-triggered forced exits in the compact stdout; do not infer it.
- Interpretation: numeric dual-gate pass is a research candidate, not promotion. Full-window in-sample result; still severe DD (-38.94% even for SL40). Must validate on chronological holdout / rolling windows, audit trade/accounting details and exchange margin rules. Hourly OHLC and static margin/liquidation proxy remain limitations. Main MEAFLOW72 and MEAFLOW-52 remain untouched.


## EXP-085 — 3x SL/TP grid with sideways regime included (hold)
- Branch: `research/exp085-3x-sl-grid-tp10-sideways-hold-full-history`; isolated from the EXP-084 research branch. Protected MEAFLOW72 and MEAFLOW-52 remain unchanged.
- Status: workflow queued/running; results pending. Do not infer results before simulator output and artifact are checked.
- Purpose: matched 3x comparison using the original regime handling, with sideways market included rather than immediate flattening or disabling entries.
- Regime policy: bull = both directions; bear = short-only; sideways = hold (no forced close; preserve the original EXP-083 simulator policy); unknown = flat.
- Matrix: same as EXP-084: matched 3x no-SL/no-TP baseline plus SL5+TP10, SL40+TP10, SL50+TP10, SL60+TP10, SL70+TP10. SL/TP are ROE % of initial position margin.
- Period: 2023-01-01 through 2026-11-01 exclusive; 1,400 scoring days; December 2022 warmup; same fixed 13-symbol universe; 100 USDT initial equity; 5 bp one-way commission + 2 bp one-way slippage.
- Execution: same frozen simulator and hourly mark-price OHLC ordering as EXP-083/084; liquidation stress check first; SL adverse extreme; TP favorable extreme; SL wins if both touched in one hourly candle.
- Acceptance: each SL/TP candidate must beat the same 3x hold-sideways baseline in both net return and hourly adverse-mark max drawdown. No promotion without chronological OOS validation and accounting audit.


### EXP-085 results — completed successfully (2026-11-30)
- Workflow run [46489773699](https://github.com/MeaAi/mea/actions/runs/46489773699), successful; job `142098896649`; artifact ID `15411526555`; artifact ZIP SHA256 `0b44b1dab62425d262cbebc62bb937b414a59eed1b8e02fc208c93ade0fa7885`.
- Tested branch commit: `422de53e216c39acc1af910de47aaa75456bc890`.
- Period: 2023-01-01 through 2026-11-01 exclusive (1,400 days); December 2022 warmup. Initial capital 100 USDT; fixed 13-symbol universe; 3x leverage; 5 bp one-way commission + 2 bp one-way slippage.
- Sideways semantics: `hold` freezes current holdings at regime rebalance; no forced close and no new entries/additions while sideways. Existing positions remain exposed and continue mark-to-market/funding. Bull both directions; bear short-only; unknown flat. 366 rebalances and 33,592 hourly adverse checks for each variant.
- Results below: final equity / net return / hourly adverse-mark max DD / SL exits / TP exits / liquidation.

| 3x variant | Final USDT | Net return | Max DD | SL exits | TP exits | Liquidated |
|---|---:|---:|---:|---:|---:|---|
| Baseline (no SL/TP) | 60.089564 | -39.9104% | -97.9772% | 0 | 0 | No |
| SL5 + TP10 | 102.218407 | +2.2184% | -52.6763% | 410 | 227 | No |
| SL40 + TP10 | 823.527669 | +723.5277% | -75.6891% | 49 | 397 | No |
| SL50 + TP10 | 1878.570514 | +1778.5705% | -66.7422% | 26 | 400 | No |
| SL60 + TP10 | 2249.651595 | +2149.6516% | -68.9805% | 17 | 399 | No |
| SL70 + TP10 | 1772.341354 | +1672.3414% | -73.0638% | 12 | 398 | No |

#### EXP-085 matched comparison and interpretation
- Matched control: 60.089564 USDT; -39.9104% return; max DD -97.9772%.
- All five SL/TP candidates numerically pass the strict dual gate versus this same 3x hold-sideways control (higher return and less-negative DD). This is a relative comparison against an extremely poor control, not evidence of acceptable absolute risk.
- Highest final equity/return: SL60+TP10 at 2249.651595 USDT (+2149.6516%); its DD is -68.9805%.
- Least-negative DD: SL5+TP10 at -52.6763%, but final equity is only 102.218407 USDT (+2.2184%). Among the high-return candidates, SL50+TP10 has the least-negative DD (-66.7422%) and final equity 1878.570514 USDT.
- Regime net contributions for SL50+TP10: bull +547.554925 USDT; bear +3260.421768 USDT; sideways -2029.406180 USDT; unknown 0. For SL60+TP10: bull +393.181449; bear +3491.931262; sideways -1735.461115; unknown 0. Sideways losses remain very large even though positions are held rather than forcibly closed.
- No simulated liquidation flags for any variant. This uses static 0.5% MMR and 1% liquidation-fee proxy and approximate cross-portfolio margin, not Binance's exact liquidation engine. Hourly OHLC cannot resolve intrabar ordering/gaps; fixed universe can create survivorship/listing-history bias.
- Disposition: RESEARCH ONLY; do not promote to MEAFLOW72. Absolute DD of -52.68% to -75.69% among candidates remains severe, and the 3x hold baseline itself loses 39.91%. The spectacular aggregate returns at SL40–70 are highly regime-dependent; bear profits are partly offset by substantial sideways losses. Require independent accounting/margin audit and chronological out-of-sample/rolling validation before considering any further step. Protected MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.


## EXP-086 — 4x SL5/40/50/60/70 + TP10, sideways hold, full-history replay (REGISTERED)
- Isolated branch: `research/exp086-4x-sl-grid-tp10-sideways-hold-full-history`, created from completed EXP-085 research branch commit `3639d5492ed76aa8088675960354536ed8afb849`. Protected MEAFLOW72 main and archived MEAFLOW-52 are unchanged.
- Purpose: exact leverage-only follow-up to EXP-085. Reuse same simulator, fixed 13-symbol universe, period, regime handling, costs and SL/TP matrix; change leverage from 3x to 4x only.
- Matrix: 4x no-SL/no-TP matched control; SL5+TP10, SL40+TP10, SL50+TP10, SL60+TP10, SL70+TP10.
- Period: 2023-01-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (1,400 scoring days); December 2022 warmup. Initial capital 100 USDT.
- Costs: 5 bp one-way commission + 2 bp one-way slippage. Fixed 13-symbol universe: BTC, ETH, BNB, XRP, ADA, DOGE, SOL, LINK, LTC, BCH, DOT, TRX, AVAX USDT perpetuals.
- Regime policy: bull both directions; bear short-only; sideways hold (freeze existing positions, no forced close and no new entries/additions); unknown flat. Trailing 30-day BTC return thresholds ±5%.
- Execution: same EXP-085 simulator; hourly mark-price OHLC; liquidation stress check first; SL adverse extreme; TP favorable extreme; SL takes precedence if both touched in one candle. SL/TP are ROE percentages of initial position margin.
- Acceptance: compare each SL/TP candidate to the same 4x hold-sideways baseline; both net return and hourly adverse-mark maximum drawdown must improve. Report final equity, net return, max DD, SL/TP exits, liquidation and regime attribution.
- Workflow: `.github/workflows/exp086-4x-sl-grid-tp10-sideways-hold-full-history.yml`; driver: `research/exp086_4x_sl_grid_tp10_sideways_hold_full_history.py`.
- Status: completed successfully; actual simulator outputs and disposition recorded below. Research-only; no promotion to main.


### EXP-086 results — completed successfully (2026-11-30)
- Workflow run [46492257200](https://github.com/MeaAi/mea/actions/runs/46492257200), successful; job `142107663306`; artifact ID `15411139636`; artifact ZIP SHA256 `a8a9e55792af5f2a6cef7232d35017e30a41678762f3fbe7581830475fd57835`.
- Tested branch commit: `3a8b57e2eb95a34aed9a29bd6e2df013ff27ed26`.
- Period: 2023-01-01 through 2026-11-01 exclusive (1,400 days); December 2022 warmup. Initial capital 100 USDT; fixed 13-symbol universe; 4x leverage; 5 bp one-way commission + 2 bp one-way slippage.
- Same EXP-085 hold-sideways semantics and hourly mark-price OHLC execution. Each candidate had 366 rebalances and 33,592 hourly adverse checks; baseline had 105 rebalances and 10,571 checks before liquidation.
- Results: final equity / net return / hourly adverse-mark max DD / SL exits / TP exits / liquidation.
  
| 4x variant | Final USDT | Net return | Max DD | SL exits | TP exits | Liquidated |
|---|---:|---:|---:|---:|---:|---|
| Baseline (no SL/TP) | 6.447385 | -93.5526% | -94.8404% | 0 | 0 | Yes |
| SL5 + TP10 | 68.803937 | -31.1961% | -62.1786% | 423 | 235 | No |
| SL40 + TP10 | 181.171529 | +81.1715% | -89.9843% | 72 | 449 | No |
| SL50 + TP10 | 333.743338 | +233.7433% | -89.9355% | 47 | 446 | No |
| SL60 + TP10 | 392.224438 | +292.2244% | -92.8510% | 32 | 449 | No |
| SL70 + TP10 | 655.584638 | +555.5846% | -89.9426% | 20 | 448 | No |

#### EXP-086 regime attribution (net contribution, USDT)
- SL40+TP10: bull +211.529309; bear +321.172734; sideways -451.530513; unknown 0.
- SL50+TP10: bull +461.379530; bear +660.351204; sideways -887.987396; unknown 0.
- SL60+TP10: bull +831.244187; bear +1030.008574; sideways -1569.028323; unknown 0.
- SL70+TP10: bull +751.641692; bear +1839.966280; sideways -2036.023334; unknown 0.
- Baseline liquidated on 2024-03-16 10:00 UTC. No candidate variant flagged liquidation.

#### EXP-086 matched comparison and 3x comparison
- Matched 4x control is severely impaired: final 6.447385 USDT, -93.5526%, max DD -94.8404%, with simulated liquidation. All five SL/TP variants improve both metrics relative to this weak control, but this is only a relative dual-gate pass and does not imply acceptable risk.
- 4x is inferior to the matched 3x EXP-085 result for every corresponding SL/TP combination: 4x final equity is lower and drawdown is more severe. For example SL50+TP10: 4x final 333.743338 / DD -89.9355% versus 3x final 1878.570514 / DD -66.7422%; SL60+TP10: 4x 392.224438 / -92.8510% versus 3x 2249.651595 / -68.9805%.
- Highest 4x final equity is SL70+TP10 (655.584638 USDT), but DD is -89.9426%. SL5+TP10 has the least-negative DD (-62.1786%) but loses 31.1961% net.
- Sideways regime remains the dominant loss source for the higher-return candidates; bear and bull contributions do not offset the extreme adverse drawdowns robustly.
- Disposition: REJECT 4x as a leverage setting; do not promote any variant to MEAFLOW72. The 4x matched baseline liquidates and the candidates have extreme DD, while all are materially worse than their 3x counterparts. Hourly OHLC, static 0.5% MMR + 1% liquidation-fee proxy, approximate cross-portfolio margin, and fixed-universe survivorship/listing-history bias remain limitations. Require independent accounting/margin audit and chronological out-of-sample/rolling validation. Protected MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.


## EXP-087 — 4x / 5x / 10x SL5/40/50/60/70/80/90 + TP10, sideways hold, full-history replay (REGISTERED)
- Isolated branch: `research/exp087-4x-5x-10x-sl-grid-tp10-full-history`, created from completed EXP-086 research ledger commit `54f123508bdd130770fee930e7ad6c6c83531b94`. Protected MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.
- Purpose: compare 4x, 5x and 10x leverage under identical conditions, testing seven stop-loss thresholds with fixed TP10.
- Matrix: for each leverage (4x, 5x, 10x), one matched no-SL/no-TP baseline plus SL5+TP10, SL40+TP10, SL50+TP10, SL60+TP10, SL70+TP10, SL80+TP10 and SL90+TP10. Total 24 simulator runs.
- Period: 2023-01-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (1,400 scoring days); December 2022 warmup. Initial equity 100 USDT; fixed 13-symbol universe; 5 bp one-way commission + 2 bp one-way slippage.
- Regime policy: bull both directions; bear short-only; sideways hold (freeze existing holdings; no forced close and no new entries/additions); unknown flat. Trailing 30-day BTC return thresholds ±5%.
- Execution: same frozen simulator as EXP-085/086; hourly mark-price OHLC; liquidation stress check first; SL adverse extreme; TP favorable extreme; SL takes precedence if both thresholds touched in one hourly candle. SL/TP are ROE percentages of initial position margin.
- Acceptance: each SL/TP candidate must improve both net return and hourly adverse-mark maximum drawdown versus the no-SL/no-TP baseline at its own leverage. Results pending; no promotion to main.
- Driver: `research/exp087_4x_5x_10x_sl_grid_tp10_full_history.py`; workflow: `.github/workflows/exp087-4x-5x-10x-sl-grid-tp10-full-history.yml`.


### EXP-087 results — completed successfully (2026-11-30)
- Corrected workflow run: [46493593836](https://github.com/MeaAi/mea/actions/runs/46493593836), conclusion success; job `142112396674`; artifact ID `15412549909`; artifact ZIP SHA256 `082cde8402ad351eeadfd3fb4340e3fbffb5de667ae900652c52036af7a2b516`.
- Tested branch commit: `1d6b6e54a950f7d70ac1c705fdb54627afaec96d`. An earlier run `46493501087` had a report metadata variable-name defect and is excluded; corrected run above is the only accepted result.
- Period: 2023-01-01 through 2026-11-01 exclusive (1,400 scoring days); December 2022 warmup. Initial capital 100 USDT; fixed 13-symbol universe; 5 bp one-way commission + 2 bp one-way slippage.
- Same EXP-085/086 frozen simulator and hold-sideways regime policy. 366 rebalances and 33,592 hourly adverse checks per candidate; baseline check counts are lower when liquidation ends the run.
- Results: final equity / net return / hourly adverse-mark max DD / SL exits / TP exits / liquidation.

| Leverage | Variant | Final USDT | Net return | Max DD | SL exits | TP exits | Liquidated |
|---:|---|---:|---:|---:|---:|---:|---|
| 4x | Baseline | 6.447385 | -93.5526% | -94.8404% | 0 | 0 | Yes |
| 4x | SL5+TP10 | 68.803937 | -31.1961% | -62.1786% | 423 | 235 | No |
| 4x | SL40+TP10 | 181.171529 | +81.1715% | -89.9843% | 72 | 449 | No |
| 4x | SL50+TP10 | 333.743338 | +233.7433% | -89.9355% | 47 | 446 | No |
| 4x | SL60+TP10 | 392.224438 | +292.2244% | -92.8510% | 32 | 449 | No |
| 4x | SL70+TP10 | 655.584638 | +555.5846% | -89.9426% | 20 | 448 | No |
| 4x | SL80+TP10 | 1000.058938 | +900.0589% | -88.8815% | 13 | 447 | No |
| 4x | SL90+TP10 | 952.985718 | +852.9857% | -89.4195% | 9 | 447 | No |
| 5x | Baseline | 2.134675 | -97.8653% | -95.5326% | 0 | 0 | Yes |
| 5x | SL5+TP10 | 33.870958 | -66.1290% | -79.0330% | 432 | 234 | No |
| 5x | SL40+TP10 | 86.634948 | -13.3651% | -87.9604% | 89 | 495 | No |
| 5x | SL50+TP10 | 194.571541 | +94.5715% | -92.1288% | 60 | 503 | No |
| 5x | SL60+TP10 | 379.384139 | +279.3841% | -91.5415% | 42 | 503 | No |
| 5x | SL70+TP10 | 301.260881 | +201.2609% | -95.7161% | 31 | 499 | No |
| 5x | SL80+TP10 | 454.868297 | +354.8683% | -96.0079% | 22 | 501 | No |
| 5x | SL90+TP10 | 576.852383 | +476.8524% | -94.1482% | 16 | 501 | No |
| 10x | Baseline | 0.000000 | -100.0000% | -94.4147% | 0 | 0 | Yes |
| 10x | SL5+TP10 | 8.449089 | -91.5509% | -92.4026% | 433 | 238 | No |
| 10x | SL40+TP10 | 0.395608 | -99.6044% | -99.8026% | 132 | 519 | No |
| 10x | SL50+TP10 | 0.264597 | -99.7354% | -99.8807% | 103 | 545 | No |
| 10x | SL60+TP10 | 0.176910 | -99.8231% | -99.9276% | 82 | 560 | No |
| 10x | SL70+TP10 | 0.027616 | -99.9724% | -99.9899% | 69 | 561 | No |
| 10x | SL80+TP10 | 0.000000 | -100.0000% | -100.0009% | 49 | 431 | Yes |
| 10x | SL90+TP10 | 0.889523 | -99.1105% | -97.7935% | 20 | 201 | Yes |

#### EXP-087 matched dual-gate comparison
- Each candidate compared only with its own leverage's no-SL/no-TP control. Numeric dual-gate pass counts: 4x 7/7; 5x 5/7 (SL5, SL40, SL50, SL60, SL90; SL70 and SL80 fail DD); 10x 1/7 (SL5 only).
- This is a relative comparison against extremely weak same-leverage controls that liquidate. It does not mean absolute risk is acceptable.
- Best final equity in the entire matrix: 4x SL80+TP10 = 1,000.058938 USDT (+900.0589%), but max DD is still -88.8815%.
- Best 4x DD: SL5+TP10 at -62.1786%, but final equity is only 68.803937 USDT (-31.1961%).
- Best 5x final equity: SL90+TP10 = 576.852383 USDT (+476.8524%), DD -94.1482%.
- 10x is catastrophic: every candidate loses at least 91.55%; SL80 and SL90 are liquidated. SL5 is the only relative dual-gate pass, but ends at just 8.449089 USDT.
- Regime net contribution for 4x SL80+TP10: bull +949.253138 USDT; bear +2320.799764 USDT; sideways -2369.993964 USDT; unknown 0. For 4x SL90: bull +870.790340; bear +2408.490966; sideways -2426.295587. For 5x SL90: bull +1416.955523; bear +1718.704645; sideways -2658.807784. Sideways losses absorb a substantial portion of bull/bear gains.
- Disposition: REJECT 5x and 10x; do not promote any configuration to MEAFLOW72. Although 4x SL80/90 show high in-sample terminal equity, their -88% to -89% drawdowns fail the project's practical risk objective. No candidate is promoted.
- Limitations: hourly OHLC cannot reconstruct intrabar order/gaps; static 0.5% maintenance margin and 1% liquidation-fee proxy are not Binance's symbol-specific leverage brackets or exact liquidation engine; cross-portfolio margin is approximate; fixed 13-symbol universe may contain survivorship/listing-history bias; full-period aggregate is in-sample. Require independent accounting/margin audit and chronological out-of-sample/rolling validation before further consideration.
- Protected MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.


### EXP-088 — 3x SL60 with TP10 vs TP15 (pending)
- Branch: `research/exp088-3x-sl60-tp10-tp15-full-history`; created from EXP-087 ledger commit `b3164a9f91d9ae0892003846febad311ba0159aa`; MEAFLOW72 main and MEAFLOW-52 archive untouched.
- Driver: `research/exp088_3x_sl60_tp10_tp15_full_history.py`; workflow: `.github/workflows/exp088-3x-sl60-tp10-tp15-full-history.yml`.
- Matched configurations: 3x no-SL/no-TP baseline, 3x SL60+TP10, 3x SL60+TP15. TP10 is deliberately rerun alongside TP15 rather than relying only on prior EXP-085 output.
- Conditions retained from EXP-085: 100 USDT; 2023-01-01 through 2026-11-01 exclusive (1,400 days); December 2022 warmup; fixed 13-symbol universe; 5bp commission + 2bp slippage one-way; bull both directions, bear short-only, sideways hold, unknown flat; BTC trailing 30-day +/-5% regime threshold; hourly mark-price OHLC; liquidation stress first; SL adverse extreme, TP favorable extreme, SL wins same-candle conflict; SL/TP thresholds are ROE % of initial position margin; static 0.5% MMR and 1% liquidation-fee proxy; approximate cross-portfolio margin.
- Acceptance: candidate must improve both net return and hourly adverse-mark maximum drawdown versus the matched 3x no-SL/no-TP control. No promotion without independent chronological out-of-sample validation.
- Status: completed successfully; final metrics and disposition are recorded in the EXP-088 result section below.


## EXP-089 — 3x SL60 + TP10 sideways-policy diagnostic (REGISTERED)
- Isolated branch: `research/exp089-3x-sl60-tp10-sideways-policy-diagnostic`, created from the completed EXP-088 research branch. Protected MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.
- Question: why does removing/flattening the sideways regime degrade results versus holding existing positions? Test the same 3x SL60+TP10 strategy under three sideways policies to isolate the effect.
- Matrix: (1) hold existing positions in sideways, no additions; (2) close at the next regime-triggered/7-day rebalance and remain flat while sideways; (3) close on the first hourly sideways observation and remain flat while sideways.
- Fixed parameters: 3x; SL60 and TP10 ROE of initial position margin; 100 USDT; Jan 1 2023 through Nov 1 2026 exclusive; 13-symbol fixed universe; 5bp commission + 2bp slippage one-way; 7-day funding lookback and rebalance; 20% cross-sectional tails; bull both directions, bear short-only, unknown flat; BTC trailing 30-day +/-5% regime thresholds.
- All three variants use identical Binance Vision fundingRate + hourly markPriceKlines, simulator, costs, execution ordering and data period. Compare final equity, net return, adverse-mark max DD, SL/TP counts, hourly forced exits, funding/price PnL, execution costs, and market-regime + entry-regime attribution.
- Status: completed successfully; final metrics and disposition are recorded in the EXP-089 result section below. Diagnostic only; no strategy promotion.


### EXP-088 results — completed successfully (2026-11-30)
- Workflow run [46495185615](https://github.com/MeaAi/mea/actions/runs/46495185615), successful; job `142118056974`; artifact ID `15414021273`.
- Branch: `research/exp088-3x-sl60-tp10-tp15-full-history`.
- Period: 2023-01-01 through 2026-11-01 exclusive; 1,400 scoring days; December 2022 warmup. Start equity 100 USDT; 3x; fixed 13-symbol universe; 5bp commission + 2bp slippage one-way.
- Results: final equity / net return / hourly adverse-mark max DD / SL exits / TP exits / liquidation.

| Variant | Final USDT | Net return | Max DD | SL exits | TP exits | Liquidated |
|---|---:|---:|---:|---:|---:|---|
| Baseline, no SL/TP | 60.089564 | -39.9104% | -97.9772% | 0 | 0 | No |
| SL60 + TP10 | 2249.651595 | +2149.6516% | -68.9805% | 17 | 399 | No |
| SL60 + TP15 | 1592.613358 | +1492.6134% | -72.9984% | 24 | 309 | No |

#### EXP-088 regime attribution and disposition
- TP10: bull +393.181449; bear +3491.931262; sideways -1735.461115; unknown 0 USDT.
- TP15: bull +248.131139; bear +2344.709465; sideways -1100.227245; unknown 0 USDT.
- TP10 exceeds TP15 ending equity by 657.038237 USDT and improves max DD by 4.0179 percentage points. Both pass the numerical dual gate against the weak matched 3x baseline, but their absolute DDs remain severe. Neither is promoted.
- The SL60+TP10 figures are repeated as the hold-policy control in EXP-089. Keep MEAFLOW72 main and archived MEAFLOW-52 unchanged.

### EXP-089 results — completed successfully (2026-11-30)
- Workflow run [46496743712](https://github.com/MeaAi/mea/actions/runs/46496743712), successful; job `142123568053`; artifact ID `15415396488`.
- Artifact SHA256: `ef2fc38657d521b86ab46c600155edabc454806146460f8cbb594c546005ac4d`.
- Branch: `research/exp089-3x-sl60-tp10-sideways-policy-diagnostic`; report: `research/EXP089_RESULTS.md`.
- Period: 2023-01-01 through 2026-11-01 exclusive; 1,400 days; December 2022 warmup. Start equity 100 USDT; 3x; SL60 + TP10 as ROE percentages of initial position margin; 13-symbol universe; 5bp commission + 2bp slippage one-way. Same data, simulator, costs and execution ordering; only sideways policy differs.
- Results: final equity / net return / hourly adverse-mark max DD / SL exits / TP exits / hourly forced exits / liquidation.

| Sideways policy | Final USDT | Net return | Max DD | SL exits | TP exits | Hourly forced exits | Liquidated |
|---|---:|---:|---:|---:|---:|---:|---|
| Hold existing positions; no additions | 2249.651595 | +2149.6516% | -68.9805% | 17 | 399 | 0 | No |
| Flat at next scheduled/regime rebalance | 1055.684545 | +955.6845% | -70.6302% | 11 | 349 | 0 | No |
| Immediate flat at first sideways hour | 257.984995 | +157.9850% | -68.6514% | 10 | 287 | 110 | No |

#### EXP-089 PnL attribution and interpretation
- Hold: price PnL +2642.807142; funding PnL +212.948626; fees 504.364826; slippage 201.739348 USDT.
- Scheduled flat: price PnL +1293.158769; funding PnL +74.784010; fees 294.472300; slippage 117.785935 USDT.
- Immediate flat: price PnL +278.364179; funding PnL +24.145796; fees 103.232704; slippage 41.292277 USDT.
- Market-regime time attribution, hold: bull +393.181449; bear +3491.931262; sideways -1735.461115; unknown 0 USDT.
- Scheduled-flat attribution: bull +634.886947; bear +839.541689; sideways -518.744091; unknown 0 USDT.
- Immediate-flat attribution: bull +105.539750; bear +176.747086; sideways -124.301841; unknown 0 USDT.
- Scheduled flattening reduced final equity by 1193.967050 USDT versus hold and worsened max DD by 1.6497 percentage points. Immediate flattening reduced final equity by 1991.666600 USDT; max DD improved only 0.3291 percentage points.
- Regime buckets are attribution by the regime during which PnL/execution was recorded, not a causal counterfactual. The results indicate flattening reduces losses recorded during sideways hours but sacrifices later bull/bear exposure and funding capture.
- Disposition: retain sideways hold for this tested configuration; neither flattening method offers a meaningful drawdown improvement. Diagnostic only; no promotion. Severe absolute DD (-68.98% even for hold) remains unacceptable. Hourly OHLC, approximate cross-margin, static MMR/liquidation-fee proxy, fixed-universe bias and in-sample period limitations remain. No simulated liquidation is not proof of live safety. MEAFLOW72 main and archived MEAFLOW-52 were not modified.


## EXP-090 — 3x SL60 + TP10 five-coin universe comparison (COMPLETED)
- Isolated branch: `research/exp090-3x-sl60-tp10-5coin-universe`, based on the completed EXP-089 research copy. Protected MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.
- Question: does restricting the trade universe to BTC, ETH, LTC, BCH and TRX improve the existing 13-symbol 3x SL60+TP10 configuration?
- Control: BTC, ETH, BNB, XRP, ADA, DOGE, SOL, LINK, LTC, BCH, DOT, TRX, AVAX. Candidate: BTC, ETH, LTC, BCH, TRX.
- Both runs use the same common 13-symbol Binance Vision data, 100 USDT starting equity, 3x leverage, SL60+TP10 (ROE of initial position margin), Jan 1 2023 to Nov 1 2026 exclusive, Dec 2022 warmup, 5bp one-way commission + 2bp one-way slippage, bull-both / bear-short-only / sideways-hold / unknown-flat policy, BTC trailing 30-day +/-5% regime threshold, hourly mark-price OHLC, liquidation-first and SL-before-TP ordering.
- Only the eligible cross-sectional trade universe differs; BTC remains the regime benchmark in both.
- Acceptance: candidate must improve BOTH net return and hourly adverse-mark max drawdown versus the 13-symbol control. No promotion without chronological out-of-sample validation and accounting audit.
- Driver: `research/exp090_3x_sl60_tp10_5coin_universe.py`; workflow: `.github/workflows/exp090-3x-sl60-tp10-5coin-universe.yml`.
- Workflow run [46519247947](https://github.com/MeaAi/mea/actions/runs/46519247947) started by branch push on 2026-11-30; job `142203201395`; currently running at ledger registration.
- Result artifact: `research-results/exp090_3x_sl60_tp10_5coin_universe.json` (to be uploaded on success).


### EXP-090 results — completed successfully (2026-11-30)
- Workflow run [46519247947](https://github.com/MeaAi/mea/actions/runs/46519247947), successful; artifact ID `15425499907`; SHA256 `f594dcc5e90aa011ca0d83c6ccf119e6b8650ed2c6217cab0997233909d598d2`.
- Branch: `research/exp090-3x-sl60-tp10-5coin-universe`; artifact: `research-results/exp090_3x_sl60_tp10_5coin_universe.json`.
- Matched control 13 symbols: final equity 2249.651595 USDT; +2149.6516%; max DD -68.9805%; 17 SL / 399 TP; no liquidation.
- Candidate 5 symbols (BTC, ETH, LTC, BCH, TRX): final equity 759.384050 USDT; +659.3840%; max DD -60.8447%; 6 SL / 180 TP; no liquidation.
- Candidate minus control: final equity -1490.267545 USDT; net return -1490.2676 percentage points; max DD improvement +8.1358 percentage points. Candidate fails the dual gate because return falls substantially, despite lower drawdown.
- Candidate regime attribution: bull -424.817454; bear +1461.591099; sideways -377.389596; unknown 0 USDT. Control attribution: bull +393.181449; bear +3491.931262; sideways -1735.461115; unknown 0 USDT.
- Candidate symbol net contribution: BTC -425.018079; ETH -88.735937; LTC +238.503382; BCH +806.876439; TRX +127.758244 USDT. Note the candidate selection results differ from the earlier full-universe symbol attribution; coin contribution is path-dependent because the cross-sectional ranking and capital allocation change when the eligible universe changes.
- Disposition: reject five-coin universe as a replacement. Lower drawdown alone is insufficient; net return must also improve. No promotion. Main MEAFLOW72 and archived MEAFLOW-52 remain unchanged.
- Caveats: hourly OHLC intrabar ambiguity; static MMR and liquidation-fee proxy; approximate cross-margin; fixed universe survivorship/listing-history bias; full-period in-sample results. Requires chronological out-of-sample validation and independent accounting audit.


### EXP-090 root-cause review (post-run code audit, 2026-12-01)
- The 13-symbol run computes k=floor(13*0.20)=2 names per tail; the five-symbol run computes k=floor(5*0.20)=1 name per tail. Thus the candidate changes both eligible universe AND number of positions per side.
- In bull/both mode at 100 USDT and 3x, each side receives 150 USDT notional. Control allocates 75 USDT notional to each of 2 names per side; five-coin candidate allocates 150 USDT to its single name per side. In bear/short-only mode, control allocates 150 USDT notional to each of 2 shorts; candidate allocates 300 USDT to its single short. Per-name notional therefore doubles in the five-coin candidate.
- This is not a pure universe-only comparison: it also changes quantile discretization, selected names, and concentration. Both runs have 366 rebalances and identical 33,592 hourly adverse checks, but 13-symbol control has 399 TP/17 SL versus candidate 180 TP/6 SL.
- Candidate's lower costs (fees 192.028919 vs 504.364826; slippage 76.809004 vs 201.739348) do not explain the lower equity. Candidate price PnL is 837.562725 vs 2642.807142 and funding PnL 90.659248 vs 212.948626. The gross alpha/selection path changed materially.
- The five-coin set was chosen after observing full-period EXP-088/EXP-089 symbol attribution, then evaluated over the same historical period. This is retrospective selection/data snooping, not a valid out-of-sample coin selection procedure.
- Next diagnostic should hold k fixed at 2 for the five-symbol universe (40% tail) and separately test k=1 on the 13-symbol universe, keeping all else fixed. These controls separate universe composition from number of selected positions/concentration. Any further coin selection must be frozen using training data only and validated on later unseen dates.
- Disposition unchanged: five-coin candidate rejected; no promotion. Protected MEAFLOW72 main and MEAFLOW-52 archive untouched.


## EXP-091 — 90-day crypto-only 13/30/50 liquidity universe replay (PREREGISTERED; RUN PENDING)
- Isolated branch: `research/exp091-90d-30-50-crypto-universe`, branched from the EXP-090 research lineage. MEAFLOW72 main and archived MEAFLOW-52 remain untouched.
- Research question: does widening the fixed 13-symbol universe to top 13, 30 or 50 crypto USD-M symbols by pre-period median quote volume improve BOTH net return and hourly adverse-mark max drawdown?
- Period: 2026-08-03 00:00 UTC through 2026-11-01 00:00 UTC exclusive (90 days); liquidity lookback 2026-07-04 through 2026-08-03 exclusive (30 complete days).
- Frozen configuration: 100 USDT; 3x; SL60 + TP10 as ROE percentages of initial position margin; 5bp one-way commission + 2bp one-way slippage; bull-both / bear-short-only / sideways-hold / unknown-flat policy; exactly 2 positions per active side across every universe; same common downloaded data and event timeline.
- Universe construction: Binance USD-M monthly archive symbols cross-checked against CoinGecko's active crypto symbol list; exclude stablecoins and explicit tokenized equity/commodity tickers/names; rank by 30-day pre-period median daily quote-asset volume. Top-N sets are nested. Require 30/30 daily lookback bars, >=99% hourly mark-price coverage and >=99% inferred funding-event coverage; abort rather than relax if fewer than 50 pass. CoinGecko is a current crypto classification reference, not historical Binance contract-status metadata.
- Driver: `research/exp091_90d_30_50_crypto_universe.py`; isolated simulator copy: `research/funding_carry_liquidation_exp091.py`; preregistration: `research/exp091_90d_30_50_crypto_universe_preregistration.md`.
- Acceptance: top13/top30/top50 must each beat the fixed MEAFLOW72 13-symbol control on net return AND improve (less negative) hourly adverse-mark max drawdown. No promotion on this in-sample 90-day period; later chronological OOS and accounting audit required.
- Status at ledger update: code committed; workflow not yet executed/verified; no performance results exist.
- Limitations: CoinGecko active list is a current snapshot and may omit assets delisted after the test; archive presence does not reconstruct official historical listing/delisting history; hourly OHLC and static margin/liquidation assumptions remain approximations.

- First workflow run [46523243690](https://github.com/MeaAi/mea/actions/runs/46523243690) failed before downloading data because the progress logger incorrectly passed `flush=True` to `json.dumps`; no simulation or result artifact was produced. Corrected in commit `4e6c57a28a89281f46b33b24b106e8406ec45fc0`.
- Corrected workflow run [46523321417](https://github.com/MeaAi/mea/actions/runs/46523321417) was observed as in progress at last status check; its execution/result artifact has not yet been verified. No PnL figures may be reported until the run completes and artifact is inspected.

### EXP-091 classification correction — rerun required (2026-12-01)
- The first successful workflow run [46523321417](https://github.com/MeaAi/mea/actions/runs/46523321417) completed and produced artifact `15427669082`, but its CoinGecko symbol-only classification admitted obvious US equities/ETFs (including SNDK, MU, KORU, SPCX, EWY and MRVL). Its PnL is invalid for the preregistered crypto-only question and must not be used for strategy decisions.
- Corrected driver commit: `5de67853513db2bea359160d80ad8b4c0493062c`. It now loads both NasdaqTrader `nasdaqlisted.txt` and `otherlisted.txt`; any symbol colliding with a current listed US equity/ETF is conservatively excluded. If either directory cannot be fetched or parsed, the run aborts rather than silently weakening classification.
- This is a conservative current-ticker collision screen, not historical point-in-time classification. It can exclude a legitimate crypto asset if it shares a ticker with a listed equity and cannot reconstruct all non-US/global listed securities. Binance USD-M archive/funding/mark history remains the futures-data eligibility evidence.
- The same frozen 90-day period, 30-day pre-period liquidity ranking, 13/30/50 universes, fixed two positions per active side, 3x, SL60/TP10, 100 USDT and cost assumptions are retained. Re-run results supersede the invalid first run only if all equity-directory checks pass.
- Protected MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.
- Corrected classification rerun: workflow [46524728077](https://github.com/MeaAi/mea/actions/runs/46524728077), commit `5de67853513db2bea359160d80ad8b4c0493062c`; observed in progress on 2026-12-01. No corrected PnL is available until the run completes and its artifact is inspected.

- Corrected rerun [46524728077](https://github.com/MeaAi/mea/actions/runs/46524728077) failed before simulation: the new equity-collision filter also excluded BTC because a US listing shares ticker BTC; the explicit BTC benchmark guard correctly aborted. Logs confirmed 492 crypto candidates after exclusions, then `BTCUSDT missing from top-50 crypto liquidity universe`. No PnL artifact was produced.
- Follow-up fix commit: `2d19805dce4740bc53eeaf23b568d5ff90d9b30e`; canonical BTC is now exempt from ticker-collision exclusion because it is the required regime benchmark. All other collision exclusions remain in force. New workflow run will determine whether the corrected universe has at least 50 fully covered eligible contracts.


### EXP-091 — completed 90-day crypto-only universe replay (2026-12-01)
- Final workflow run [46525380897](https://github.com/MeaAi/mea/actions/runs/46525380897), conclusion: success; job `142224880589`; artifact ID `15430160806`; artifact SHA256 `3ba2d1867bb049a67097b7fe6cd5059aabb8a9412692371277b5b50680f951c4`.
- Tested commit: `2d19805dce4740bc53eeaf23b568d5ff90d9b30e`; branch: `research/exp091-90d-30-50-crypto-universe`; report artifact: `exp091_90d_30_50_crypto_universe.json`.
- Final workflow passed the fail-closed crypto classification and data validation. Archive inventory: 923 symbols; CoinGecko matched: 493; 380 had complete 30-day pre-period volume; 113 daily archive errors; top-100 pool validated; 56 common symbols loaded. The final top-50 universe passed >=99% hourly mark-price and inferred funding coverage checks. NasdaqTrader ticker collision exclusion was applied; canonical BTC was exempted as the regime benchmark.
- Period: 2026-08-03 00:00 UTC through 2026-11-01 00:00 UTC exclusive (90 days); pre-period liquidity ranking: 2026-07-04 through 2026-08-03 exclusive (30 days). Initial equity 100 USDT; 3x; SL60 + TP10 as ROE % of initial position margin; 5bp one-way commission + 2bp one-way slippage; exactly 2 positions per active side; bull both sides, bear short-only, sideways hold/no additions, unknown flat. All four variants used 25 rebalances and 2,152 hourly adverse checks.
- Results (final equity / net return / hourly adverse-mark max DD / SL exits / TP exits / liquidation):
  
| Variant | Final USDT | Net return | Max DD | SL exits | TP exits | Liquidated |
|---|---:|---:|---:|---:|---:|---|
| MEAFLOW72 fixed 13 control | 134.413841 | +34.4138% | -20.1694% | 0 | 28 | No |
| Liquidity-ranked top 13 | 298.211054 | +198.2111% | -35.8643% | 2 | 29 | No |
| Liquidity-ranked top 30 | 175.554174 | +75.5542% | -43.3806% | 2 | 42 | No |
| Liquidity-ranked top 50 | 123.976583 | +23.9766% | -43.3161% | 4 | 40 | No |

- Matched deltas vs fixed-13 control: top13 final equity +163.797213 USDT / return +163.7973 percentage points / DD improvement -15.6949 pp; top30 +41.140333 USDT / +41.1404 pp / DD improvement -23.2112 pp; top50 -10.437258 USDT / -10.4372 pp / DD improvement -23.1467 pp. A negative DD-improvement value means the candidate's drawdown became more severe.
- Strict dual gate (net return higher AND max DD less negative than control): all three liquidity-ranked candidates FAIL. Top13 has the best return but drawdown worsens from -20.17% to -35.86%; top30 and top50 also worsen DD, and top50 also lowers return. No candidate promoted; MEAFLOW72 and archived MEAFLOW-52 remain untouched.
- Regime net contribution (USDT): fixed13 bull +27.121521, bear +22.457932, sideways -15.165612; top13 bull +5.945914, bear +121.152867, sideways +71.112273; top30 bull +57.212437, bear +27.537732, sideways -9.195995; top50 bull +11.987906, bear +19.523397, sideways -7.534720. These are attribution buckets, not causal counterfactuals.
- Data classification details: CoinGecko public active-coin list (21,137 rows) cross-checked against NasdaqTrader current US equity/ETF directories (12,928 tickers; Nasdaq-listed 5,606, other-listed 7,323). These are current snapshots, not historical point-in-time metadata. The collision screen can exclude legitimate crypto tickers that collide with US securities and cannot prove global historical listing status.
- Run history: first run [46523243690](https://github.com/MeaAi/mea/actions/runs/46523243690) failed in progress logging before data download; second [46523321417](https://github.com/MeaAi/mea/actions/runs/46523321417) produced invalid non-crypto equity/ETF inclusions and its PnL is discarded; third [46524728077](https://github.com/MeaAi/mea/actions/runs/46524728077) aborted because BTC benchmark was caught by ticker collision filter; final run [46525380897](https://github.com/MeaAi/mea/actions/runs/46525380897) applied the BTC benchmark exemption and completed successfully. Invalid/aborted runs produced no accepted performance result.
- Interpretation: expanding from 13 to 30/50 did not improve the risk-return pair. The top-13 result is a high-return but higher-drawdown alternative and fails the project's risk gate. The fixed MEAFLOW72 control has the best drawdown among tested universes. No universe-size change is adopted.
- Limitations: 90-day window is in-sample screening only; CoinGecko/NasdaqTrader lists are current snapshots; Binance archive availability does not prove exact historical contract status; hourly OHLC cannot resolve intrahour order/gaps; 0.5% maintenance margin and 1% liquidation-fee assumptions are simplified proxies, not Binance's exact cross-margin engine. No live orders were placed; no simulated liquidation is not evidence of live safety. Chronological out-of-sample validation and independent accounting audit are required before any candidate consideration.
- Preregistration status updated: completed, all 13/30/50 candidates rejected under the dual gate. Earlier "RUN PENDING" lines above are historical registration notes superseded by this result section.


## EXP-095 — 30-day liquidity refresh with exit-wait replacement (REGISTERED; RUNNING)
- Isolated branch: `research/exp095-monthly-liquidity-exit-wait`, based on the completed EXP-091 research lineage. MEAFLOW72 main and archived MEAFLOW-52 remain untouched.
- Preregistration: `research/exp095_monthly_liquidity_exit_wait_preregistration.md`.
- Starting universe: exact EXP-091 liquidity-ranked top-13 from its verified artifact: BTCUSDT, SOLUSDT, ZECUSDT, HYPEUSDT, BANKUSDT, DOGEUSDT, BNBUSDT, AKEUSDT, ADAUSDT, 1000PEPEUSDT, WLDUSDT, DEXEUSDT, AAVEUSDT.
- Candidate pool: EXP-091 validated top-50 crypto-only symbols. Monthly scans: 2026-09-02 and 2026-10-02 UTC; rank by median quote volume over prior 30 completed UTC daily candles. At most one replacement per scan: weakest current member versus highest-ranked outsider, only if outsider is strictly more liquid.
- Exit-wait behavior: if outgoing symbol has an open position, freeze that existing quantity, prohibit new entries/add-ons, and wait for ordinary SL/TP exit. Activate incoming symbol at the first hourly close where outgoing quantity reaches zero; eligible for the next scheduled portfolio rebalance. One pending replacement maximum; skip a later scan while pending.
- Matched settings retained from EXP-091: 90 days (2026-08-03 to 2026-11-01 exclusive), 100 USDT, 3x, SL60 + TP10 ROE, 5 bp one-way commission, 2 bp one-way slippage, two positions per permitted side, same BTC regime policy and same validated data pool.
- Controls: MEAFLOW72 fixed-13 (134.413841 USDT, +34.4138%, DD -20.1694%) and EXP-091 static liquidity top-13 (298.211054 USDT, +198.2111%, DD -35.8643%). Note: 298.21 USDT is final equity, not net profit; the static top-13 result fails the project DD gate against MEAFLOW72.
- Workflow run [46619786222](https://github.com/MeaAi/mea/actions/runs/46619786222), branch `research/exp095-monthly-liquidity-exit-wait`; syntax-check passed; 90-day replay in progress at ledger update. No EXP-095 performance result is available yet.
- Acceptance: net return must exceed MEAFLOW72 fixed-13 AND hourly adverse-mark maximum DD must be less negative; also report matched deltas versus EXP-091 static top-13. No promotion before accounting audit and chronological OOS validation.
- Caveats: candidate pool is restricted to EXP-091 validated top-50 rather than all Binance contracts; hourly OHLC and static liquidation assumptions remain approximations; no live orders.


## EXP-095 — 30-day liquidity refresh with exit-wait replacement (COMPLETED; REJECTED)
- Workflow: [run 46619786222](https://github.com/MeaAi/mea/actions/runs/46619786222), completed successfully. Artifact id: 15470934293; SHA-256 `43f46714af4a5b4e3c7d3603d11e1c933f13095b7f2d783af2038afae7c352a2`.
- Test period: 2026-08-03 00:00 UTC to 2026-11-01 00:00 UTC exclusive; initial equity 100 USDT; 3x; SL60 + TP10 ROE; 5 bp one-way commission; 2 bp one-way slippage; 2 positions per permitted side; 2,152 hourly adverse checks. No simulated liquidation.
- Results:
  | Strategy | Final equity | Net return | Hourly adverse-mark max DD |
  |---|---:|---:|---:|
  | MEAFLOW72 fixed-13 | 134.413841 USDT | +34.4138% | -20.1694% |
  | EXP-091 static liquidity top-13 | 298.211054 USDT | +198.2111% | -35.8643% |
  | EXP-095 monthly refresh + exit wait | 318.519491 USDT | +218.5195% | -38.4166% |
- EXP-095 accounting: price PnL +222.616158 USDT; funding PnL +0.738013; trading fees 3.453345; slippage 1.381335. 2 SL exits, 29 TP exits, 25 portfolio rebalances.
- Compared with MEAFLOW72: final equity +184.105650 USDT and return +184.1057 percentage points, but DD worsened by 18.2472 percentage points. Dual gate FAIL.
- Compared with EXP-091 static top-13: final equity +20.308437 USDT / return +20.3084 pp, but DD worsened by 2.5523 pp. Dual gate FAIL.
- Scan 2026-09-02 UTC: DEXEUSDT (30d median quote volume 15,602,868.71) replaced immediately by ENAUSDT (114,116,718.96); no open outgoing position at scan time.
- Scan 2026-10-02 UTC: BANKUSDT (7,691,598.47) selected for removal and UNIUSDT (383,116,432.99) selected as incoming. BANKUSDT had an open position; new entries/add-ons were prohibited and the existing quantity was held. The ordinary exit did not occur before the test ended, so this replacement remained pending and UNIUSDT was not activated. Pending age at test end: approximately 30 days. No forced close.
- End universe therefore retained BANKUSDT and ENAUSDT; UNIUSDT was not yet active. One immediate swap completed; one pending swap unresolved; no scans skipped due to an existing pending replacement.
- Disposition: REJECTED. Higher return did not come with lower drawdown; do not promote. MEAFLOW72 main remains unchanged. This in-sample screen does not justify live use; simulator remains an hourly OHLC / approximate liquidation model and candidate pool is EXP-091 validated top-50 only.


## EXP-096 — monthly five-candidate liquidity refresh with exit-wait (REGISTERED; COMPLETED; REJECTED)
- Isolated branch: `research/exp096-monthly-five-candidate-liquidity`, created from completed EXP-095 lineage. MEAFLOW72 main and archived MEAFLOW-52 are untouched.
- Rule: every 30 days, rank the validated EXP-091 top-50 crypto candidate pool by median quote volume over the prior 30 completed UTC daily candles. Compare up to five highest-ranked outside coins with up to five weakest current coins, pairing best outsider with weakest incumbent. Replace only when incoming median quote volume is strictly higher than outgoing; stop at first pair where incumbent is at least as liquid. Up to five replacements may be initiated per monthly scan.
- Exit wait: if an outgoing coin has an open position, preserve its existing quantity and prohibit new entries/add-ons; activate its incoming replacement only after natural position exit. Multiple pending replacements may coexist. Later monthly scans still execute and exclude already reserved outgoing/incoming symbols.
- Retains EXP-095's 90-day window (2026-08-03 to 2026-11-01 exclusive), 100 USDT, 3x, SL60/TP10 ROE, 5 bp one-way commission, 2 bp one-way slippage, two positions per permitted side, regime policy and validated data pool. Compare against MEAFLOW72 fixed-13 and EXP-091 static top-13; dual acceptance gate remains higher net return AND less-negative hourly adverse-mark max DD.
- Driver: `research/exp096_monthly_five_candidate_liquidity.py`; isolated simulator: `research/funding_carry_liquidation_exp096.py`; workflow: `.github/workflows/exp096-monthly-five-candidate-liquidity.yml`.
- Status: registered only; no performance result exists until GitHub Actions completes and its JSON artifact is inspected. In-sample screening only; not promotion or live-trading approval.


## EXP-096 — monthly five-candidate liquidity refresh with exit-wait (COMPLETED; REJECTED)
- Workflow: [run 46624103575](https://github.com/MeaAi/mea/actions/runs/46624103575), completed successfully. Artifact id: 15473468265; artifact SHA-256: `a9e9ea1bd922ec5821f748c59a808515c46c84c9ffe7800522996959b8972065`.
- Test period: 2026-08-03 00:00 UTC to 2026-11-01 00:00 UTC exclusive (90 days); starting equity 100 USDT; 3x; SL60 + TP10 ROE; 5 bp one-way commission; 2 bp one-way slippage; two positions per permitted side; 2,152 hourly adverse checks. No simulated liquidation.
- Results:
  | Strategy | Final equity | Net return | Hourly adverse-mark max DD |
  |---|---:|---:|---:|
  | MEAFLOW72 fixed-13 | 134.413841 USDT | +34.4138% | -20.1694% |
  | EXP-091 static liquidity top-13 | 298.211054 USDT | +198.2111% | -35.8643% |
  | EXP-096 monthly five-candidate refresh + exit wait | 114.761386 USDT | +14.7614% | -36.0778% |
- Compared with MEAFLOW72: final equity -19.652455 USDT; net return -19.6524 percentage points; drawdown worsened by 15.9084 percentage points. Dual gate FAIL.
- Compared with EXP-091 static top-13: final equity -183.449668 USDT; net return -183.4497 pp; drawdown worsened by 0.2135 pp. Dual gate FAIL.
- Accounting: price PnL +18.609843 USDT; funding PnL +0.531633; trading fees 3.128649; slippage 1.251440; 3 stop-loss exits; 33 take-profit exits; 25 portfolio rebalances; 0 sideways exits.
- Refresh events:
  - 2026-09-02 UTC: DEXEUSDT→ENAUSDT, BANKUSDT→UNIUSDT, AKEUSDT→AVAXUSDT, AAVEUSDT→TAOUSDT all swapped immediately. WLDUSDT→ONDOUSDT was rejected because WLD was more liquid.
  - 2026-10-02 UTC: AVAXUSDT→AKEUSDT swapped immediately; TAOUSDT→FILUSDT was rejected because TAO was more liquid.
  - Total: 5 completed swaps; 0 pending at test end; 0 scans skipped due to pending swaps. The second scan reversed the prior AKE→AVAX change (AVAX→AKE) because the measured 30-day liquidity ranking changed.
- Disposition: REJECTED. It failed both parts of the MEAFLOW72 dual gate: return was lower and drawdown materially worse. Do not promote; do not change MEAFLOW72 main or archived MEAFLOW-52. In-sample 90-day screening only; hourly OHLC and simplified liquidation assumptions remain limitations; no live orders.


## EXP-097 — weekly five-candidate liquidity refresh with exit-wait (REGISTERED; RUN PENDING)
- Isolated branch: `research/exp097-weekly-five-candidate-liquidity`, forked from the completed EXP-096 research branch. MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.
- Change from EXP-096: scan every 7 calendar days instead of every 30 days. At each scan, rank the same validated EXP-091 top-50 candidate pool by median quote volume over the previous 30 completed UTC daily candles.
- Candidate replacement is otherwise unchanged: compare up to five highest-ranked outsiders against up to five weakest current members; pair best outsider with weakest incumbent; replace only if incoming liquidity is strictly greater; stop at the first failed comparison. Up to five replacements per weekly scan.
- Exit-wait is unchanged: preserve open outgoing position quantity, prohibit new entries/add-ons, and activate incoming coin only after natural exit. Multiple pending swaps may coexist; later weekly scans continue while excluding reserved outgoing/incoming symbols.
- Matched replay: same 90-day period (2026-08-03 to 2026-11-01 exclusive), initial 100 USDT, 3x, SL60/TP10 ROE, 5 bp one-way commission, 2 bp one-way slippage, two positions per permitted side, same regime policy, candidate pool and data coverage rules.
- Weekly scan dates: 2026-08-10 through 2026-10-26 UTC (12 scans). Each scan uses only the prior 30 completed UTC daily candles.
- Acceptance gate unchanged: net return must exceed MEAFLOW72 fixed-13 AND hourly adverse-mark max DD must be less negative. EXP-091 static top-13 is also reported as a secondary comparison. No promotion before accounting audit and chronological OOS validation.
- Drivers: `research/exp097_weekly_five_candidate_liquidity.py`, `research/funding_carry_liquidation_exp097.py`; workflow `.github/workflows/exp097-weekly-five-candidate-liquidity.yml`.
- Status: preregistered; results pending GitHub Actions replay and artifact inspection. In-sample screening only; no live orders.


## EXP-098 — weekly single-best-coin liquidity refresh with exit-wait (REGISTERED; RUN PENDING)
- Isolated branch: `research/exp098-weekly-single-best-liquidity`, created from completed EXP-097 research branch. EXP-097 remains unchanged; MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.
- User-requested change: keep the portfolio at 13 coins and scan weekly, but evaluate only ONE incoming coin per scan: the highest-liquidity outsider in the validated EXP-091 top-50 pool. Compare it only with the weakest non-pending current portfolio coin. Replace only if the single best outsider has strictly higher 30-day median quote volume. If it fails, do not test the second-best outsider. Maximum one swap or pending swap request per weekly scan.
- Exit-wait unchanged: if outgoing coin has an open position, freeze its existing quantity, prohibit new entries/add-ons, and activate incoming coin only after natural exit. Already reserved outgoing/incoming symbols are excluded from later weekly candidate comparisons.
- Weekly scan dates: 2026-08-10 through 2026-10-26 UTC (12 scans); same 90-day period 2026-08-03 to 2026-11-01 exclusive; initial 100 USDT; 3x; SL60/TP10 ROE; 5 bp one-way commission; 2 bp one-way slippage; two positions per permitted side; same BTC regime policy and validated top-50 pool.
- Acceptance remains strict: candidate net return must exceed MEAFLOW72 fixed-13 AND hourly adverse-mark maximum DD must be less negative. EXP-091 static top-13 and EXP-097 weekly five-candidate are secondary controls. No promotion before accounting audit and chronological OOS validation.
- Drivers: `research/exp098_weekly_single_candidate_liquidity.py`, `research/funding_carry_liquidation_exp098.py`; workflow: `.github/workflows/exp098-weekly-single-best-liquidity.yml`.
- Status at registration: implementation and replay pending. No EXP-098 result exists until GitHub Actions completes and its JSON artifact is inspected. In-sample screening only; no live orders.


## EXP-098 — weekly single-best-coin liquidity refresh with exit-wait (COMPLETED; REJECTED)
- Canonical workflow: [run 46631932547](https://github.com/MeaAi/mea/actions/runs/46631932547), conclusion success; job completed and JSON artifact inspected. Artifact ID `15478428357`; branch `research/exp098-weekly-single-best-liquidity`; tested driver commit `2ce32a4470bcd0e340f3e8a6436a37f90870e329`.
- Period: 2026-08-03 00:00 UTC through 2026-11-01 00:00 UTC exclusive (90 days); initial equity 100 USDT; 3x; SL60/TP10 ROE; 5 bp one-way commission; 2 bp one-way slippage; two positions per permitted side; 2,152 hourly adverse checks. No simulated liquidation.
- Candidate rule: weekly scan; evaluate only the single highest-ranked outside coin against the weakest non-pending current coin; strict higher-liquidity condition; no second-best fallback; at most one replacement request per scan. Exit-wait preserves open outgoing quantity, blocks new entries/add-ons, and activates incoming only after natural exit.
- Results (final equity / net return / hourly adverse-mark max DD):
  | Strategy | Final USDT | Net return | Max DD |
  |---|---:|---:|---:|
  | MEAFLOW72 fixed-13 control | 134.413841 | +34.4138% | -20.1694% |
  | EXP-098 weekly single-best refresh | 114.796969 | +14.7970% | -35.8428% |
- Matched deltas vs MEAFLOW72: final equity -19.616872 USDT; net return -19.6168 percentage points; max-DD improvement -15.6734 pp (drawdown worsened). Strict dual gate FAIL.
- EXP-098 accounting: price PnL +18.446308 USDT; funding PnL +0.549108; trading fees 2.998907; slippage 1.199540; 3 stop-loss exits; 34 take-profit exits; 25 portfolio rebalances; no liquidation.
- Twelve weekly scans were evaluated; nine replacements completed, three weekly scans retained the incumbent because it was more liquid, and two replacements waited for natural exit before activating. Completed swaps: AAVEUSDT→ONDOUSDT (0h); DEXEUSDT→KAITOUSDT (0h); ONDOUSDT→UNIUSDT (0h); BANKUSDT→ENAUSDT (0h); KAITOUSDT→TRUMPUSDT (19h); AKEUSDT→TAOUSDT (0h); TRUMPUSDT→AKEUSDT (74h); AKEUSDT→AVAXUSDT (0h); TAOUSDT→FILUSDT (0h). No pending swaps remained at test end. Final active universe: BTCUSDT, SOLUSDT, ZECUSDT, HYPEUSDT, DOGEUSDT, BNBUSDT, ADAUSDT, 1000PEPEUSDT, WLDUSDT, UNIUSDT, ENAUSDT, AVAXUSDT, FILUSDT.
- Regime net contribution: bull -7.973453 USDT; bear +45.896624; sideways -23.126202; unknown 0. Sideways and bull attribution buckets are negative; these are accounting attributions, not causal counterfactuals.
- Artifact metadata defect: although the report's experiment title and branch identify EXP-098 and each weekly scan records `evaluated_single_best_candidate` with `max_candidates: 1`, the driver's results dictionary mistakenly labels the candidate object `EXP097_weekly_five_candidate_refresh_exit_wait`, and the log prefix also says EXP097. The inspected candidate object itself is the EXP-098 single-best run (its scan records confirm max_candidates=1). Do not interpret the stale key as an EXP-097 rerun. Correct this naming in the driver/report and rerun or generate a corrected report artifact before relying on automated comparisons.
- Disposition: REJECTED; do not promote. MEAFLOW72 main and archived MEAFLOW-52 remain untouched. This is a 90-day in-sample screen, not chronological OOS validation. Hourly OHLC and simplified 0.5% maintenance-margin / 1% liquidation-fee assumptions remain limitations; no live orders were placed.


## EXP-099 — every-two-months single-best-coin liquidity refresh with exit-wait (REGISTERED; RESULT PENDING)
- Isolated branch: `research/exp099-bi-monthly-single-best-liquidity`, created from the completed EXP-098 research branch. EXP-098 and EXP-097 remain unchanged; MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.
- User-requested change: keep the 13-coin portfolio and evaluate only the single highest-ranked outsider against the weakest non-pending current member, but scan every 60 calendar days rather than weekly. Strictly higher 30-day median quote volume is required; if the best outsider fails, do not evaluate the second-best candidate. At most one swap/pending request per scan.
- Scan schedule for the matched 90-day replay: 2026-10-02 UTC (60 days after 2026-08-03). Ranking uses the prior 30 completed UTC daily candles (2026-09-02 through 2026-10-01). The 90-day window therefore contains one scheduled scan; this is an intentional frequency test, not evidence of repeated two-month cycles.
- Exit-wait: preserve the outgoing open position quantity, prohibit new entries/add-ons, and activate incoming only after natural exit. Existing pending outgoing/incoming symbols are excluded from later scans.
- Matched replay retains EXP-098 / EXP-091 inputs: 2026-08-03 00:00 UTC to 2026-11-01 00:00 UTC exclusive; initial 100 USDT; 3x; SL60/TP10 ROE; 5 bp one-way commission; 2 bp one-way slippage; two positions per permitted side; same BTC regime policy, validated EXP-091 top-50 candidate pool and >=99% mark/funding coverage validation.
- Controls: MEAFLOW72 fixed-13 (134.413841 USDT, +34.4138%, hourly adverse-mark DD -20.1694%) and EXP-091 static top-13 (298.211054 USDT, +198.2111%, DD -35.8643%). Primary acceptance remains both higher net return AND less-negative hourly adverse-mark max DD than MEAFLOW72.
- Drivers: `research/exp099_bimonthly_single_candidate_liquidity.py`, `research/funding_carry_liquidation_exp099.py`; workflow `.github/workflows/exp099-bi-monthly-single-best-liquidity.yml`; artifact expected `research-results/exp099_bimonthly_single_candidate_liquidity.json`.
- Corrected report key is EXP-099-specific; EXP-098's stale EXP-097 result-key defect is not carried forward.
- Status: completed; see the inspected result section below. In-sample 90-day screening only; no live orders; no promotion without accounting audit and chronological OOS validation.


## EXP-099 — every-two-months single-best-coin liquidity refresh with exit-wait (COMPLETED; REJECTED)
- Canonical GitHub Actions run: [46634474123](https://github.com/MeaAi/mea/actions/runs/46634474123), conclusion success; replay and artifact upload succeeded. Artifact ID `15480367473`; artifact `exp099_bimonthly_single_candidate_liquidity.json`; tested branch `research/exp099-bi-monthly-single-best-liquidity`; head commit `2a352eb34ec3aa11cf2a23420b7ff8955cbb877e`.
- Period: 2026-08-03 00:00 UTC through 2026-11-01 00:00 UTC exclusive (90 days); initial equity 100 USDT; 3x; SL60/TP10 ROE; 5 bp one-way commission; 2 bp one-way slippage; two positions per permitted side; 2,152 hourly adverse checks. No simulated liquidation.
- Only one 60-day scan occurred in this 90-day window: 2026-10-02 00:00 UTC, ranked using 2026-09-02 through 2026-10-01 completed UTC daily candles. The single best outsider was UNIUSDT (30-day median quote volume 383,116,432.99) versus weakest current member DEXEUSDT (6,530,176.10). DEXEUSDT→UNIUSDT swapped immediately; outgoing coin had no open position (wait 0 hours). One swap completed; no pending swap remained at test end.
- Results (final equity / net return / hourly adverse-mark max DD):
  | Strategy | Final USDT | Net return | Max DD |
  |---|---:|---:|---:|
  | MEAFLOW72 fixed-13 control | 134.413841 | +34.4138% | -20.1694% |
  | EXP-091 static liquidity top-13 | 298.211054 | +198.2111% | -35.8643% |
  | EXP-099 every-two-months single-best refresh | 227.164081 | +127.1641% | -53.8457% |
- Compared with MEAFLOW72: final equity +92.750240 USDT; net-return improvement +92.7503 percentage points; max-DD improvement -33.6763 percentage points (drawdown worsened). Strict dual gate FAIL.
- Compared with EXP-091 static top-13: final equity -71.046973 USDT; net-return change -71.0470 percentage points; max-DD improvement -17.9814 percentage points (drawdown worsened).
- Accounting: price PnL +131.137587 USDT; funding PnL +0.630369; trading fees 3.288486; slippage 1.315389. Reconciliation: 100 + 131.137587 + 0.630369 - 3.288486 - 1.315389 = 227.164081 USDT. 3 stop-loss exits; 28 take-profit exits; 25 portfolio rebalances; no liquidation.
- Disposition: REJECTED. It increased net return but substantially worsened hourly adverse-mark maximum drawdown versus MEAFLOW72; do not promote. MEAFLOW72 main and archived MEAFLOW-52 remain unchanged. The 90-day window contains only one bi-monthly scan, so this is a single-scan in-sample screen, not evidence of stable repeated two-month performance. Hourly OHLC and simplified liquidation assumptions remain limitations; no live orders.


## EXP-100 — 24-month every-60-day single-best liquidity refresh (COMPLETED; REJECTED)
- Isolated branch: `research/exp100-24m-bimonthly-liquidity`, forked from completed EXP-099 research lineage. MEAFLOW72 main and archived MEAFLOW-52 remain untouched.
- User request: rerun the last two-monthly single-best-liquidity test over 24 months.
- Period: 2024-11-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive; initial equity 100 USDT; 3x; SL60/TP10 ROE; 5 bp one-way commission; 2 bp one-way slippage; two positions per permitted side; same BTC regime policy.
- Portfolio remains 13 coins. Initial 13 selected by trailing 30 completed UTC daily candles ending 2024-10-31. Every 60 calendar days, evaluate only the single highest-ranked outsider against the weakest non-pending incumbent using median quote volume over the preceding 30 completed UTC daily candles. Swap only if strictly more liquid; if outgoing position is open, freeze existing quantity and wait for natural exit, blocking new entries/add-ons.
- Candidate screen is the subset of the EXP-099 validated top-50 list plausibly available before the test window; all symbols must pass >=99% mark-price and funding coverage over the full 24 months. This avoids admitting late-listed contracts but retains hindsight/survivorship bias because the candidate screen originates from a 2026 list.
- Controls: MEAFLOW72 fixed-13 and static initial liquidity top-13, both run over identical 24-month data and costs. Primary acceptance requires EXP-100 to beat MEAFLOW72 on BOTH net return and less-negative hourly adverse-mark max DD.
- Driver: `research/exp100_24m_bimonthly_single_candidate.py`; simulator: `research/funding_carry_liquidation_exp100.py`; workflow: `.github/workflows/exp100-24m-bimonthly-liquidity.yml`.
- Workflow run [46635875508](https://github.com/MeaAi/mea/actions/runs/46635875508); syntax check passed; replay pending at registration. No metrics may be reported until the workflow succeeds and its JSON artifact is inspected. No live orders.


### EXP-100 inspected result
- Canonical GitHub Actions run [46635875508](https://github.com/MeaAi/mea/actions/runs/46635875508), conclusion success; syntax check, 24-month replay and artifact upload all succeeded. Artifact ID `15481581890`; ZIP `exp100-result.zip`; JSON `exp100_24m_bimonthly_single_candidate.json`; branch `research/exp100-24m-bimonthly-liquidity`; run head `32ae28f8ceb964a3a37f64ab637a4914cc6df18b`.
- Period: 2024-11-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (730 days). Initial 100 USDT; 3x; SL60/TP10 ROE; 5 bp one-way commission; 2 bp one-way slippage; two positions per side; same frozen regime policy (bull=both, bear=short_only, sideways=hold, unknown=flat), 7-day funding lookback and rebalance, 20% cross-sectional tails. All three portfolios use the same period, simulator, costs and risk settings.
- Coverage: 31 of 32 screened symbols passed mark/funding coverage; TLMUSDT failed the >=99% coverage/gap test and was excluded. All 13 fixed-control symbols passed. No daily archive errors. Initial top-13: BTCUSDT, ETHUSDT, SOLUSDT, 1000PEPEUSDT, DOGEUSDT, WIFUSDT, WLDUSDT, BNBUSDT, TIAUSDT, XRPUSDT, 1000SHIBUSDT, TAOUSDT, AVAXUSDT.
- Twelve 60-day scans were performed. Eleven replacements completed immediately; one scan retained the incumbent because it was more liquid. No outgoing position was open at a replacement request, so there were zero exit-wait hours and no pending swaps at the end. Final universe: BTCUSDT, ETHUSDT, SOLUSDT, 1000PEPEUSDT, DOGEUSDT, BNBUSDT, XRPUSDT, AVAXUSDT, ADAUSDT, ZECUSDT, WLDUSDT, UNIUSDT, TAOUSDT.
- Results (final equity / net return / hourly adverse-mark max DD):
  | Strategy | Final USDT | Net return | Max DD |
  |---|---:|---:|---:|
  | MEAFLOW72 fixed-13, 24-month matched control | 192.180178 | +92.1802% | -68.9805% |
  | Static initial liquidity top-13 | 139.377859 | +39.3779% | -83.6204% |
  | EXP-100 60-day single-best liquidity refresh | 108.877033 | +8.8770% | -85.9377% |
- Matched deltas vs the 24-month MEAFLOW72 fixed-13 control: final equity -83.303145 USDT; net return -83.3032 percentage points; max-DD improvement -16.9572 pp (drawdown worsened). Strict dual gate FAIL. Versus static initial top-13: final equity -30.500826 USDT; net return -30.5009 pp; max-DD improvement -2.3173 pp (drawdown worsened).
- EXP-100 accounting: price PnL +106.451956 USDT; funding PnL +19.533273; trading fees 83.649593; slippage 33.458604. Rounded reconciliation: 100 + 106.451956 + 19.533273 - 83.649593 - 33.458604 = 108.877032 USDT; reported final equity 108.877033 USDT, a 0.000001 USDT rounding difference. 16 stop-loss exits; 205 take-profit exits; 172 portfolio rebalances; 17,512 hourly adverse checks; no simulated liquidation; no pending liquidity swaps.
- The 24-month matched fixed-13 control result (+92.1802%, DD -68.9805%) is specific to this 730-day replay and must not be confused with the earlier 90-day MEAFLOW72 baseline (+34.4138%, DD -20.1694%). The two windows are not directly comparable.
- Limitations: candidate screen is inherited from the EXP-099 2026 validated list, creating survivorship/hindsight-universe bias despite causal scoring; 31 symbols passed full-window coverage filtering; public archives do not prove historical contract eligibility; hourly OHLC and static margin/liquidation assumptions approximate rather than reproduce Binance liquidation. No live orders.
- Disposition: REJECTED; EXP-100 underperformed the matched MEAFLOW72 control on both return and max drawdown. Do not promote. MEAFLOW72 main and archived MEAFLOW-52 remain unchanged. Chronological OOS validation was not pursued because the candidate failed the primary dual gate.


## EXP-101 — 24-month every-60-day single-best gainer/loser refresh (REGISTERED; RESULT PENDING)
- Isolated branch: `research/exp101-60d-gainers-losers`, forked from the completed EXP-100 research branch. EXP-100 remains unchanged; MEAFLOW72 main and archived MEAFLOW-52 remain untouched.
- Question: does momentum-extreme candidate selection (gainers or losers) outperform the EXP-100 liquidity-based selection when all other settings and data are held constant?
- Period: 2024-11-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (730 days); initial equity 100 USDT; 3x; SL60/TP10 ROE; 5 bp one-way commission; 2 bp one-way slippage; two positions per permitted side; same frozen BTC regime policy.
- Initial universe remains the same 30-day median quote-volume top-13 as EXP-100, isolating only the dynamic replacement ranking method. Every 60 days, calculate trailing 30-calendar-day close-to-close return from completed UTC daily candles for the validated candidate pool.
- Two separate variants, each evaluating only ONE outsider per scan and allowing at most one swap request per scan:
  1. GAINERS: highest-return outsider replaces the lowest-return non-pending incumbent only if its trailing return is strictly higher.
  2. LOSERS: lowest-return outsider replaces the highest-return non-pending incumbent only if its trailing return is strictly lower. Implementation uses negated returns so the simulator's higher-score-is-better ranking remains deterministic.
- Exit-wait is unchanged: if outgoing coin has an open position, freeze its existing quantity, block new entries/add-ons, and activate incoming coin only after natural exit.
- Matched controls: MEAFLOW72 fixed-13 and static initial liquidity top-13, same 24-month period, same data, costs, leverage, SL/TP, regime policy and simulator. EXP-100 is also retained as historical context, but not substituted for the matched control.
- Candidate screen and coverage validation are inherited from EXP-100. Survivorship/hindsight universe bias remains; public archives do not prove historical contract eligibility; hourly OHLC and simplified liquidation assumptions remain limitations.
- Acceptance: each variant must beat the matched MEAFLOW72 control on BOTH net return and less-negative hourly adverse-mark max drawdown. No promotion from in-sample results; no live orders.
- Drivers: `research/exp101_24m_bimonthly_gainers_losers.py`, `research/funding_carry_liquidation_exp101.py`; workflow: `.github/workflows/exp101-24m-bimonthly-gainers-losers.yml`; result expected at `research-results/exp101_24m_bimonthly_gainers_losers.json`.
- Reproducibility: loaded funding/mark data and daily-candle maps are explicitly reinserted in sorted symbol order after concurrent downloads; equal-score tie-breaks use symbol order.
- **Verified result (GitHub Actions run 46678172926, success; artifact 15504386476; head SHA `8233823c445952c066b9ae1485b508712e911c93`):**

| Variant | Final equity | Net return | Hourly adverse-mark max DD | vs MEAFLOW72 final equity | vs MEAFLOW72 return Δ | DD improvement Δ | Dual gate |
|---|---:|---:|---:|---:|---:|---:|---|
| MEAFLOW72 fixed-13 control | 192.180178 | +92.1802% | -68.9805% | — | — | — | Baseline |
| Static initial liquidity top-13 | 139.377859 | +39.3779% | -83.6204% | — | — | — | Control |
| EXP-101 gainers | 171.006883 | +71.0069% | -74.9429% | -21.173295 | -21.1733 pp | -5.9624 pp | FAIL |
| EXP-101 losers | 633.986588 | +533.9866% | -73.1542% | +441.806410 | +441.8064 pp | -4.1737 pp | FAIL |
- Both variants ran 12 scheduled scans and completed 12 swaps; zero pending swaps at period end. Gainers had 14 SL / 196 TP exits; losers had 21 SL / 235 TP exits. Neither simulated liquidation. Each replay evaluated 17,512 hourly adverse checks.
- Accounting (price PnL / funding PnL / fees / slippage, USDT): gainers +147.454606 / +16.639578 / -66.491712 / -26.595588; losers +656.741542 / +19.023174 / -101.271031 / -40.507098. Reconciliation differs from reported final equity by at most 0.000001 USDT due to rounding.
- Relative to static initial liquidity top-13, gainers and losers both pass the two-metric comparison (gainers +31.6290 pp return and +8.6775 pp DD improvement; losers +494.6087 pp return and +10.4662 pp DD improvement). This does NOT satisfy the project's primary acceptance gate because the required comparator is matched MEAFLOW72 fixed-13. Both strategies have higher final equity than static liquidity, but both have more-negative DD than MEAFLOW72.
- Disposition: both variants rejected under the mandatory dual gate; do not promote. MEAFLOW72 main and archived MEAFLOW-52 unchanged. No chronological OOS validation because the in-sample dual gate failed.
- Result artifact: `exp101_24m_bimonthly_gainers_losers.json` from artifact `15504386476`; workflow run: https://github.com/MeaAi/mea/actions/runs/46678172926.
- Caveats inherited from EXP-100: candidate screen originates from a 2026 validated list, introducing survivorship/hindsight universe bias; full-window mark/funding coverage filter; historical Binance contract eligibility not proven; hourly OHLC and simplified liquidation assumptions do not reproduce the exchange liquidation engine. This is a historical simulation, not live execution.



## EXP-103 — monthly top-five liquidity rotation with close-then-activate (COMPLETED; REJECTED)
- Isolated branch: `research/exp103-104-five-coin-liquidity`, created from verified EXP-102 research lineage; EXP-102 and earlier branches remain unchanged. MEAFLOW72 main and archived MEAFLOW-52 remain untouched.
- Initial active universe: 13 coins selected by 30-day median quote volume ending 2024-10-31. The active universe must remain exactly 13; this is replacement, not expansion to 18.
- Every 30 calendar days, rank the validated candidate pool using median quote volume over the prior 30 completed UTC daily candles. Pair up to five highest-liquidity outsiders with up to five weakest-liquidity active incumbents. A replacement is requested only when the incoming coin's score is strictly higher.
- If an outgoing coin has an open position, freeze its existing quantity, block new entries/add-ons, and keep the incoming coin outside the active 13 until the outgoing position naturally closes by TP/SL. Then remove outgoing and activate its paired incoming coin; it becomes eligible at the next portfolio rebalance. At most five requests per scan; pending outgoing/incoming symbols are reserved from later scans.
- Matched 24-month replay: 2024-11-01 to 2026-11-01 UTC; initial 100 USDT; 3x; SL60/TP10 ROE; 5 bp one-way commission; 2 bp one-way slippage; two positions per permitted side; same BTC regime policy and validated candidate/data screen as EXP-102.
- Driver: `research/exp103_104_24m_five_coin_liquidity.py`; isolated simulator: `research/funding_carry_liquidation_exp103_104.py`; workflow: `.github/workflows/exp103-104-five-coin-liquidity.yml`; artifact: `research-results/exp103_104_24m_five_coin_liquidity.json`.
- Verified outcome: see the inspected result addendum below. EXP-103 failed the mandatory dual gate and was rejected.

## EXP-104 — every-two-months top-five liquidity rotation with close-then-activate (COMPLETED; REJECTED)
- Same branch, simulator, candidate universe, 13-coin cap, replacement rule, exit-wait state machine, controls and 24-month test conditions as EXP-103. The only changed variable is scan cadence: every 60 calendar days instead of every 30.
- The two variants run side-by-side in one matched workflow so their results are directly comparable; both are compared against the same MEAFLOW72 fixed-13 control and static initial-liquidity top-13 control.
- Acceptance remains strict: net return must increase AND hourly adverse-mark maximum drawdown must become less negative than matched MEAFLOW72. Verified outcome: see the inspected result addendum below. EXP-104 failed the mandatory dual gate and was rejected; no promotion. No live orders.

### EXP-103 / EXP-104 — verified 24-month replay results and disposition
- GitHub Actions run [46695516256](https://github.com/MeaAi/mea/actions/runs/46695516256) completed successfully on 2026-12-01; syntax check, 24-month replay and artifact upload all succeeded. Branch head: `bc9475732b39e1e081e191a0759286f4e35ce9b2`. Artifact ID: `15514400726`; ZIP: `exp103-104-five-coin-liquidity.zip`; JSON: `exp103_104_24m_five_coin_liquidity.json`. Artifact SHA-256: `eb2049179c2b71160e52936c4172c509d994860af28368b5b877eefa92bea08e`. JSON downloaded and inspected.
- Matched replay conditions: 2024-11-01 00:00 UTC to 2026-11-01 00:00 UTC exclusive (730 days); initial 100 USDT; 3x; SL60 / TP10 ROE; 5 bp one-way commission; 2 bp one-way slippage; two positions per permitted side; bull=both, bear=short_only, sideways=hold, unknown=flat. Same data, simulator and control for both cadence variants.
- Coverage: 31 of 32 screened symbols passed full-window mark/funding coverage; TLMUSDT failed and was excluded. Initial liquidity top-13 was identical for both variants. Active universe size remained exactly 13 throughout; no expansion to 18.
- Verified performance:
  | Strategy | Final equity (USDT) | Net return | Hourly adverse-mark max DD |
  |---|---:|---:|---:|
  | MEAFLOW72 fixed-13 matched control | 192.180178 | +92.1802% | -68.9805% |
  | Static initial liquidity top-13 control | 139.377859 | +39.3779% | -83.6204% |
  | EXP-103 monthly top-five liquidity | 176.088346 | +76.0883% | -81.3836% |
  | EXP-104 every-60-day top-five liquidity | 112.887657 | +12.8877% | -87.9042% |
- Primary comparison vs MEAFLOW72 fixed-13:
  | Variant | Final equity delta | Return delta | DD improvement delta | Dual gate |
  |---|---:|---:|---:|---|
  | EXP-103 | -16.091832 USDT | -16.0919 pp | -12.4031 pp (worse) | FAIL |
  | EXP-104 | -79.292521 USDT | -79.2925 pp | -18.9237 pp (worse) | FAIL |
  Both variants underperformed the fixed-13 control on net return and had more-negative drawdown. Both are REJECTED; neither may be promoted.
- Secondary comparison vs static initial liquidity top-13: EXP-103 improves final equity by 36.710487 USDT (+36.7104 pp return) and DD by 2.2368 pp, but still fails the required MEAFLOW72 fixed-13 comparison. EXP-104 is worse than static control on both return (-26.4902 pp) and DD (-4.2838 pp).
- Trading and cost accounting:
  | Metric | EXP-103 monthly | EXP-104 60-day |
  |---|---:|---:|
  | Price PnL (USDT) | +203.586309 | +123.783792 |
  | Funding PnL (USDT) | +25.010273 | +22.194784 |
  | Trading fees (USDT) | -108.935681 | -95.065995 |
  | Slippage (USDT) | -43.572555 | -38.024924 |
  | Stop-loss exits | 16 | 17 |
  | Take-profit exits | 208 | 205 |
  | Portfolio rebalances | 172 | 172 |
  | Hourly adverse checks | 17,512 | 17,512 |
  | Liquidity scans | 24 | 12 |
  | Completed swaps | 34 | 23 |
  | Pending swaps at end | 0 | 0 |
  | Final active coins | 13 | 13 |
  Accounting reconciles to final equity within 0.000001 USDT due to rounding. Neither variant had a simulated liquidation.
- Exit-wait audit: the close-then-activate path was exercised in each variant. EXP-103 had 3 completed swaps with reason `outgoing_position_closed`, including one 98-hour wait (UNIUSDT -> LTCUSDT); 31 swaps were activated immediately because outgoing positions were already flat. EXP-104 had 1 close-wait swap with a 98-hour wait (UNIUSDT -> 1000BONKUSDT); 22 swaps were immediate. Both ended with zero pending swaps. Note: reported 3 and 1 close-reason swaps include the close-then-activate state; only one each had a nonzero wait_hours (98).
- Regime attribution is recorded in the JSON artifact. The large drawdowns and weak returns are the decisive rejection reason; no attempt was made to promote either result.
- Limitations: candidate screen inherited from EXP-099's 2026 validated list, causing survivorship/hindsight-universe bias; historical Binance contract eligibility is not proven by archive availability; hourly OHLC and simplified margin/liquidation assumptions approximate the exchange engine. No live orders.
- Final disposition: EXP-103 REJECTED; EXP-104 REJECTED. Preserve MEAFLOW72 main and MEAFLOW-52 archive unchanged. Do not repeat this same monthly/60-day top-five liquidity rotation test unless the experiment design materially changes.



## EXP-105 / EXP-106 — 5 coin loser rotation, 30-day vs 60-day scan (COMPLETED; BOTH REJECTED)
- Isolated branch: `research/exp105-106-five-coin-losers`. MEAFLOW72 main and archived MEAFLOW-52 were not modified.
- User-requested correction: select the five weakest recent performers (losers), NOT the five most liquid outsiders. At each scan, calculate trailing 30-calendar-day close-to-close return from completed UTC daily candles across the validated candidate pool. Select up to five lowest-return outsiders and pair them with up to five highest-return active incumbents; replace only when the incoming coin's return is strictly lower. Scores are negated internally to preserve the simulator's higher-score-first convention.
- Active universe cap remains exactly 13. Initial 13 are still selected using the same 30-day median quote-volume ranking as the matched EXP-103/104 setup; only subsequent replacement selection is loser-based. When outgoing coin has an open position, its quantity is frozen, new entries/add-ons are blocked, and incoming remains outside the active universe until natural TP/SL closure. Then outgoing is removed and incoming activated. No expansion to 18.
- EXP-105 scans every 30 calendar days (24 scans); EXP-106 every 60 calendar days (12 scans). The lookback is 30 completed UTC daily candles. These are fixed 30/60-day cadences, not calendar-month boundary schedules.
- Matched conditions: 2024-11-01 00:00 UTC to 2026-11-01 00:00 UTC exclusive (730 days); initial 100 USDT; 3x; SL60 / TP10 ROE (percent of initial position margin); 5 bp one-way commission; 2 bp one-way slippage; two positions per permitted side; bull=both, bear=short_only, sideways=hold, unknown=flat. Same simulator/data/candidate screen and matched MEAFLOW72 fixed-13 control.
- Driver: `research/exp105_106_24m_five_coin_losers.py`; workflow: `.github/workflows/exp105-106-five-coin-losers.yml`; artifact JSON: `research-results/exp105_106_24m_five_coin_losers.json`.
- Verified GitHub Actions run [46697662169](https://github.com/MeaAi/mea/actions/runs/46697662169) completed successfully; artifact ID `15513368999`, ZIP `exp105-106-five-coin-losers.zip`; artifact SHA-256 `606b409927fa694f8c20267475d9fec517996807136aa5e1d2577c6d0b80a406`. Downloaded and inspected JSON. Successful run head SHA: `58d05d922bb7b515a6b45628b5b5fa0e8c87d981`.
- Coverage: 31 validated symbols; TLMUSDT excluded by full-window coverage validation. 24 monthly and 12 60-day scans, respectively. At each scan the candidate pool contained 31 scored symbols. The JSON scan-status string still says `evaluated_top_liquidity_candidates` from the inherited simulator naming; the actual score and replacement logic uses negated trailing 30-day returns as specified. Treat this as stale telemetry wording, not a liquidity ranking result.
- Verified results:
  | Strategy | Final equity (USDT) | Net return | Hourly adverse-mark max DD |
  |---|---:|---:|---:|
  | MEAFLOW72 fixed-13 matched control | 192.180178 | +92.1802% | -68.9805% |
  | Static initial liquidity top-13 control | 139.377859 | +39.3779% | -83.6204% |
  | EXP-105 monthly bottom-five losers | 30.190937 | -69.8091% | -95.4623% |
  | EXP-106 every-60-day bottom-five losers | 135.787773 | +35.7878% | -86.8228% |
- Primary comparison vs MEAFLOW72 fixed-13:
  | Variant | Final equity delta (USDT) | Return delta (pp) | DD improvement delta (pp; negative=worse) | Dual gate |
  |---|---:|---:|---:|---|
  | EXP-105 | -161.989241 | -161.9893 | -26.4818 | FAIL |
  | EXP-106 | -56.392405 | -56.3924 | -17.8423 | FAIL |
  Both variants failed both required metrics: lower net return and more-negative hourly adverse-mark max DD. Both REJECTED; do not promote.
- Secondary comparison vs static initial liquidity top-13 also fails for both: EXP-105 final equity -109.186922 USDT / return -109.1870 pp / DD worsened 11.8419 pp; EXP-106 final equity -3.590086 USDT / return -3.5901 pp / DD worsened 3.2024 pp.
- PnL/cost accounting:
  | Metric (USDT unless count) | EXP-105 monthly | EXP-106 60-day |
  |---|---:|---:|
  | Price PnL | -29.328990 | +94.472040 |
  | Funding PnL | +14.645326 | +19.382857 |
  | Trading fees | -39.375722 | -55.762855 |
  | Slippage | -15.749677 | -22.304269 |
  | Stop-loss exits | 24 | 23 |
  | Take-profit exits | 214 | 215 |
  | Portfolio rebalances | 172 | 172 |
  | Hourly adverse checks | 17,512 | 17,512 |
  | Scans | 24 | 12 |
  | Completed swaps | 118 | 58 |
  | Pending swaps at end | 1 | 0 |
  | Final active universe size | 13 | 13 |
  Neither variant had a simulated liquidation.
- Exit-wait audit:
  - EXP-105: 118 completed swaps; 14 activated after outgoing-position closure, 10 with nonzero wait (maximum 663 hours); 104 immediate because outgoing position was already flat. One pending replacement remained at end: LDOUSDT -> WLDUSDT.
  - EXP-106: 58 completed swaps; 3 activated after outgoing-position closure, one with nonzero wait (239 hours); 55 immediate; zero pending at end.
  - Close-then-activate logic was therefore exercised. Pending monthly swap means the incoming coin was not activated by the end of the replay; active universe remained 13.
- Regime attribution is present in the inspected JSON. No live orders.
- Limitations: candidate screen is inherited from the EXP-099 2026 validated list, creating survivorship/hindsight-universe bias even though all trailing return scores are timestamp-causal; full-window mark/funding coverage filter; public archives do not prove historical contract eligibility; hourly OHLC and static maintenance-margin/liquidation assumptions approximate rather than reproduce Binance's liquidation engine. A no-liquidation simulation does not establish live safety.
- Disposition: EXP-105 REJECTED; EXP-106 REJECTED. Do not promote either. Preserve MEAFLOW72 main and archived MEAFLOW-52 unchanged. Do not repeat this same five-loser/30-or-60-day rotation without a materially different hypothesis.


## EXP-107 — quarterly (90-day) five-loser rotation (COMPLETED; REJECTED)
## EXP-108 — semiannual (180-day) five-loser rotation (COMPLETED; REJECTED)
- Isolated branch: `research/exp107-108-five-coin-losers`, created from the EXP-105/106 research lineage. MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.
- Hypothesis: reducing the frequency of the same five-loser rotation may reduce turnover and improve the return/drawdown profile. Only scan cadence changed from EXP-105/106: EXP-107 scans every 90 calendar days (quarterly); EXP-108 scans every 180 calendar days (semiannual).
- Selection and execution rules are unchanged: initial active universe is the same 30-day median quote-volume top-13; at each scan rank the 31 validated candidates by trailing 30 completed UTC daily-candle close-to-close return; pair up to five lowest-return outsiders with up to five highest-return active incumbents; replace only when the incoming return is strictly lower. Active universe remains exactly 13.
- Close-then-activate: if an outgoing coin has an open position, freeze its quantity, block new entries/add-ons, and keep incoming outside the active universe until natural TP/SL closure. Then remove outgoing and activate incoming. No forced close.
- Matched conditions: 2024-11-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (730 days); initial 100 USDT; 3x; SL60 / TP10 ROE (percent of initial position margin); 5 bp one-way commission; 2 bp one-way slippage; two positions per permitted side; bull=both, bear=short_only, sideways=hold, unknown=flat; BTC regime uses trailing 30-day mark return >+5% bull, <-5% bear, otherwise sideways. Same data screen, simulator and matched MEAFLOW72 fixed-13 control as EXP-105/106.
- Driver: `research/exp107_108_24m_five_coin_losers.py`; workflow: `.github/workflows/exp107-108-five-coin-losers.yml`; artifact JSON: `research-results/exp107_108_24m_five_coin_losers.json`.
- Verified GitHub Actions run [46700243688](https://github.com/MeaAi/mea/actions/runs/46700243688) completed successfully on 2026-12-01; syntax check, 24-month replay and artifact upload all succeeded. Successful head SHA: `c69d69459f18b39b8465a992fa2fc2bfb4930836`. Artifact ID: `15516950767`; ZIP: `exp107-108-five-coin-losers.zip`; artifact SHA-256: `0dbdd03803ec738b59ef10c9718cd4fd0df14bd290e715d2c6c77a460c65b3bc`. Downloaded and inspected JSON SHA-256: `0f4b6accccc9608dd71e2d27ad1200c508fa1d2dfe1b7cc68bbb2d9c2be12040`.
- Earlier automatic runs on intermediate commits `d8c9cf1` and `6bcdcfd` failed during replay and produced no artifact. They are superseded by the successful corrected run above; do not treat them as experiment outcomes.
- Verified performance (USDT):
  | Strategy | Final equity | Net return | Hourly adverse-mark max DD |
  |---|---:|---:|---:|
  | MEAFLOW72 fixed-13 matched control | 192.180178 | +92.1802% | -68.9805% |
  | Static initial liquidity top-13 control | 139.377859 | +39.3779% | -83.6204% |
  | EXP-107 quarterly bottom-five losers | 217.561144 | +117.5611% | -75.3464% |
  | EXP-108 semiannual bottom-five losers | 115.086173 | +15.0862% | -80.5756% |
- Primary comparison vs MEAFLOW72 fixed-13:
  | Variant | Final equity delta | Return delta | DD improvement delta (negative = worse) | Dual gate |
  |---|---:|---:|---:|---|
  | EXP-107 | +25.380966 USDT | +25.3809 pp | -6.3659 pp | FAIL |
  | EXP-108 | -77.094005 USDT | -77.0940 pp | -11.5951 pp | FAIL |
  EXP-107 improved net return but worsened max DD; EXP-108 worsened both. Neither satisfies the mandatory rule (higher net return AND less-negative max DD), so both are REJECTED and neither may be promoted.
- Secondary comparison vs static initial liquidity top-13: EXP-107 is higher by 78.183285 USDT / 78.1832 pp return and improves DD by 8.2740 pp; this does not override the primary MEAFLOW72 control. EXP-108 is lower by 24.291686 USDT / 24.2917 pp return; DD improves by 3.0448 pp versus this weaker static control, but it still fails the primary gate.
- Turnover and exits:
  | Metric | EXP-107 quarterly | EXP-108 semiannual |
  |---|---:|---:|
  | Scheduled scans | 8 | 4 |
  | Completed coin swaps | 40 | 20 |
  | Pending swaps at end | 0 | 0 |
  | Stop-loss exits | 17 | 24 |
  | Take-profit exits | 217 | 217 |
  | Portfolio rebalances | 172 | 172 |
  | Hourly adverse checks | 17,512 | 17,512 |
  | Final active universe | 13 | 13 |
  | Simulated liquidation | No | No |
- PnL/cost accounting (USDT; fees and slippage are costs deducted from equity):
  | Component | EXP-107 | EXP-108 |
  |---|---:|---:|
  | Price PnL | +178.661035 | +87.351935 |
  | Funding PnL | +20.361155 | +14.916314 |
  | Trading fees | -58.187120 | -62.273664 |
  | Slippage | -23.273925 | -24.908413 |
  Reconciles to final equity within rounding.
- Exit-wait audit: EXP-107 had 40 completed swaps; 3 were activated after an outgoing position closed, of which 2 involved nonzero waits (maximum 663 hours); the other 37 were immediate. EXP-108 had 20 completed swaps; 1 followed outgoing-position closure with an 81-hour wait; 19 were immediate. Both ended with zero pending swaps. The close-then-activate logic was exercised.
- Cadence interpretation: scans were fixed intervals of 90/180 calendar days, not calendar-quarter/half-year boundaries. EXP-107 scan dates: 2025-01-30, 2025-04-30, 2025-07-29, 2025-10-27, 2026-01-25, 2026-04-25, 2026-07-24, 2026-10-22. EXP-108 scan dates: 2025-04-30, 2025-10-27, 2026-04-25, 2026-10-22.
- The inherited simulator's scan telemetry still labels scans as `evaluated_top_liquidity_candidates`; this is stale wording. The inspected driver and JSON selection method confirm the actual replacements are based on negated trailing 30-day returns (losers), not liquidity.
- Limitations: candidate screen inherited from the EXP-099 2026 validated list, creating survivorship/hindsight-universe bias despite timestamp-causal return scoring; symbols require >=99% full-window mark and funding coverage; public archives do not prove historical Binance contract eligibility; hourly OHLC and static maintenance-margin/liquidation assumptions approximate rather than reproduce Binance's liquidation engine. No live orders; no simulated liquidation does not establish live safety.
- Disposition: EXP-107 and EXP-108 REJECTED under the primary dual gate. The result suggests quarterly rotation is better than 180-day rotation and the 30/60-day loser variants on final equity, but its drawdown is still worse than MEAFLOW72; this does not establish that fewer swaps always improve results. Preserve MEAFLOW72 main and archived MEAFLOW-52 unchanged. Do not promote either variant.


## EXP-109 — 60-day single-coin loser rotation (COMPLETED; REJECTED)
## EXP-110 — 90-day single-coin loser rotation (COMPLETED; REJECTED)
- Isolated branch: `research/exp109-110-one-coin-loser`, based on the completed EXP-107/108 research lineage. MEAFLOW72 main and archived MEAFLOW-52 were not modified.
- Hypothesis: limiting each scan to one replacement candidate (instead of up to five) may reduce turnover and improve the joint net-return / drawdown profile. EXP-109 scans every 60 calendar days; EXP-110 every 90 calendar days.
- Selection: initial active universe is the 30-day median quote-volume top-13. At each scan, rank the 31 validated candidates by close-to-close return over the prior 30 completed UTC daily candles. Consider one outsider only (the single lowest-return coin) and compare it with the highest-return active incumbent; replace only when the outsider's trailing return is strictly lower. Active universe remains 13.
- Execution: if the outgoing coin has an open position, freeze its existing quantity, block new entries/add-ons, and defer activation of the incoming coin until natural TP/SL closure; no forced close. In this run all outgoing coins were already flat at scan time, so the exit-wait branch was not exercised.
- Matched conditions: 2024-11-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (730 days); initial 100 USDT; 3x; SL60 / TP10 ROE (percent of initial position margin); 5 bp one-way commission; 2 bp one-way slippage; two positions per permitted side; bull=both, bear=short_only, sideways=hold, unknown=flat; BTC regime uses trailing 30-day mark return >+5% bull, <-5% bear, otherwise sideways. Same candidate/data screen, simulator and MEAFLOW72 fixed-13 matched control.
- Driver: `research/exp109_110_24m_one_coin_loser.py`; workflow: `.github/workflows/exp109-110-one-coin-loser.yml`; artifact JSON: `exp109_110_24m_one_coin_loser.json`.
- Verified GitHub Actions run [46702161994](https://github.com/MeaAi/mea/actions/runs/46702161994) completed successfully; syntax check, 24-month replay and artifact upload succeeded. Successful head SHA: `7a2129abf52fa4fb109a2b9a2a5f7adbf0f5b8d6`. Artifact ID: `15516162543`; artifact ZIP: `exp109-110-one-coin-loser.zip`; ZIP SHA-256: `7c07a04f58047f588054f29a9a12539497c8494abf0458019da4183cbe5f1e39`. Downloaded JSON SHA-256: `79533ffd2534cbbef79c910f9ade37e3503cbde7ecd3857f7c8908fc49847cba`; JSON size 123,649 bytes; runtime 82.14 seconds.
- Earlier run on intermediate head `d443d8d` failed; it is superseded by the corrected successful run above and produced no valid experiment result.
- Verified performance (USDT):
  | Strategy | Final equity | Net return | Hourly adverse-mark max DD |
  |---|---:|---:|---:|
  | MEAFLOW72 fixed-13 matched control | 192.180178 | +92.1802% | -68.9805% |
  | Static initial liquidity top-13 control | 139.377859 | +39.3779% | -83.6204% |
  | EXP-109 60-day single-coin loser | 633.986588 | +533.9866% | -73.1542% |
  | EXP-110 90-day single-coin loser | 165.933390 | +65.9334% | -76.2740% |
- Primary comparison vs MEAFLOW72 fixed-13:
  | Variant | Final equity delta | Return delta | DD improvement delta (negative = worse) | Dual gate |
  |---|---:|---:|---:|---|
  | EXP-109 | +441.806410 USDT | +441.8064 pp | -4.1737 pp | FAIL |
  | EXP-110 | -26.246788 USDT | -26.2468 pp | -7.2935 pp | FAIL |
  EXP-109 substantially increased final equity and return but worsened hourly adverse-mark max DD from -68.9805% to -73.1542%. EXP-110 worsened both return and drawdown. Neither satisfies the mandatory requirement (higher net return AND less-negative max DD); both are REJECTED and neither may be promoted.
- Secondary comparison vs static initial liquidity top-13: EXP-109 was +494.608729 USDT / +494.6087 pp return with 10.4662 pp better DD; EXP-110 was +26.555531 USDT / +26.5555 pp return with 7.3464 pp better DD. These weaker static-control comparisons do not override the primary MEAFLOW72 gate.
- Turnover and exits:
  | Metric | EXP-109 60d | EXP-110 90d |
  |---|---:|---:|
  | Scheduled scans | 12 | 8 |
  | Completed coin swaps | 12 | 8 |
  | Pending swaps at end | 0 | 0 |
  | Nonzero exit waits | 0 | 0 |
  | Stop-loss exits | 21 | 21 |
  | Take-profit exits | 235 | 207 |
  | Portfolio rebalances | 172 | 172 |
  | Hourly adverse checks | 17,512 | 17,512 |
  | Final active universe | 13 | 13 |
  | Simulated liquidation | No | No |
- PnL/cost accounting (USDT; fees and slippage are costs deducted from equity):
  | Component | EXP-109 | EXP-110 |
  |---|---:|---:|
  | Price PnL | +656.741542 | +120.250946 |
  | Funding PnL | +19.023174 | +24.519927 |
  | Trading fees | -101.271031 | -56.313148 |
  | Slippage | -40.507098 | -22.524334 |
  Reconciles to final equity within rounding.
- Scan schedule: EXP-109 dates 2024-12-31, 2025-03-01, 2025-04-30, 2025-06-29, 2025-08-28, 2025-10-27, 2025-12-26, 2026-02-24, 2026-04-25, 2026-06-24, 2026-08-23, 2026-10-22. EXP-110 dates 2025-01-30, 2025-04-30, 2025-07-29, 2025-10-27, 2026-01-25, 2026-04-25, 2026-07-24, 2026-10-22.
- The inherited simulator's scan telemetry retains stale label `evaluated_top_liquidity_candidates`; the inspected driver explicitly constructs a one-outsider, lowest-trailing-return schedule, and the result's one swap per scan is consistent with the requested single-candidate limit.
- Limitations: candidate screen inherited from the EXP-099 2026 validated list, creating survivorship/hindsight-universe bias despite timestamp-causal 30-day scoring; symbols require >=99% full-window mark and funding coverage; public archives do not prove historical Binance contract eligibility; hourly OHLC and static maintenance-margin/liquidation assumptions approximate rather than reproduce Binance's liquidation engine. No live orders; no simulated liquidation does not establish live safety.
- Disposition: EXP-109 and EXP-110 REJECTED under the primary dual gate. The 60-day single-coin variant's high return is not acceptable because drawdown worsened. Do not promote either; do not assume one candidate solves the drawdown problem. Preserve MEAFLOW72 main and archived MEAFLOW-52 unchanged.


## EXP-109-4Y — 60-day single-coin loser rotation (REGISTERED; RUNNING)
- Isolated branch: `research/exp109-4y-one-coin-loser`, forked from the completed EXP-109/110 research branch. Protected MEAFLOW72 main and archived MEAFLOW-52 are unchanged.
- Driver: `research/exp109_4y_one_coin_loser.py`; workflow: `.github/workflows/exp109-4y-one-coin-loser.yml`; expected artifact: `research-results/exp109_4y_one_coin_loser.json`.
- GitHub Actions run: [46712263759](https://github.com/MeaAi/mea/actions/runs/46712263759); run currently in progress at registration.
- Period: 2022-11-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (1,461 calendar days); initial capital 100 USDT.
- EXP-109 primary: scan every 60 calendar days; one lowest trailing 30-day return outsider can replace one highest trailing 30-day return incumbent, only if strictly worse; if outgoing coin has an open position, wait for natural TP/SL closure before activating incoming.
- EXP-110 90-day cadence is retained as a secondary diagnostic in the same replay, not a replacement for the EXP-109 primary.
- Trading settings retained from the original EXP-109/110 test: 3x leverage; SL60 / TP10 position-margin ROE; 5 bp one-way commission; 2 bp one-way slippage; 2 positions per permitted side; bull both, bear short-only, sideways hold, unknown flat.
- Historical universe and control are inherited from original EXP-109/110: fixed 13-symbol control (BTC, ETH, BNB, XRP, ADA, DOGE, SOL, LINK, LTC, BCH, DOT, TRX, AVAX) plus the original frozen candidate screen, subject to >=99% four-year mark/funding coverage. This is the legacy EXP-109 universe, not the later updated 13-symbol MEAFLOW72 universe; do not label it as a same-version current-main control.
- Daily-volume ranking and 30-day return scores use only completed UTC daily candles available at each decision time. Candidate screen still carries the survivorship/hindsight limitation documented in original EXP-109.
- Acceptance: candidate must beat the matched fixed-13 control on BOTH net return and less-negative hourly adverse-mark maximum drawdown. No promotion without further validation.
- Status: no result accepted or rejected yet; wait for successful workflow completion, artifact download and JSON inspection before recording metrics.


## EXP-109-4Y — 60-day single-coin loser rotation (COMPLETED; REJECTED)
- GitHub Actions run [46712263759](https://github.com/MeaAi/mea/actions/runs/46712263759) completed successfully; syntax check, 48-month replay and artifact upload all succeeded.
- Artifact ID: `15523637218`; ZIP SHA-256: `25ed369b5f2705e936d0e8774ee216f92fd3cb9523bb75dd22e1c382315615b4`; downloaded JSON SHA-256: `ee30c856a0c82931ac4bba5e298749c47005dfff7df3c08aea67f39c0ad745a5`; JSON size 178,736 bytes.
- Period 2022-11-01 00:00 UTC to 2026-11-01 00:00 UTC exclusive (1,461 days); initial capital 100 USDT; 3x; SL60 / TP10 ROE; 5 bp one-way commission; 2 bp one-way slippage; 2 positions per permitted side; original regime policy retained.
- Four-year coverage screen: 25 candidate symbols passed >=99% mark and funding coverage. Initial top-13 by 30-day median quote volume: BTC, ETH, XRP, SOL, ETC, BNB, ADA, LINK, DOGE, DOT, AVAX, 1000SHIB, LTC. This remains the legacy EXP-109 candidate universe, not the later current-main universe.
- Results:
  | Portfolio | Final equity (USDT) | Net return | Hourly adverse-mark max DD |
  |---|---:|---:|---:|
  | Legacy fixed-13 matched control | 2,947.632672 | +2,847.6327% | -68.9805% |
  | Static initial liquidity top-13 | 511.909058 | +411.9091% | -75.2765% |
  | EXP-109 60-day one-loser rotation | 126.051835 | +26.0518% | -90.8087% |
  | EXP-110 90-day one-loser diagnostic | 253.166904 | +153.1669% | -89.1991% |
- Primary EXP-109 vs legacy fixed-13 control: final equity delta -2,821.580837 USDT; net-return delta -2,821.5809 pp; DD improvement -21.8282 pp (worse). Fails both required gates. EXP-110 vs control: final delta -2,694.465768 USDT; return delta -2,694.4658 pp; DD improvement -20.2186 pp (worse). Fails both gates.
- Rotation audit: EXP-109 24 completed swaps, 0 pending at end; 2 swaps waited for natural close (175h and 580h), remaining 22 activated immediately. EXP-110 16 completed swaps, 0 pending; 1 delayed close (90h), 15 immediate. Thus the close-then-activate mechanism was exercised in this 4-year run.
- EXP-109 exits: 37 stop-loss, 443 take-profit; EXP-110: 39 stop-loss, 435 take-profit. No simulated liquidation. This is not evidence of live liquidation safety.
- EXP-109 PnL components: price +156.932783 USDT; funding +71.976299; fees -144.899480; slippage -57.957767. EXP-110: price +378.370996; funding +121.126910; fees -247.382174; slippage -98.948829.
- Critical comparison caveat: fixed-13 control here is the legacy EXP-109 fixed symbol set (BTC, ETH, BNB, XRP, ADA, DOGE, SOL, LINK, LTC, BCH, DOT, TRX, AVAX), not the updated current MEAFLOW72 13-symbol universe. It is matched within this replay and valid for judging this legacy EXP-109 experiment, but its metrics must not be compared as if it were a current-main matched control. The candidate screen also retains the survivorship/hindsight limitation documented in EXP-109.
- Disposition: EXP-109 60-day and EXP-110 90-day both REJECTED. Do not promote; do not repeat this loser-rotation approach or treat longer history as rescuing it. Protected MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.


## EXP-109-4Y — peak-equity timestamp diagnostic (COMPLETED; MEASUREMENT ONLY)
- Isolated branch: `research/exp109-4y-peak-date`. Protected MEAFLOW72 main and archived MEAFLOW-52 were not modified.
- Purpose: rerun the exact 48-month EXP-109/110 replay with peak-equity timestamp instrumentation; no strategy parameters or selection rules were changed.
- Successful GitHub Actions run: [46720803619](https://github.com/MeaAi/mea/actions/runs/46720803619), commit `98940a15a668a1ca7ada7fe38442df0569a3afaa`; artifact ID `15526869361`; artifact ZIP SHA-256 `08dfaff5b35119f1bed19d9793436594fd597f57061ce5daa58e2437369515e6`. Downloaded JSON SHA-256 `73ff2023e85798a7aad25149540f00a44e08c3def470bd33ddd6bcbb96420ef9` (180,146 bytes).
- Measurement definition: peak equity is the highest portfolio equity recorded at hourly mark-price closes, funding settlements, realized exits and rebalance-cost timestamps. Intrabar adverse OHLC extremes contribute to drawdown stress, not to realizable peak equity.
- Replay: 2022-11-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (1,461 calendar days); initial equity 100 USDT; 3x; SL60 / TP10 ROE; 5 bp one-way commission; 2 bp one-way slippage; same legacy EXP-109 fixed-13 universe, candidate screen and regime policy. This is not the current MEAFLOW72 13-symbol universe.
- Peak-equity measurements (USDT):
  | Portfolio | Peak equity | Peak timestamp (UTC) | Day from start | Final equity | Net return | Hourly adverse-mark max DD |
  |---|---:|---|---:|---:|---:|---:|
  | Legacy fixed-13 control | 4,333.249377 | 2025-07-12 00:00 | 984.000 | 2,947.632672 | +2,847.6327% | -68.9805% |
  | Static initial liquidity top-13 | 1,015.229789 | 2025-06-11 08:00 | 953.333 | 511.909058 | +411.9091% | -75.2765% |
  | EXP-109 60-day one-loser rotation | 845.820277 | 2025-07-12 15:00 | 984.625 | 126.051835 | +26.0518% | -90.8087% |
  | EXP-110 90-day one-loser diagnostic | 1,337.926255 | 2025-08-30 01:00 | 1,033.042 | 253.166904 | +153.1669% | -89.1991% |
- Interpretation: the legacy fixed-13 control reached its highest recorded equity on 2025-07-12 UTC, then ended at 2,947.63 USDT, approximately 32.0% below its peak. EXP-109 peaked on the same date 15 hours later, but its ending equity was only 126.05 USDT; EXP-110 peaked on 2025-08-30 and ended at 253.17 USDT. Static top-13 peaked on 2025-06-11.
- The diagnostic reproduces the previously reported end equity, return and max-DD values for all four portfolios; it adds peak magnitude/date only. It does not change EXP-109/110's rejected disposition: both rotation variants remain materially worse than the matched legacy fixed-13 control on return and drawdown.
- Limitations remain: candidate pool has survivorship/hindsight-universe bias; >=99% full-window mark/funding coverage screen; public archives do not prove historical contract eligibility; hourly OHLC and static maintenance-margin/liquidation assumptions approximate rather than reproduce Binance's liquidation engine. No live orders; no simulated liquidation does not establish live safety.
- Disposition: diagnostic only; no strategy promotion and no change to protected main/archive. Keep the original EXP-109/110 rotation approach rejected.


## EXP-112 — fixed-control strategy, four-coin universe (COMPLETED; DIAGNOSTIC)
- Isolated branch: `research/exp112-fixed-control-four-coins`. This follows the legacy fixed-13 control replay that reached peak equity 4,333.249377 USDT at 2025-07-12 00:00 UTC; it is not the EXP-109/110 loser-rotation strategy.
- Only change from that fixed-control replay: tradable universe restricted to exactly BTCUSDT, BNBUSDT, ETHUSDT and DOGEUSDT. No other symbol was loaded or traded.
- Rules retained: 2022-11-01 00:00 UTC to 2026-11-01 00:00 UTC exclusive (1,461 days); initial 100 USDT; 3x leverage; SL60 / TP10 ROE of initial position margin; 5 bp one-way commission; 2 bp one-way slippage; 2 positions per permitted side; bull both sides, bear short-only, sideways hold, unknown flat; trailing 30-day BTC mark-price return >+5% bull, <-5% bear, otherwise sideways.
- Same `research/exp109_peak_simulator.py` simulator and peak-equity / hourly adverse-mark drawdown measurement definition as the fixed-13 control replay.
- Data validation passed for all four symbols: each had 99.8631% hourly mark coverage, 100.0% funding coverage, 4,383 funding events, 8-hour median funding interval and maximum gap 1.0x.
- Successful GitHub Actions run: [46727019273](https://github.com/MeaAi/mea/actions/runs/46727019273); branch commit `a29c9a5dc40dd72ef4bd8d875e46c18395f03832`; artifact ID `15531710066`; ZIP SHA-256 `56f4e86212220703a0d668603de4bb3b61425b282a1e04fa0821a660b73e6877`; extracted JSON SHA-256 `bc51f3787baf68b826172fb614bd6f254696ee15b72649c822d9e99c54c97cca`.
- EXP-112 result: peak equity 196.280884 USDT at 2024-01-23 19:00 UTC (day 448.791667 from start); final equity 22.348883 USDT at the 2026-11-01 00:00 UTC exclusive end boundary; net return -77.6511%; hourly adverse-mark maximum drawdown -92.3669%; no simulated liquidation.
- PnL components: price -72.931164 USDT; funding +24.190468; fees -20.650424; slippage -8.259998. Exit counts: 21 stop-loss and 197 take-profit. Rebalances: 377.
- Per-symbol net contribution: BTC +75.741680 USDT; BNB +47.215077; ETH -31.027808; DOGE -169.580066. DOGE was the largest negative contributor in this run.
- Historical 13-coin fixed-control reference (not a matched four-coin comparator): peak 4,333.249377 USDT at 2025-07-12 00:00 UTC; final 2,947.632672 USDT at 2026-11-01 00:00 UTC; return +2,847.6327%; hourly adverse-mark max DD -68.9805%. EXP-112 four-coin result is substantially lower on both ending equity/return and drawdown; this comparison is descriptive because the tradable universe differs.
- Disposition: diagnostic only; no promotion. Protected MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.


## EXP-113 — legacy fixed-13 control, most recent two-year replay (REGISTERED; RUNNING)
- Isolated branch: `research/exp113-fixed13-two-year-replay`; forked from the completed EXP-112 research branch. Protected MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.
- Driver: `research/exp113_fixed13_two_year.py`; workflow: `.github/workflows/exp113-fixed13-two-year-replay.yml`; expected artifact: `research-results/exp113_fixed13_two_year.json`.
- First GitHub Actions run: [46728701614](https://github.com/MeaAi/mea/actions/runs/46728701614); syntax check succeeded, but replay stopped safely before simulation because Binance Vision monthly 2026-11 markPriceKlines archives were unavailable for all 13 symbols. No artifact or performance result was produced.
- Correction: end boundary changed to 2026-11-01 (latest fully available monthly archive); the loader now includes 2024-11 as a 30-day regime warm-up buffer while performance measurement still starts on 2024-12-01. This preserves the requested two-years-ago start date and avoids using an incomplete current-month archive.
- Period: 2024-12-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (700 calendar days); initial equity 100 USDT. The start date is exactly two years before 2026-12-01; the end date is the latest complete monthly archive available at the first run.
- Universe: exact legacy fixed-13 control set BTCUSDT, ETHUSDT, BNBUSDT, XRPUSDT, ADAUSDT, DOGEUSDT, SOLUSDT, LINKUSDT, LTCUSDT, BCHUSDT, DOTUSDT, TRXUSDT, AVAXUSDT.
- All other settings retained from the prior four-year legacy fixed-13 control: 3x leverage; SL60 / TP10 ROE of initial position margin; 5 bp one-way commission; 2 bp one-way slippage; 2 positions per permitted side; bull both sides, bear short-only, sideways hold, unknown flat; trailing 30-day BTC mark-price return >+5% bull, <-5% bear, otherwise sideways.
- Same `research/exp109_peak_simulator.py` simulator and peak-equity / hourly adverse-mark drawdown measurement definition. Only replay dates change.
- Data gate: each of the 13 symbols must pass >=99% hourly mark coverage, >=99% inferred funding coverage and <=2.01x maximum funding interval gap; otherwise abort without a strategy result.
- Required outputs: peak equity and UTC timestamp, final equity and UTC end boundary, net return, hourly adverse-mark max drawdown, liquidation flag, and per-symbol coverage. No result is accepted/rejected until the successful run and artifact are inspected.
- Status after correction: rerun triggered by driver update; result pending. No performance metrics are valid until the corrected run completes and its artifact is inspected.
- Disposition: pending; no promotion. Do not modify protected MEAFLOW72 main or archived MEAFLOW-52.


## EXP-113 — legacy fixed-13 control, two-year start-date replay (COMPLETED; DIAGNOSTIC)
- Isolated branch: `research/exp113-fixed13-two-year-replay`. Protected MEAFLOW72 main and archived MEAFLOW-52 were not modified.
- Successful corrected GitHub Actions run: [46730029688](https://github.com/MeaAi/mea/actions/runs/46730029688), commit `ce32324410ef7cd73b10ad5f002dc23c4de4a0ab`; artifact ID `15530704733`; artifact SHA-256 `9075c1a880de194420184bbd292e8c56f0ffb597d5f8ec4ca2302ac6907010a7`.
- Replay period: 2024-12-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (700 days); initial equity 100 USDT. Includes 2024-11 as the 30-day BTC regime warm-up buffer.
- Universe: exact legacy fixed-13 set BTCUSDT, ETHUSDT, BNBUSDT, XRPUSDT, ADAUSDT, DOGEUSDT, SOLUSDT, LINKUSDT, LTCUSDT, BCHUSDT, DOTUSDT, TRXUSDT, AVAXUSDT. All 13 passed data gate: hourly mark coverage 99.8571%, funding coverage 100%, 2,100 funding events each, inferred 8-hour interval and max funding gap 1.0x.
- Rules: 3x leverage; SL60 / TP10 ROE of initial position margin; 5 bp one-way commission; 2 bp one-way slippage; 2 positions per permitted side; regime policy bull=both, bear=short_only, sideways=hold, unknown=flat; trailing 30-day BTC mark-price return thresholds ±5%; weekly rebalance / 7-day funding lookback; same simulator and peak/hourly-adverse measurement definition as legacy fixed-13 control.
- Result: peak equity 489.211517 USDT at 2025-07-12 00:00 UTC (day 223 from start); final equity 332.779336 USDT at 2026-11-01 00:00 UTC; net return +232.7793%; hourly adverse-mark maximum drawdown -68.9805%; no simulated liquidation.
- PnL components: price +294.808115 USDT; funding +19.823092; trading fees -58.466177; slippage -23.385694. 167 rebalances; 6 stop-loss exits; 171 take-profit exits; 16,792 hourly adverse checks.
- Market-regime execution attribution (includes costs at execution/settlement regime): bull +33.597050 USDT; bear +442.595741; sideways -243.413454; unknown 0. This attribution is by regime when PnL/cost is booked, not by entry regime.
- Entry-cohort attribution (price/funding assigned to regime at incremental entry): bull -6.633418 USDT; bear -210.774875; sideways 0; unknown 0. Keep separate from market-regime attribution; they answer different questions and must not be conflated.
- Largest positive symbol contributions: BCH +183.051796; LTC +134.892637; ETH +83.813076; TRX +67.168302 USDT. Largest negative: XRP -112.720515; AVAX -44.967658; DOGE -52.053805; BNB -23.680630; SOL -21.450371; BTC -13.360635.
- Historical four-year legacy fixed-13 reference: peak 4,333.249377 USDT (2025-07-12); final 2,947.632672; return +2,847.6327%; max DD -68.9805%. Periods differ, so this is contextual, not a matched return comparison. The identical max-DD percentage across the two replays should be treated as a diagnostic requiring a drawdown-timestamp/path audit, not assumed proof of identical equity paths.
- Interpretation: positive total return but unacceptable -68.98% adverse-mark drawdown relative to the project's prior ~-15% target region. Does not meet the dual acceptance criterion; do not promote.
- Limitations: legacy fixed-13 set, not necessarily the current MEAFLOW72 main universe; historical contract eligibility/delisting not fully modeled; hourly OHLC + static 0.5% MMR approximation is not Binance's exact liquidation engine; no live orders; no simulated liquidation is not live safety proof.
- Disposition: COMPLETED / DIAGNOSTIC / NOT PROMOTED. Protected MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.


## EXP-114 — maximum adverse drawdown timestamp/path audit (REGISTERED; RESULT PENDING)
- Isolated branch: `research/exp114-drawdown-path-audit`, forked from completed EXP-113 research branch. Protected MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.
- Purpose: measurement-only instrumentation; no strategy rules or parameters changed. Record exact UTC timestamp, equity at worst adverse mark, reference peak equity, gross notional and per-symbol simultaneous adverse-price contributions at the maximum hourly adverse-mark drawdown.
- Matched replays: legacy fixed-13 universe over 2022-11-01 to 2026-11-01 (four years) and 2024-12-01 to 2026-11-01 (two-year start-date replay); 100 USDT initial equity, 3x, SL60/TP10 ROE, 5 bp one-way commission, 2 bp one-way slippage, two positions per side, bull both / bear short-only / sideways hold / unknown flat, 7-day lookback and weekly rebalance.
- Driver: `research/exp114_drawdown_path_audit.py`; instrumented simulator: `research/exp109_peak_simulator.py`; workflow: `.github/workflows/exp114-drawdown-path-audit.yml`; expected artifact: `research-results/exp114_drawdown_path_audit.json`.
- Data window includes 2022-10 as regime warm-up; each symbol must pass >=99% hourly mark coverage, >=99% funding coverage and <=2.01x maximum funding interval gap for both replay windows.
- Trigger commits: simulator instrumentation `9506ab869c69fb9519bd690a05e2784fa8dc5ad5`; driver `27114de6757cb9ce7628e059d96a2db86d99c9f2`; workflow `ac9dba9366b6b5e09b6bde7c251609acfe02b5f2`.
- Acceptance: measurement audit only; no promotion. Verify that the instrumented results reproduce EXP-113's two-year return, max DD, peak/final equity and the four-year legacy reference before trusting the newly added DD timestamps.


## EXP-114 — maximum adverse drawdown timestamp/path audit (COMPLETED; MEASUREMENT ONLY)
- Successful GitHub Actions run: [46731107840](https://github.com/MeaAi/mea/actions/runs/46731107840); artifact ID `15531623506`; artifact SHA-256 `c7768fc85e4b8bc2103fd80f57b218d4ab3b131a60f51fc9c50db22ee8d1ac18`.
- All 13 symbols passed both-period data gates. Two-year hourly mark coverage 99.8571%, funding coverage 100%; four-year hourly mark coverage 99.8631%, funding coverage 100%.
- Instrumented replay reproduced EXP-113 two-year metrics exactly: final 332.779336 USDT; peak 489.211517 USDT at 2025-07-12 00:00 UTC; return +232.7793%; max DD -68.9805%.
- Four-year replay reproduced the legacy reference exactly: final 2,947.632672 USDT; peak 4,333.249377 USDT at 2025-07-12 00:00 UTC; return +2,847.6327%; max DD -68.9805%.
- Both replay windows' worst hourly adverse-mark drawdown occurred at exactly 2026-01-19 00:00 UTC. Two-year: adverse equity 151.751050 USDT against reference peak 489.211517 (gross notional 348.513913). Four-year: adverse equity 1,344.153032 against peak 4,333.249377 (gross notional 3,087.003564). The equity/peak ratios are identical, explaining the same reported percentage; this is a scale-proportional path after the common 2025-07-12 peak, not a rounding coincidence.
- At the worst adverse hour, the recorded simultaneous hourly adverse-price contributions were XRPUSDT -8.541587 USDT, BCHUSDT -5.572228 USDT, LINKUSDT +0.009134 USDT in the two-year run; four-year values were proportional: XRP -75.658128, BCH -49.356676, LINK +0.080906 USDT. These are incremental adverse-hour mark contributions, not the entire cumulative drawdown from peak.
- Interpretation: the drawdown is not a one-hour XRP/BCH shock alone. By 2026-01-19 the portfolio had already lost most of the 2025-07-12 peak; simultaneous adverse marks deepened it. XRP and BCH were the largest negative contributors at the worst hour. The path audit confirms the -68.9805% figure is reproducible under the same approximate simulator.
- Disposition: measurement only; no strategy change and no promotion. Do not treat this legacy fixed-13 replay as a matched current-MEAFLOW72-main comparator. Preserve protected main and archived MEAFLOW-52.


## EXP-116 — fixed-13 market drawdown-state exposure overlay (REGISTERED; RESULT PENDING)
- Isolated branch: `research/exp116-fixed13-drawdown-overlay`, created from EXP-115 four-year fixed-13 replay code. MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.
- Question: can a market-wide drawdown-state exposure overlay improve both net return and hourly adverse-mark maximum drawdown without changing the fixed-13 selection, signal, regime policy, SL or TP?
- Universe: exact legacy fixed-13 set BTCUSDT, ETHUSDT, BNBUSDT, XRPUSDT, ADAUSDT, DOGEUSDT, SOLUSDT, LINKUSDT, LTCUSDT, BCHUSDT, DOTUSDT, TRXUSDT, AVAXUSDT.
- Period: 2022-11-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive; 1,461 days; initial equity 100 USDT.
- Matched control and candidate settings: base leverage 3x; SL60 / TP10 ROE; 5 bp one-way commission + 2 bp one-way slippage; 2 positions per permitted side; bull=both, bear=short-only, sideways=hold, unknown=flat; 7-day funding lookback and weekly rebalance. Only candidate change is the portfolio exposure overlay.
- Market stress index: equal-weighted daily return index calculated from the same fixed 13 constituents. Each daily close uses the 23:00 UTC hourly mark candle and is treated as available at the following 00:00 UTC boundary; no same-day look-ahead. A common complete 13-coin daily observation is required.
- Overlay: calculate index drawdown from its rolling 90-completed-day peak. When drawdown reaches -15%, scale gross portfolio exposure by 0.5 (3x nominal target becomes 1.5x). Remain de-risked until drawdown recovers to -10%, then restore normal exposure. Apply a state change at the first aligned funding event after the completed daily signal; risk overlay may resize existing positions even during sideways hold.
- SL/TP semantics: SL60 and TP10 remain percentages of the actual position initial margin at the effective leverage. Partial resizing updates remaining position margin consistently; entry/exit rules are otherwise unchanged.
- Simulator: isolated `research/exp116_peak_simulator.py`; driver: `research/exp116_fixed13_drawdown_overlay.py`; workflow: `.github/workflows/exp116-fixed13-drawdown-overlay.yml`; expected artifact: `research-results/exp116_fixed13_drawdown_overlay.json`.
- Acceptance: candidate must produce both higher final equity/net return and a less-negative hourly adverse-mark max drawdown than the matched control. If either gate fails, reject. Even a dual-gate pass remains research-only pending accounting review and chronological OOS validation.
- Limitations: hourly OHLC and static 0.5% maintenance-margin / 1% liquidation-fee proxy are not Binance's exact liquidation engine; the equal-weighted index is a fixed-universe research proxy; fixed-universe survivorship/contract-eligibility bias remains.
- Status at registration: implementation committed; workflow result pending. Do not promote or modify MEAFLOW72 main, archived MEAFLOW-52, or fixed-13 reference branch.


### EXP-116 implementation correction — mark coverage denominator
- A first workflow was triggered on commit `7cd2b4712397fcb121d194d28c3063b7b19040f6` (run [46748904158](https://github.com/MeaAi/mea/actions/runs/46748904158)). Its syntax check passed, but the driver initially divided hourly mark-candle count by the number of days rather than expected hourly candles in the coverage gate. Any artifact from that run is invalid for acceptance and must be discarded.
- Corrected the denominator to `(end_ms - start_ms) / 3,600,000` in `research/exp116_fixed13_drawdown_overlay.py` (commit `1cca807c737601ad72b366666a3a5e6726fb4c26`). The corrected run must complete and its 13-symbol coverage ratios must be inspected before interpreting performance.
- This correction changes only the data-validation denominator; strategy rules, SL60 / TP10, overlay thresholds, capital, costs and simulation period are unchanged.


### EXP-116 matched-control correction — preserve original SL/TP margin accounting
- A second run was triggered after fixing the hourly coverage denominator, but before the matched-control audit was complete. During review, the isolated simulator was found to alter how remaining position initial margin was updated after a partial rebalance. That changes SL60 / TP10 exit prices versus the EXP-114 fixed-13 reference; therefore any metrics from run [46749015432](https://github.com/MeaAi/mea/actions/runs/46749015432) must also be discarded.
- Restored the original fixed-13 simulator's initial-position-margin semantics while retaining only the intended overlay sizing change (commit `10fb1b2acaf6cfac047ddc1af8fac87b13df6ad1`). Effective leverage is still used when sizing newly opened or increased positions; an ordinary partial reduction does not rewrite the original episode margin, matching the reference simulator.
- The next run must pass both gates: (1) all 13 hourly mark coverage values are approximately 99.8%, and (2) the no-overlay control reproduces EXP-114's four-year 100 USDT reference (final 2,947.632672 USDT; return +2,847.6327%; max DD -68.9805%) before candidate results can be trusted.

## EXP-116 — fixed-13 market drawdown-state exposure overlay (COMPLETED; REJECTED)
- Successful corrected GitHub Actions run: [46749202362](https://github.com/MeaAi/mea/actions/runs/46749202362), branch `research/exp116-fixed13-drawdown-overlay`, head SHA `10fb1b2acaf6cfac047ddc1af8fac87b13df6ad1`. Replay, syntax check and artifact upload all completed successfully.
- Artifact: `exp116-fixed13-drawdown-overlay`, ID `15541218024`; ZIP SHA-256 `45083bd78127b2a193c4a352e9d8295c988bfdc030e59311af6ce39d7ee9a1da`. Inspected `exp116_fixed13_drawdown_overlay.json`.
- Data validation: all 13 fixed symbols passed. Hourly mark coverage was 99.8631% for every symbol; funding validation passed for all 13 (4,383 events per symbol except SOLUSDT 4,458; inferred median interval 8 hours and maximum gap 1.0x). The market index contained 1,488 common daily observations.
- Exact replay: 2022-11-01 00:00 UTC to 2026-11-01 00:00 UTC exclusive (1,461 days); initial capital 100 USDT; 3x base leverage; candidate exposure scaled to 1.5x when triggered; SL60 / TP10 ROE; 5 bp one-way commission + 2 bp one-way slippage; two positions per permitted side; bull=both, bear=short-only, sideways=hold, unknown=flat; 7-day funding lookback and weekly rebalance.
- Overlay logic: equal-weight daily index from fixed 13 coins; rolling 90-completed-day peak; reduce gross exposure by 50% at index drawdown <= -15%; restore at >= -10%; signal available only after completed daily close and applied at first subsequent aligned funding event. No same-day look-ahead.
- Matched-control validation PASSED: no-overlay control exactly reproduced EXP-114 four-year reference: final equity 2,947.632672 USDT, net return +2,847.6327%, peak 4,333.249377 USDT at 2025-07-12 00:00 UTC, hourly adverse-mark maximum DD -68.9805% at 2026-01-19 00:00 UTC.
- Verified performance:
  | Strategy | Final equity (USDT) | Net return | Hourly adverse-mark max DD |
  |---|---:|---:|---:|
  | Matched fixed-13 control | 2,947.632672 | +2,847.6327% | -68.9805% |
  | EXP-116 drawdown overlay | 574.543360 | +474.5434% | -73.5000% |
- Candidate peak equity was 646.759857 USDT at 2025-07-12 00:00 UTC. Its worst hourly adverse-mark drawdown occurred 2025-09-13 09:00 UTC: adverse equity 171.391391 USDT against peak 646.759857 USDT.
- Dual acceptance gate FAILED: overlay final equity was 2,373.089312 USDT lower than control; net return was 2,373.0893 percentage points lower; maximum drawdown worsened by 4.5195 percentage points (from -68.9805% to -73.5000%). Both `passes_higher_return_gate` and `passes_lower_drawdown_gate` are false.
- Overlay operation: de-risked 774 days and normal exposure 714 days; 33 scale transitions; 17 entries into de-risked state; 400 rebalances; 15 stop-loss exits and 341 take-profit exits. Control had 377 rebalances, 17 stop-loss exits and 414 take-profit exits. Neither simulation reported a liquidation.
- Accounting components for EXP-116 candidate: price PnL +571.338944 USDT; funding +74.932703; trading fees -122.663917; slippage -49.064370. These sum to the reported final equity within rounding.
- Interpretation: the market drawdown overlay materially reduced exposure during 774 days, but did not protect the portfolio's adverse-mark drawdown; it reduced upside substantially and made maximum drawdown more negative. This specific 90-day / -15% trigger / -10% recovery / 50% exposure overlay is rejected. Do not repeat unchanged.
- Limitations: Binance Vision hourly mark OHLC and static maintenance-margin/liquidation-fee proxies are not Binance's exact tick-level liquidation engine; the equal-weighted fixed-13 index is a research proxy and fixed-universe survivorship/contract-eligibility bias remains. No live orders.
- Disposition: EXP-116 COMPLETED / REJECTED under the mandatory dual gate. No promotion. MEAFLOW72 main, archived MEAFLOW-52 and the fixed-13 reference remain unchanged.


## EXP-117 — common downside-jump breadth long-entry block (COMPLETED; REJECTED)
- Isolated branch: research/exp117-common-downside-jump-long-block, forked from the completed EXP-113 fixed-13 two-year replay branch. MEAFLOW72 main, archived MEAFLOW-52 and the fixed-13 reference branches were not modified.
- Hypothesis: after a synchronized downside shock across the fixed-13 universe, prevent new/increased long exposure for the following UTC day while leaving short-side targeting unchanged and preserving existing long quantities. This tests a common downside-jump proxy, not a fitted multivariate jump-intensity model.
- Signal, frozen before replay: from completed UTC daily mark-price close-to-close returns, count fixed-13 constituents with daily return <= -5%. If at least 4 of 13 coins meet the threshold, set the long-entry block for the next UTC day. The 23:00 UTC mark candle becomes available at 00:00 UTC next day; apply state at the first subsequent aligned funding event. No same-day look-ahead. The next completed daily signal renews or clears the block.
- Existing long positions are held at their current quantity during a triggered state; new long entries and long increases are blocked. Short-side ranking/targeting is unchanged. The base 7-day funding lookback, weekly rebalance, regime policy, 3x leverage, SL60 / TP10, two positions per permitted side, 5 bp one-way fee and 2 bp one-way slippage are unchanged.
- Replay: 2024-12-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (700 days); 100 USDT initial equity; exact legacy fixed-13 set. Each symbol passed data validation: 99.8571% hourly mark coverage, 100% funding coverage, 2,100 funding events, inferred 8-hour interval, maximum gap 1.0x.
- First run [46751862251](https://github.com/MeaAi/mea/actions/runs/46751862251) passed syntax validation and data loading but stopped before simulation due to a driver argument mismatch (initial_equity unsupported by the copied simulator). It produced no valid result and is discarded. Removed the unsupported argument; simulator's fixed initial capital is 100 USDT.
- Corrected successful GitHub Actions run: [46752003180](https://github.com/MeaAi/mea/actions/runs/46752003180); final tested head SHA cd905c2e4b7583f69f2a45628748d6a3c91d76d0; artifact ID 15541849881; artifact ZIP SHA-256 304b047a38a65666232a41a9f2676f0a53359dcb2156651d745788e461396355. Syntax check, 13-symbol data validation, simulation and artifact upload all succeeded.
- Matched control reproduced EXP-113 exactly: final equity 332.779336 USDT; net return +232.7793%; hourly adverse-mark maximum DD -68.9805%; peak 489.211517 USDT at 2025-07-12 00:00 UTC; no simulated liquidation.
- Candidate EXP-117: final equity 261.325821 USDT; net return +161.3258%; peak 430.244535 USDT at 2025-07-12 00:00 UTC; hourly adverse-mark maximum DD -70.6524%; no simulated liquidation. Candidate PnL: price +212.858495 USDT; funding +16.448590; fees -48.558511; slippage -19.422753.
- Matched comparison: candidate final equity was 71.453515 USDT lower than control; net return fell by 71.4535 percentage points; max drawdown worsened by 1.6719 percentage points (-68.9805% to -70.6524%). Higher-return gate=false; lower-drawdown gate=false; dual gate=false.
- Signal incidence: 728 completed daily observations; 60 triggered days (8.2418%). The block did not improve either required metric. The candidate had 8 stop-loss exits and 168 take-profit exits versus control 6 and 171 respectively.
- Interpretation: this exact daily -5% / 4-of-13 breadth signal, one-day long-entry block and preserve-existing-longs rule is rejected. Do not promote or repeat unchanged. It reduced upside and worsened adverse-mark drawdown.
- Limitations: daily <= -5% coin-return breadth is a simple proxy for common downside jumps; it is not a fully estimated jump process. Hourly OHLC and static maintenance-margin/liquidation assumptions do not reproduce Binance's exact liquidation engine. The fixed-13 universe may contain survivorship and historical contract-eligibility bias. No live orders.
- Disposition: EXP-117 COMPLETED / REJECTED under the mandatory dual gate. MEAFLOW72 main, archived MEAFLOW-52 and fixed-13 reference remain unchanged.


## EXP-118 — multi-factor relative-strength ranking (REGISTERED; RESULT PENDING)
- Isolated branch: \`research/exp118-multifactor-relative-strength\`, forked from the completed EXP-117 research branch. Protected MEAFLOW72 main, archived MEAFLOW-52 and fixed-13 reference are not modified.
- Objective: test whether a cross-sectional composite of market-residual return quality and downside sensitivity can improve both net return and hourly adverse-mark maximum drawdown versus the matched fixed-13 control.
- Frozen factors: (1) 7-day log return residualized by trailing 30-day OLS BTC beta; (2) 14-day fraction of positive daily residual returns using the same beta; (3) 30-day downside beta estimated only on hourly observations where BTC hourly return is negative.
- Composite: cross-sectional z(residual momentum) + 0.5*z(residual trend consistency) - 0.5*z(downside beta). Highest two symbols long and lowest two short. No funding, volume/liquidity, raw-volatility or standalone momentum score is used.
- Signal timing: refresh once per UTC day at 00:00 using only the completed 23:00 UTC mark close and earlier bars; scores become eligible at the next funding/rebalance event. No same-day look-ahead.
- Matched replay: 2024-12-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive; initial 100 USDT; fixed 13 symbols; 3x; SL60/TP10 ROE; 5 bp one-way commission + 2 bp one-way slippage; two positions per permitted side; 7-day funding lookback and weekly rebalance; bull=both, bear=short-only, sideways=hold, unknown=flat.
- Control uses the original 7-day funding-rate cross-sectional ranking; candidate changes only the ranking score. All other simulator mechanics and parameters are shared. Data validation requires >=99% hourly mark coverage, >=99% funding coverage and max funding gap <=2.01x median interval for every symbol.
- Acceptance: candidate must beat matched control on both final equity/net return and less-negative hourly adverse-mark maximum drawdown. A numerical dual-gate pass remains research-only pending accounting audit and chronological OOS validation. Do not promote an in-sample-only result.
- Workflow: \`.github/workflows/exp118-multifactor-relative-strength.yml\`; driver: \`research/exp118_multifactor_relative_strength.py\`; simulator: \`research/exp118_peak_simulator.py\`; artifact: \`research-results/exp118_multifactor_relative_strength.json\`.
- Status: completed; candidate rejected under the mandatory dual gate. See final results below.


### EXP-118 — final matched results (COMPLETED; REJECTED)
- Valid corrected runs: [46756942706](https://github.com/MeaAi/mea/actions/runs/46756942706) at head \`1f177bb2f0e19be4542b43e2fb6bcc620d3ccbd9\`, and independent exact replay [46756949350](https://github.com/MeaAi/mea/actions/runs/46756949350) at head \`9c3535c9089a0f922704d55b5c1c7190a2984a89\`. Both completed successfully and reproduced every reported headline metric exactly.
- Artifact 1: ID \`15543944567\`, ZIP SHA-256 \`ecb862534b38a1fa80d4025359dfdbbb53be3e99b2e776b0a28d602c7313cba1\`. Artifact 2: ID \`15545960840\`, ZIP SHA-256 \`26c2afb99e50d370c8a052c8b9024560d82b76c23727ee854312028d0dfe0655\`. Both JSON artifacts were downloaded and inspected.
- Replay period: 2024-12-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (700 days); initial equity 100 USDT; fixed-13 symbols; 3x; SL60/TP10 ROE; 5 bp one-way commission + 2 bp one-way slippage; two positions per permitted side; 7-day funding lookback; weekly rebalance; bull=both, bear=short-only, sideways=hold, unknown=flat.
- Data validation: all 13 symbols passed; hourly mark coverage 99.8571%, funding coverage 100%, 2,100 funding events per symbol, median interval 8 hours, maximum gap 1.0x. Factor schedule produced 697 daily updates with all 13 symbols eligible at every update.
- Matched control (original funding-rate rank): final equity \`332.779336 USDT\`; net return \`+232.7793%\`; hourly adverse-mark max DD \`-68.9805%\`; peak \`489.211517 USDT\` at 2025-07-12 00:00 UTC; no simulated liquidation.
- EXP-118 candidate (multi-factor rank): final equity \`256.506509 USDT\`; net return \`+156.5065%\`; hourly adverse-mark max DD \`-68.0509%\`; peak \`475.968452 USDT\` at 2025-08-07 04:00 UTC; no simulated liquidation.
- Matched deltas: final equity \`-76.272827 USDT\`; net return \`-76.2728 percentage points\`; max-DD improvement only \`+0.9296 percentage points\` (less negative). Candidate passes the lower-drawdown gate but fails the higher-return gate; strict dual gate=false.
- Candidate PnL reconciliation: price PnL +232.003551; funding +4.500999; fees -57.142079; slippage -22.855962; initial 100 USDT plus these components equals final 256.506509 USDT within rounding. Control accounting also reconciles.
- Regime attribution: candidate net contribution bull -100.693169 USDT, bear +463.551001 USDT, sideways -206.351323 USDT. The factor rank did not solve the sideways regime weakness and was materially weaker in bull conditions.
- Invalid attempts and corrections: run [46756509334](https://github.com/MeaAi/mea/actions/runs/46756509334) failed before simulation because factor-rank state was not initialized. Runs [46756800609](https://github.com/MeaAi/mea/actions/runs/46756800609) and [46756806605](https://github.com/MeaAi/mea/actions/runs/46756806605) completed but were excluded because the driver had not yet matched the fixed-13 sideways=hold policy. Their metrics are not used. Subsequent runs 46756942706 and 46756949350 used the corrected initialization, score direction (higher composite -> long), no mixing of missing factor scores with funding scores, and sideways=hold control; they reproduced exactly.
- Disposition: EXP-118 COMPLETED / REJECTED. It improved hourly adverse-mark maximum drawdown by just 0.9296 pp but reduced final equity by 76.272827 USDT; therefore it fails the required simultaneous improvement. Do not promote or repeat unchanged. No OOS promotion test is warranted after failing the in-sample gate.
- Protected refs verified after the experiment: \`MEAFLOW-72\` SHA \`a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1\`; \`archive/fixed13-baseline-2026-12-01\` SHA \`a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1\`. Both remain unchanged.
- Limitations: this is an in-sample two-year historical replay, not live trading; hourly OHLC and static margin/liquidation assumptions are approximations; fixed-13 survivorship and historical contract-eligibility bias remain.


## EXP-119 — LSOB causal fixed-13 replay (RUNNING)
- Isolated branch: `research/exp119-lsob-fixed13`; parent: EXP-118 branch head `564638b3256c062975863675d97bd2391c001d4e`. Protected MEAFLOW-72 main SHA remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Source: `maxs231/lsob-backtest`, source tree SHA `710eef5926f9f37f43581b8609c56c8e08f49403`.
- Candidate implementation: causal 1h USD-M mark-price adaptation; pivots require 3 right-hand bars and are only eligible after confirmation before the sweep; sweep rejection followed by exactly 3 completed displacement candles; order-block limit setup becomes active only after the displacement close; earliest fill is the following hour; pending expiry 24h; 2R target; stop wins ambiguous stop/target candles.
- Portfolio adaptation: fixed 13 symbols; 100 USDT; max 2 concurrent positions; 2% equity risk per trade; aggregate gross-notional cap 3x; 5 bp commission + 2 bp adverse slippage per side; Binance USD-M funding cashflows included.
- Matched control: EXP-118 simulator, 3x, 2 positions per side, 7-day funding lookback and rebalance, bull=both, bear=short-only, sideways=hold, unknown=flat, SL60/TP10 ROE; same 2024-12-01 through 2026-11-01 period, same 13 symbols, same 100 USDT and 5bp+2bp cost assumptions.
- Data: Binance Vision USD-M 1h markPriceKlines + fundingRate; coverage gate requires >=99% mark and funding coverage and max funding gap <=2.01 median intervals for every symbol.
- Workflow: run `46760894293` (current corrected implementation, head `59d37463bacfb82ba94e99eef4c23db133db5b97`); status running at registration. An earlier run `46760798003` used the initial code version and is not the authoritative run.
- Status: implementation syntax check passed; simulation pending. No result or promotion decision recorded yet. Acceptance requires both higher final equity and less-negative hourly adverse-mark max drawdown than the matched control. Absolute drawdown, liquidation flag, fill-model caveats and accounting must also be reviewed.


## EXP-119 — LSOB causal fixed-13 replay (COMPLETED; REJECTED)
- Corrected successful GitHub Actions run: [46764445531](https://github.com/MeaAi/mea/actions/runs/46764445531), conclusion success; tested head `102fd45da4e36380de64db56ab9242a3ff55d1fa`; artifact ID `15548821738`.
- Earlier attempts excluded: run [46760894293](https://github.com/MeaAi/mea/actions/runs/46760894293) completed but its zero-trade output was invalid because pivot comparisons used the wrong OHLC fields. Pivot indexing was corrected; a subsequent run failed because the trade report referenced undefined variable `gross`. The report field was corrected to `delta`; only run 46764445531 is authoritative.
- Source: `maxs231/lsob-backtest`, source tree SHA `710eef5926f9f37f43581b8609c56c8e08f49403`.
- Replay: 2024-12-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (700 days); 100 USDT start; fixed-13; 3x gross-notional cap; 5 bp commission + 2 bp adverse slippage per side. Binance USD-M hourly markPriceKlines and funding cashflows.
- Data validation: all 13 symbols passed; hourly mark coverage 99.8571%; funding coverage 100%; 2,100 funding events per symbol; median funding interval 8 hours; maximum gap 1.0x.
- Candidate rules: 3 right-bar pivot confirmation before sweep eligibility; sweep rejection followed by exactly 3 completed displacement candles; OB limit setup active only after displacement close; earliest fill next hour; 24-hour pending expiry; 2R target; stop wins ambiguous stop/target candle; one open position per symbol; maximum 2 concurrent portfolio positions; 2% equity risk per trade; aggregate gross cap 3x.
- Matched control (MEAFLOW72 fixed-13 simulator): final equity 332.779336 USDT; net return +232.7793%; hourly adverse-mark max DD -68.9805%; peak 489.211517 USDT at 2025-07-12 00:00 UTC; no simulated liquidation.
- EXP-119 candidate: final equity 103.371261 USDT; net return +3.3713%; hourly adverse-mark max DD -79.2916%; 866 completed trades; 2 open positions and 1 pending setup at period end; no simulated liquidation.
- Candidate counts: 1,845 setups; 868 fills; 645 expired; 309 invalidated; 528 stops; 338 targets; 0 liquidations.
- Candidate PnL: price +476.393693 USDT; funding -0.641654; fees -337.414830; slippage -134.965948. High turnover/cost drag materially eroded gross price PnL.
- Matched deltas: final equity -229.408075 USDT; net-return delta -229.4080 percentage points; maximum drawdown worsened by 10.3111 percentage points (from -68.9805% to -79.2916%). Both acceptance gates failed.
- Disposition: EXP-119 COMPLETED / REJECTED. Do not promote or repeat unchanged. The strategy loses nearly all starting-capital growth after fees/slippage and produces worse adverse-mark drawdown than control. Main MEAFLOW-72, archived MEAFLOW-52 and fixed-13 baseline remain untouched.
- Limitations: hourly mark OHLC cannot resolve intrabar ordering; stop-first convention is used. Limit fills assume touch without historical queue position or maker fill probability. Aggregate gross cap and maintenance/liquidation proxies are approximations, not Binance's private margin engine. This is an in-sample replay, not live execution; fixed-13 survivorship/listing-history bias remains.


## EXP-120 — public mom2 + breakout + volume ensemble (COMPLETED; REJECTED)
- Isolated branch: `research/exp120-mom2-ensemble-fixed13`; branch parent is protected MEAFLOW-72 SHA `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`. Main and MEAFLOW-52 were not modified.
- Authoritative run: [46774685470](https://github.com/MeaAi/mea/actions/runs/46774685470), successful; tested HEAD `2942a7d35ddc39e8c3923c681ba4d706ec42df74`; artifact ID `15554890823`; artifact SHA-256 `149f3f7f03dbd50bb2b17e886b7604515dcc2442bcbace455eda0994b428b840`.
- External source: [serranomonandrei-cmyk/crypto-trading-bot](https://github.com/serranomonandrei-cmyk/crypto-trading-bot), master commit `7339a90f95536b89a2a069d3b56acf426640ff73` (single initial commit dated 2026-06-12; repository reported 0 stars at inspection). README claims 49 pairs, 15x and 5/5 profitable windows. The repository's README, `mom2_lev.py`, `realistic_final.py` and `arsenal_config.json` describe inconsistent pair counts, leverage/sizing and OOS performance; README also references `live_bot.py`, which was absent from the inspected tree.
- Source hypothesis: 2-bar momentum, 10-bar breakout, 2.5x volume spike; 1.5x ATR stop, 2x ATR target, 12-bar maximum holding time; learned per-symbol x regime x signal-direction allowlist.
- Replay: fixed 13 MEAFLOW universe; initial 100 USDT; IS filter training 2024-12-01 through 2025-12-30; strictly chronological OOS 2026-01-01 through 2026-06-12 (163 days); 4h USD-M OHLCV signals; 1h mark-price OHLC for adverse DD and exits; funding cashflows included. All 13 symbols passed data coverage: 100% hourly mark coverage, 100% funding coverage, 489 funding events per symbol, maximum funding gap 1.0x median.
- Execution corrections versus source: ATR uses only completed signal candle (source uses next candle high/low to size stops, creating lookahead); next 4h open entry; 5 bp taker fee + 2 bp adverse slippage per side; $5 initial margin per position (fixed 5% of starting capital), notional = $5 x leverage; one position per symbol; available-margin checks; isolated liquidation approximation at 0.5% maintenance plus 1% liquidation fee; hourly adverse-mark DD; funding included. Stop wins ambiguous hourly mark candles. No future OOS labels used in the learned filter.
- Matched MEAFLOW72 control for the same OOS dates and same fixed-13 data: 3x, 5 bp fee + 2 bp slippage per side, 7-day funding lookback and rebalance, bull=both, bear=short-only, sideways=hold, unknown=flat, SL60/TP10 ROE. Final equity 125.954820 USDT; net return +25.9548%; hourly adverse-mark max DD -43.5592%; no liquidation.
- Candidate results (final equity / net return / hourly adverse-mark max DD / completed trades / liquidations):
  - 1x learned filter: 101.825942 USDT / +1.8259% / -12.9863% / 860 / 0.
  - 3x learned filter: 103.523693 USDT / +3.5237% / -37.7357% / 1,011 / 0.
  - 15x learned filter: 4.526488 USDT / -95.4735% / -98.1119% / 794 / 16.
  - 15x unfiltered: 7.973684 USDT / -92.0263% / -98.1976% / 1,539 / 43.
- Candidate costs and funding (15x learned filter): fees 71.896396 USDT; slippage 23.802745 USDT; funding -2.853680 USDT; gross price PnL +3.079309 USDT. Accounting reconciliation delta 0.00000000 USDT. 15x unfiltered: fees 147.964240; slippage 46.152324; funding -4.182766; gross price PnL +106.297550; one open position at end.
- Acceptance: no candidate beats matched control on both final equity and less-negative hourly adverse-mark max DD. 1x/3x reduce drawdown but also materially reduce final equity; 15x variants nearly wipe out capital and trigger liquidations. EXP-120 COMPLETED / REJECTED. No promotion; do not repeat unchanged.
- Source audit: original scripts omit funding and liquidation, use closed-trade-only drawdown, allow unlimited concurrent cross-symbol exposure, and use next-candle OHLC in ATR sizing. The README's headline results are therefore not directly comparable to this audit replay. The 49-pair source portfolio was not replicated; this experiment deliberately used the user's fixed-13 universe.
- Invalid/diagnostic runs excluded from headline result: run 46773976844 failed because the copied helper was absent; run 46774035154 hit Binance REST HTTP 451 and was replaced with public Binance Vision archives; run 46774158409 used a first-signal-only training filter and was superseded; run 46774384407 corrected all-signal training but its slippage report double-counted entry slippage; final run 46774685470 contains the corrected filter and reconciled accounting.
- Disposition: EXP-120 is research-only and rejected. Protected MEAFLOW-72 and archived MEAFLOW-52 remain untouched.


## EXP-121 — fixed-13 daily reversal signal (COMPLETED / REJECTED)
- Isolated branch: `research/exp121-fixed13-daily-reversal`, created from `archive/fixed13-baseline-2026-12-01`; protected MEAFLOW72 main and archived MEAFLOW-52 are not modified.
- Question: does a one-day cross-sectional reversal signal improve both net return and hourly adverse-mark maximum drawdown within the exact legacy fixed-13 portfolio?
- Universe: BTCUSDT, ETHUSDT, BNBUSDT, XRPUSDT, ADAUSDT, DOGEUSDT, SOLUSDT, LINKUSDT, LTCUSDT, BCHUSDT, DOTUSDT, TRXUSDT, AVAXUSDT.
- Candidate: at each UTC daily rebalance, use the previous completed UTC daily mark-price return; long the two lowest-return symbols and short the two highest-return symbols. No same-day look-ahead.
- Matched control: same fixed-13 universe, daily rebalance, two positions per permitted side, 3x total gross exposure, SL60/TP10 position-margin ROE, regime policy, 5 bp one-way commission and 2 bp one-way slippage; only ranking score differs (trailing 7-day funding score).
- Gross sizing: when both sides active, 1.5x long + 1.5x short; bear short-only receives 3x gross; two equal-weight positions per active side.
- Regime: trailing 30-day BTC mark return >+5% bull, <-5% bear, otherwise sideways; bull both, bear short-only, sideways hold, unknown flat.
- Replay: 2024-12-01 through 2026-11-01 exclusive; initial 100 USDT; Binance Vision USD-M hourly markPriceKlines and fundingRate; coverage >=99% and max funding gap <=2.01x median interval.
- Data validation: all 13 symbols passed; hourly mark coverage 99.8571% each; funding coverage 100.0% each (2,100 events per symbol, 8-hour interval, max gap 1.0x). Replay completed in 26 seconds; 700 calendar days; 16,792 hourly adverse checks.
- Matched daily funding-rank control: final equity 15.464957 USDT; net return -84.5350%; hourly adverse-mark max DD -95.7877%; 554 rebalances; 18 SL exits; 292 TP exits; price PnL -68.071022; funding +2.849098; fees 13.795224; slippage 5.517895 USDT; no liquidation.
- Daily reversal candidate: final equity 4.396779 USDT; net return -95.6032%; hourly adverse-mark max DD -97.8990%; 554 rebalances; 19 SL exits; 337 TP exits; price PnL -76.033758; funding +0.089126; fees 14.041913; slippage 5.616676 USDT; no liquidation.
- Candidate minus control: final equity -11.068178 USDT; net-return delta -11.0682 percentage points; max-DD improvement -2.1113 pp (candidate DD is 2.1113 pp worse). Neither gate passed. Accounting reconciliation: control 0.00000000 USDT; candidate 0.00000000 USDT.
- Disposition: EXP-121 COMPLETED / REJECTED. Daily reversal underperformed the matched daily funding-rank control on both net return and drawdown; no promotion. Protected MEAFLOW72 main and archived MEAFLOW-52 remain untouched.
- Workflow: run 46920593053 (success); artifact 15627436776; final result recorded in artifact. Both daily portfolios lost most of their starting capital over this 700-day replay; this is not a deployable strategy result and does not supersede canonical MEAFLOW72 schedule.


## EXP-122 — fixed13, each position at 3x (REGISTERED; RESULT PENDING)
- Isolated branch: `research/exp122-fixed13-3x-per-position`, forked from completed EXP-121 research branch. Protected MEAFLOW72 main, archived MEAFLOW-52 and fixed13 baseline remain unchanged.
- User-requested variant A: every selected coin position individually targets 3.0x current portfolio equity notional. With two longs and two shorts in bull regime, gross exposure is 12x total (6x long + 6x short); in bear short-only regime, gross exposure is 6x total. This is distinct from 3x portfolio gross exposure in EXP-121.
- Signal comparison: EXP-121 daily reversal (long two weakest prior-day returns, short two strongest) versus matched daily trailing-7d funding-rank control. Both use identical 3x-per-position sizing.
- Period: 2024-12-01 through 2026-11-01 exclusive; 100 USDT; fixed 13 coins; daily rebalance; two positions per active side; SL60/TP10 position-margin ROE; bull=both, bear=short-only, sideways=hold, unknown=flat; 5 bp one-way commission + 2 bp one-way slippage; funding cashflows included.
- Sizing implementation explicitly changes per-side target notional to `3.0 x equity x positions_per_side`; margin/ROE accounting remains 3x per position. This yields 12x gross in bull and 6x in bear. Data coverage gate matches EXP-121 (>=99% hourly marks/funding and <=2.01x funding gap).
- Acceptance: candidate must beat its same-3x-per-position control on both net return and less-negative hourly adverse-mark max drawdown. Absolute drawdown and liquidation flag remain critical; no promotion from in-sample results.
- Workflow: `.github/workflows/exp122-fixed13-3x-per-position.yml`; driver: `research/exp122_fixed13_3x_per_position.py`; artifact: `research-results/exp122_fixed13_3x_per_position.json`.
- Status: preregistered; result pending. Do not interpret until successful workflow artifact and accounting reconciliation are inspected.


### EXP-122 — corrected final results (COMPLETED / REJECTED)
- Authoritative corrected GitHub Actions run: [46926009074](https://github.com/MeaAi/mea/actions/runs/46926009074), success; tested HEAD `727c089faed32e06b342d5860bcbf0517c1a67bb`; artifact ID `15630129964`; artifact SHA-256 `7bdababd255c96b3113f59e27d7144775c72ec7fe086112988cc9fa358a59c91`.
- The initial artifact from run `46925723066` was excluded from headline reporting because liquidation stress PnL/fee accounting was not fully reconciled and adverse equity was allowed below zero. A first attempted correction run `46925966369` failed safely because the runtime patch's newline matcher did not match; it produced no artifact. The final run separately corrected liquidation accounting and clamped adverse equity at zero.
- Period: 2024-12-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (700 days); 100 USDT initial equity; fixed 13 symbols; 3x notional per selected coin position; two positions per active side; daily rebalance; SL60/TP10 ROE; bull=both, bear=short-only, sideways=hold, unknown=flat; 5 bp commission + 2 bp slippage per side; funding cashflows included.
- Sizing: each selected coin position targets 3x current equity. Bull regime with 2 longs + 2 shorts = 12x gross (6x long + 6x short); bear regime with 2 shorts = 6x gross. This is materially more exposure than EXP-121's 3x portfolio gross.
- All 13 symbols passed data coverage: 99.8571% hourly marks, 100% funding coverage, 2,100 funding events per symbol, 8-hour funding interval, max gap 1.0x.
- Matched daily funding-rank control: final equity 0.000000 USDT; net return -100.0000%; hourly adverse-mark max DD -100.0000%; liquidation 2025-03-02 15:00 UTC; 89 rebalances; 3 SL exits; 45 TP exits.
- Daily reversal candidate: final equity 0.000000 USDT; net return -100.0000%; hourly adverse-mark max DD -100.0000%; liquidation 2024-12-09 21:00 UTC; 2 rebalances; 0 SL exits; 4 TP exits.
- Matched differences: final equity 0.000000 USDT; net-return delta 0.0000 pp; max-DD difference 0.0000 pp. Both dual-gate conditions fail (no improvement in either metric); candidate liquidates approximately 83 days earlier than the control.
- Accounting audit: control reconciliation 0.000000 USDT; candidate +0.000001 USDT (rounding). Liquidation fee and equity-floor adjustment are separately recorded. Drawdown is floored at -100%, because equity cannot be negative.
- Disposition: EXP-122 COMPLETED / REJECTED. 3x per-position sizing (12x bull gross / 6x bear gross) wipes out both portfolios in the historical replay; daily reversal is substantially worse in time-to-liquidation. Do not promote, do not deploy, and do not repeat unchanged.
- Protected MEAFLOW72 main and archived MEAFLOW-52 were not modified. This is a historical approximation using hourly mark OHLC and static margin/liquidation assumptions, not Binance's exact liquidation engine.


## EXP-123 — fixed13 long/short 70/30 allocation (REGISTERED; RESULT PENDING)
- Isolated branch: `research/exp123-fixed13-70-30-long-short`, forked from corrected EXP-122 research branch; protected MEAFLOW72 main, archived MEAFLOW-52 and fixed13 baseline are not modified.
- User-selected option B: keep total gross exposure unchanged and allocate 70% to long / 30% to short when both sides are active. Matched control uses 50% long / 50% short. Options A/C are not run in this experiment.
- Universe: same fixed 13 USDT-M symbols; initial equity 100 USDT.
- Period: 2024-12-01 00:00 UTC through 2026-11-01 00:00 UTC exclusive (700 days).
- Portfolio rules: 3x total gross target; two positions per active side; 7-day trailing funding ranking; weekly rebalance; bull=both sides, bear=short-only (all permitted gross exposure to shorts), sideways=hold existing positions, unknown=flat; SL60 / TP10 position-margin ROE; 5 bp one-way commission + 2 bp one-way slippage; funding cashflows included.
- B sizing in bull: 2.1x gross long + 0.9x gross short = 3.0x total. Control: 1.5x long + 1.5x short = 3.0x total. In bear, both use 3.0x short-only; sideways freezes current holdings.
- Signal, coin universe, leverage, total gross exposure, rebalance cadence, risk exits and costs remain identical; only long/short allocation changes. Compare final equity/net return and hourly adverse-mark max DD. Control must reproduce EXP-113 fixed13 two-year baseline (100 -> 332.779336 USDT, +232.7793%, DD -68.9805%) before candidate can be interpreted.
- Workflow: `.github/workflows/exp123-fixed13-70-30-long-short.yml`; driver: `research/exp123_fixed13_70_30_long_short.py`; expected artifact: `research-results/exp123_fixed13_70_30_long_short.json`.
- Acceptance: B must increase net return and make hourly adverse-mark max DD less negative than matched 50/50 control. If either gate fails, reject; even a pass remains research-only pending accounting and OOS review.
- Status: preregistered; replay pending. Do not promote or alter protected main/archive.


## EXP-121 — fixed13 daily reversal (REJECTED)
- Two-year replay, 2024-12-01 to 2026-11-01 exclusive; 100 USDT; fixed13; 3x gross; SL60/TP10 ROE; 5bp commission + 2bp slippage each way; funding included.
- Control final 15.464957 USDT (-84.5350%), DD -95.7877%; daily reversal candidate 4.396779 USDT (-95.6032%), DD -97.8990%. Candidate worse on both gates. Run 46920593053; artifact 15627436776.

## EXP-122 — 3x per selected position (REJECTED)
- User-requested interpretation: each selected position targets 3x portfolio equity; bull with 2 longs + 2 shorts implies 12x gross, bear short-only 6x. Two-year fixed13 replay with SL60/TP10 ROE and same fees/slippage/funding.
- Both control and candidate liquidated to 0 USDT / -100% return / -100% DD; candidate liquidated earlier. Coverage passed: hourly mark 99.8571%, funding 100%. Run 46926009074; artifact 15630129964. Rejected for catastrophic liquidation risk.

## EXP-123 — fixed13 70/30 long-short allocation (REJECTED)
- Two-year replay; 3x total gross. Bull candidate 2.1x long + 0.9x short versus 1.5x/1.5x control; bear short-only full 3x; SL60/TP10 ROE; 5bp commission + 2bp slippage each way; funding included.
- Control: 332.779336 USDT, +232.7793%, hourly adverse DD -68.9805%. Candidate: 276.320123 USDT, +176.3201%, DD -74.8607%. Both gates failed. Run 46926773351; artifact 15629459805. No promotion.

## EXP-124 — drawdown-triggered gross exposure throttle (REGISTERED; RESULT NOT YET RUN)
- Isolated branch: `research/exp124-drawdown-throttle`; based on EXP-123 research branch, not protected MEAFLOW72 main. Protected main SHA remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Matched control: fixed 3x total gross, no throttle. Candidate: same strategy, leverage, universe, signal, SL60/TP10 ROE, costs and funding, but exposure multiplier recalculated at each rebalance from peak-to-current-equity drawdown: <10%=1.00; 10–20%=0.67; 20–30%=0.33; 30–40%=0.15; >=40%=0.00.
- Period 2024-12-01 to 2026-11-01 exclusive; initial 100 USDT; fixed13; 2 positions per side; weekly/regime rebalance; 5bp commission +2bp slippage per side. Same regime policy as EXP123.
- Driver: `research/exp124_fixed13_drawdown_throttle.py`; workflow: `.github/workflows/exp124-drawdown-throttle.yml`; output expected: `research-results/exp124_fixed13_drawdown_throttle.json`.
- Status: implementation committed on the isolated branch, but GitHub Actions has not produced a run/result in the observed run query. Do not report a backtest result or promote until the workflow executes, data coverage passes, baseline reproduces EXP123, and accounting reconciles.
- Acceptance: candidate must improve net return AND reduce hourly adverse-mark max DD versus matched control. Absolute DD and liquidation risk remain separate safety checks.


## EXP-124 — drawdown-triggered gross exposure throttle (COMPLETED / REJECTED; authoritative run)
- Successful GitHub Actions run: [46932262486](https://github.com/MeaAi/mea/actions/runs/46932262486); artifact ID 15631509754; tested HEAD `90e0245ab1cf493a00687ab5eee33815e879b898`. Syntax check, replay and artifact upload all succeeded.
- Two-year fixed13 replay (2024-12-01 through 2026-11-01 exclusive), 100 USDT, 3x total gross control, SL60/TP10 ROE, 5bp one-way commission +2bp one-way slippage, funding included; 167 rebalances; 16,792 hourly adverse checks. All 13 symbols passed coverage (99.8571% hourly marks, 100% funding, 2,100 events/symbol, max funding gap 1.0x).
- Control reproduces EXP-113 exactly: final 332.779336 USDT (+232.7793%), max DD -68.9805%, peak 489.211517 USDT on 2025-07-12.
- Drawdown throttle candidate (<10% DD 1.00; 10–20% 0.67; 20–30% 0.33; 30–40% 0.15; >=40% 0.00): final 326.312068 USDT (+226.3121%), max DD -39.1361%, peak 450.002926 USDT on 2025-07-12; not liquidated.
- Difference vs control: final equity -6.467268 USDT; net return -6.4672 percentage points; max DD improved by 29.8444 percentage points. Lower-DD gate passes, higher-return gate fails; dual gate fails. REJECT; do not promote or deploy.
- Accounting reconciliation: control 0.000000 USDT; candidate 0.000000 USDT. Model limitation: hourly mark OHLC and static 0.5% maintenance-margin / 1% liquidation-fee assumptions approximate, not Binance's exact liquidation engine; fixed13 survivorship/contract-eligibility bias remains.
- Protected MEAFLOW72 main and MEAFLOW-52 archive were not modified. This completed result supersedes the earlier “not yet run” status above.


## EXP-125 — softer drawdown throttle (COMPLETED / REJECTED; see authoritative result below)
- Isolated branch: `research/exp125-soft-dd-throttle`, forked from completed EXP-124 research branch; protected MEAFLOW72 main and MEAFLOW-52 archive unchanged.
- Hypothesis: EXP-124's aggressive throttle cut drawdown by 29.8444pp but lowered return 6.4672pp. A milder, later-triggered schedule may preserve more return while still improving adverse DD.
- Control: matched fixed 3x gross EXP-113/124 baseline. Candidate multiplier by peak-to-current equity drawdown at rebalance: <15%=1.00; 15–25%=0.85; 25–35%=0.65; 35–45%=0.40; >=45%=0.20. No exposure is set to zero.
- Same fixed13, 700-day period, 100 USDT, weekly/regime rebalancing, two positions/side, SL60/TP10 ROE, bull=both, bear=short-only, sideways=hold, unknown=flat, 5bp one-way commission +2bp one-way slippage, funding and coverage gates.
- Driver: `research/exp125_fixed13_soft_drawdown_throttle.py`; workflow: `.github/workflows/exp125-soft-dd-throttle.yml`; expected artifact: `research-results/exp125_fixed13_soft_drawdown_throttle.json`.
- The authoritative replay completed; see the completed results entry below. Initial syntax and artifact-path errors were corrected in subsequent commits.
- Acceptance remains strict: candidate must increase net return AND reduce hourly adverse-mark max DD vs control. Otherwise reject. In-sample replay only; no promotion without OOS validation.


## EXP-125 — softer drawdown throttle (COMPLETED / REJECTED)
- Authoritative simulation run: [46932601909](https://github.com/MeaAi/mea/actions/runs/46932601909), tested commit `c271daca6e4d35ae681e0643f73db597323539bf`. Syntax and simulation succeeded; initial artifact upload failed only because driver output path differed from workflow path. Result values are from completed run logs; artifact path has since been corrected for rerun.
- Fixed13 two-year replay, 100 USDT, 3x total gross control, SL60/TP10 ROE, 5bp one-way commission +2bp one-way slippage, funding; 167 rebalances, 16,792 hourly adverse checks. All 13 symbols passed coverage (99.8571% hourly marks, 100% funding, 2,100 events/symbol, max gap 1.0x).
- Control exactly reproduced EXP-113: final 332.779336 USDT (+232.7793%), max DD -68.9805%; baseline reproduction passed; accounting reconciliation 0.000000 USDT.
- Candidate multiplier <15% DD 1.00; 15–25% 0.85; 25–35% 0.65; 35–45% 0.40; >=45% 0.20: final 281.585685 USDT (+181.5857%), max DD -55.0706%; not liquidated. Accounting reconciliation 0.000000 USDT.
- Difference: final equity -51.193651 USDT; net-return delta -51.1936pp; DD improvement 13.9099pp. Return gate failed; DD gate passed; dual gate failed. EXP-125 REJECTED; do not promote/deploy. This softer but earlier-triggered throttle materially cut return and did not satisfy both gates.
- Artifact-path mismatch corrected in driver commit `68630dc6114e0815ae1b988a2eca050649d5bb57`; rerun is for artifact confirmation only, not a new independent result.
- Protected MEAFLOW72 main and MEAFLOW-52 archive unchanged. Historical hourly mark/static liquidation assumptions remain approximate; fixed13 survivorship/contract eligibility bias remains.


## EXP-126 — late-triggered DD throttle (COMPLETED / REJECTED)
- Isolated branch: `research/exp126-late-dd-throttle`, forked from EXP-125 research branch. Protected MEAFLOW72 main and MEAFLOW-52 archive remain untouched.
- Hypothesis: EXP-125 started reducing exposure at 15% DD and gave up 51.19 USDT of final equity. EXP-126 delays the intervention to 30% DD to preserve more of the winning baseline path while reducing the deepest adverse excursion.
- Candidate multiplier at rebalance: <30% DD 1.00; 30–40% 0.85; 40–50% 0.65; >=50% 0.40. Control remains fixed 3x total gross.
- Same fixed13, 700-day period, 100 USDT, 7-day funding rank, weekly/regime rebalance, two positions/side, SL60/TP10 ROE, bull=both, bear=short-only, sideways=hold, unknown=flat, 5bp one-way commission +2bp one-way slippage and funding.
- Driver: `research/exp126_fixed13_late_drawdown_throttle.py`; workflow: `.github/workflows/exp126-late-dd-throttle.yml`; expected output: `research-results/exp126_fixed13_late_drawdown_throttle.json`.
- Strict acceptance: candidate must increase net return AND reduce hourly adverse-mark max DD vs control. If either fails, reject; no promotion without out-of-sample validation.


### EXP-126 — final matched results
- Successful GitHub Actions run: [46933897231](https://github.com/MeaAi/mea/actions/runs/46933897231); tested commit `1bec2117c3eff47f9870d8281ad41916b4de49a4`; artifact ID `15636491402`, ZIP SHA-256 `622b97693411c6b6d38c59fe2ffd4eee3f6e2bdce2d46f51e9c76e8643a01d1c`.
- Control exactly reproduced EXP-113/124/125: final 332.779336 USDT (+232.7793%), max DD -68.9805%. Baseline reproduction passed; both accounting reconciliation deltas were 0.000000 USDT.
- Candidate (DD <30% 1.00; 30–40% 0.85; 40–50% 0.65; >=50% 0.40): final 261.654988 USDT (+161.6550%), max DD -61.9868%; no liquidation. 167 rebalances, 16,792 hourly adverse checks; all 13 data coverage gates passed.
- Candidate final equity -71.124348 USDT vs control; net-return delta -71.1243pp; max DD improved only 6.9937pp. Return gate failed; DD gate passed; dual gate failed. EXP-126 REJECTED; do not promote or deploy.
- EXP-124/125/126 throttle family consistently reduces DD but fails the return gate. Stop repeating this exposure-throttle family unchanged; next research should shift to entry/ranking signal changes, with prior EXP-118/119/120 results checked to avoid duplication.
- EXP-125 artifact confirmation rerun [46933855249](https://github.com/MeaAi/mea/actions/runs/46933855249) succeeded and uploaded artifact ID `15636687398` (SHA-256 `d4dfbc1b651e4dfa4f9eeec30fba941114974e09da584fda71e216986634be2a`).
- Protected MEAFLOW72 main and MEAFLOW-52 archive remain unchanged.


## EXP-127 — 7-day funding acceleration ranking (REGISTERED; replay pending)
- Isolated branch: `research/exp127-funding-acceleration`, forked from completed EXP-126 research ledger; protected MEAFLOW72 main and MEAFLOW-52 archive remain unchanged.
- Hypothesis: baseline ranks symbols by the sum of funding rates over the last 7 days. EXP-127 ranks by the change in funding pressure: recent 7-day funding sum minus the preceding 7-day sum. The lowest acceleration scores are long; highest are short. This tests whether a shift toward more negative/positive funding is more informative than the funding level alone.
- Signal is strictly causal: both windows end at or before the rebalance timestamp; 14 days of history are required. Candidate changes ranking only; same fixed13, 100 USDT, 3x total gross, 2 positions/side, 7-day rebalance, SL60/TP10 ROE, regime policy, 5bp one-way commission +2bp one-way slippage, funding and 700-day replay.
- Matched control is the original 7-day funding-level rank. Strict acceptance: candidate must increase net return AND improve hourly adverse-mark max DD; otherwise reject. Baseline control must reproduce EXP-113 and accounting must reconcile before interpreting.
- Driver: `research/exp127_fixed13_funding_acceleration.py`; workflow: `.github/workflows/exp127-funding-acceleration.yml`; expected artifact: `research-results/exp127_fixed13_funding_acceleration.json`.


### EXP-127 — final matched results (COMPLETED / REJECTED)
- Successful GitHub Actions run: [46934053401](https://github.com/MeaAi/mea/actions/runs/46934053401); tested HEAD `59b0f94a5e6d81d79cf0bb6e8e399dccc7b666be`; artifact ID `15636747850`; artifact ZIP SHA-256 `250f07088856118aaa3ba58c5962604a5d929fac1ae1ce221932631a32b6e100`.
- Two-year fixed13 replay (2024-12-01 through 2026-11-01 exclusive), 100 USDT, 3x total gross, two positions/active side, 7-day rebalance, SL60/TP10 ROE, bull=both, bear=short-only, sideways=hold, unknown=flat, 5bp one-way commission +2bp one-way slippage, funding included; 167 rebalances and 16,792 hourly adverse checks.
- All 13 symbols passed data coverage: 99.8571% hourly marks, 100% funding coverage, 2,100 funding events/symbol, 8-hour interval, maximum funding gap 1.0x.
- Control (7-day funding-level ranking) exactly reproduced EXP-113: final 332.779336 USDT (+232.7793%), hourly adverse-mark max DD -68.9805%; peak equity 489.211517 USDT on 2025-07-12.
- Candidate (recent 7-day funding sum minus preceding 7-day sum; lowest acceleration long, highest short): final 93.236029 USDT (-6.7640%), hourly adverse-mark max DD -75.7886%; peak 293.341381 USDT on 2025-05-05.
- Candidate minus control: final equity -239.543307 USDT; net-return delta -239.5433pp; max-DD improvement -6.8081pp (candidate DD worsened by 6.8081pp). Both strict acceptance gates failed. REJECT; do not promote or deploy.
- Baseline reproduction passed exactly; accounting reconciliation was 0.000000 USDT for both portfolios. All 13 data coverage checks passed.
- Conclusion: funding acceleration was substantially inferior to the original funding-level ranking in this replay. Do not repeat this exact 7d-minus-previous-7d acceleration signal unchanged. Protected MEAFLOW72 main and archived MEAFLOW-52 remain untouched.


## EXP-128 — 7-day funding-sign consistency ranking (REGISTERED; replay pending)
- Isolated branch: `research/exp128-funding-consistency`, created from completed EXP-127 ledger commit `638a93cfd8954928abcb72ced5dacf3f9b806700`. Protected MEAFLOW72 main and archived MEAFLOW-52 remain unchanged.
- Hypothesis: replace funding-level magnitude with the fraction of trailing 7-day funding settlements that were positive. The two lowest positive-settlement fractions rank long; the two highest rank short. This tests persistence/sign consistency rather than funding magnitude or acceleration.
- Strictly causal: only settlements in (rebalance timestamp - 7 days, rebalance timestamp] are counted; at least 12 observations are required. Ranking is the only intended strategy change.
- Matched control: original 7-day funding-level ranking. Same fixed13 universe, 100 USDT, 3x total gross, 2 positions/active side, weekly rebalance, SL60/TP10 ROE, bull=both, bear=short-only, sideways=hold, unknown=flat, 5bp one-way commission +2bp one-way slippage, funding and 700-day replay.
- Driver: `research/exp128_fixed13_funding_consistency.py`; workflow: `.github/workflows/exp128-funding-consistency.yml`; expected artifact: `research-results/exp128_fixed13_funding_consistency.json`.
- Acceptance: candidate must improve net return AND hourly adverse-mark max DD against matched control. Control must reproduce EXP-113; coverage and accounting must pass. Otherwise reject; no promotion from an in-sample replay.


### EXP-128 — final matched results (COMPLETED / REJECTED)
- Two successful GitHub Actions runs with identical results: [46935273332](https://github.com/MeaAi/mea/actions/runs/46935273332) (tested driver commit `2ac2a788c7f0e31216c8dee75fa9f8db6fbc37be`, artifact ID `15637271516`, artifact ZIP digest `sha256:4766ff07711a2f56b435fbb9e8cdedd5ab6ef51365b492bbe8890f692c4615d8`) and duplicate confirmation [46935281383](https://github.com/MeaAi/mea/actions/runs/46935281383) (workflow-only follow-up commit `5102eaaa41fd063bbbbf9d9bf2e27b4cb8bd2f16`, artifact ID `15634868692`, artifact ZIP digest `sha256:bf9c2b343a62d317a7638be2e2606ba97f11c12eda94e2f39751bdc920995fd3`). Both artifact JSON reports were independently downloaded and compared; metrics match exactly. Report JSON SHA-256: first `b277b70c24a463af5fe81f7afd3b9e6e988e0fec8fea4e39ffa717ec4fca9afe`; duplicate `5d184e457474c1fc3e71815ab2142fb340e0b8eea9e23d070413c003d55e0684`.
- Two-year fixed13 replay (2024-12-01 through 2026-11-01 exclusive), 100 USDT, 3x total gross, 2 positions/active side, 7-day rebalance, SL60/TP10 ROE, bull=both, bear=short-only, sideways=hold, unknown=flat, 5bp one-way commission +2bp one-way slippage, funding included; 167 rebalances and 16,792 hourly adverse checks.
- All 13 symbols passed data coverage: 99.8571% hourly mark coverage, 100% funding coverage, 2,100 funding events/symbol, 8-hour settlement interval, maximum funding gap 1.0x.
- Control (original 7-day funding-level rank) exactly reproduced EXP-113: final equity 332.779336 USDT (+232.7793%), hourly adverse-mark max DD -68.9805%, peak 489.211517 USDT on 2025-07-12. Baseline reproduction passed exactly; control accounting reconciliation 0.000000 USDT.
- Candidate (fraction of positive funding settlements in trailing 7-day window; lowest fraction long, highest short; minimum 12 settlements): final equity 146.924067 USDT (+46.9241%), hourly adverse-mark max DD -79.0102%, peak 389.056228 USDT on 2025-08-06. Candidate accounting reconciliation 0.000000 USDT.
- Candidate minus control: final equity -185.855269 USDT; net-return delta -185.8552 percentage points; max-DD improvement -10.0297pp (candidate drawdown worsened from -68.9805% to -79.0102%). Both strict acceptance gates failed. **EXP-128 REJECTED; do not promote or deploy.**
- The duplicate workflow run confirms reproducibility of the same code/result, not an independent experiment. Do not repeat this exact positive-funding-settlement fraction ranking unchanged. The original funding-level rank remains the stronger comparator in this replay.
- Limitations: historical in-sample replay, not live trading; hourly mark OHLC and static 0.5% maintenance-margin / 1% liquidation-fee assumptions approximate rather than replicate Binance's exact liquidation engine; fixed13 survivorship and historical contract-eligibility bias remain.
- Protected MEAFLOW72 main and archived MEAFLOW-52 were not modified.



## PUMP-06 — TP10 price / SL20 ROE at 3x (COMPLETED / REJECTED; 2026-12-03)
- Successful Actions run [47117703591](https://github.com/MeaAi/mea/actions/runs/47117703591), artifact `15730222122` (ZIP SHA-256 `a5b680f77b9f9edf536c245dfaddeea4098b00e722c418a4934e441400b2ad17`). Isolated branch `research/pump06-tp10-sl20roe`; tested code HEAD `0fe33fa2133fd724d31ec30d4297fcd3ae05c69d`.
- 100 USDT start, 3x, 70% equity margin, TP +10% price, SL -20% nominal ROE (= -6.6667% price), next-hour-open after completed signal candle, 5bp fee + 10bp adverse slippage per side, long-only one global position, no funding or liquidation engine.
- 911 symbols, 17,037 monthly objects, **1 failed download** (IncompleteRead); data coverage caveat applies.
- 302 trades, 120 wins (39.74%), PF 0.8361; final equity 0.247204 USDT (-99.7528%); max adverse-mark DD -99.9209%; exits 119 TP / 182 SL / 1 data-end.
- Development: 230 trades, net -98.9991 USDT, PF 0.8365. OOS Jan–Oct 2026: 72 trades, net -0.7537 USDT, PF 0.7421.
- Versus PUMP-05, relative loss and DD improved only slightly; both variants lost virtually all capital. PUMP-06 rejected; no promotion/deployment. Funding, liquidation mechanics and realistic liquidity remain unmodeled. MEAFLOW72 main and archives untouched.
