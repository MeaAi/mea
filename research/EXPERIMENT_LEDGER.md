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
- Status: implementation and GitHub Actions workflow committed; results pending.
- Leverage: 1.5x only; initial equity 100 USDT.
- Matrix: same-leverage no-SL/no-TP baseline; SL-only 10% and 30% ROE; TP-only 10% and 30% ROE; combined SL10+TP10, SL10+TP30, SL30+TP10, SL30+TP30 (9 configurations total).
- Data/costs: same 13-symbol Binance Vision USD-M fundingRate + 1h markPriceKlines; Jan 2023–Oct 2026; 5 bp commission + 2 bp slippage per side.
- Execution convention unchanged from EXP-061: liquidation stress first; stop uses adverse hourly mark extreme; target uses favorable hourly mark extreme; if both touched in one candle, SL takes precedence.
- Compare all candidates against the 1.5x baseline. Acceptance requires both higher net return and less-negative hourly adverse-mark max drawdown. No promotion without accounting audit and chronological OOS validation.
