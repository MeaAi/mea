# EXP-072 — EXP-071 basis vs frozen MEAFLOW72 (2026-11-30)

## Disposition
**REJECTED as a MEAFLOW72 replacement candidate.** The basis portfolio failed both required comparison gates: it produced lower net return and a more-negative hourly adverse-mark maximum drawdown than MEAFLOW72. No strategy was promoted or merged into main.

## Reproducibility
- Isolated branch: `research/exp072-basis-vs-meaflow72`.
- Protected MEAFLOW72 snapshot: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1` (unchanged).
- MEAFLOW72 simulator: `research/funding_carry_liquidation_causal.py`, blob SHA `7c1543cb1a0466c78675a12140e4c615b39f67ed`.
- EXP-071 basis signal implementation: `research/exp071_spot_perp_basis.py`.
- Final tested comparison commit: `c7f5946f7e16b2d8278ba6b34fc5d4d2bfe2e059`.
- GitHub Actions run: [46428339097](https://github.com/MeaAi/mea/actions/runs/46428339097), conclusion success; unit tests 4/4 passed; replay and artifact upload succeeded.
- Artifact: `exp072-basis-vs-meaflow72`, ID `15382836940`, SHA-256 `8b511796991bc7a9105ae02f15a57902bfb5a89d5c65a09d09c41789927b2f43`.
- A prior run [46428195369](https://github.com/MeaAi/mea/actions/runs/46428195369) produced the same strategy metrics but failed only because the completeness gate incorrectly required the weekly MEAFLOW72 strategy to make 70 rebalances. The gate was corrected to require at least 80 basis daily rebalances and at least 10 MEAFLOW72 weekly/regime rebalances. No strategy or signal logic changed.

## Matched setup
- Scored dates: 2026-08-03 through 2026-10-31 UTC (90 calendar days).
- MEAFLOW72 warm-up: 2026-07-27 through 2026-08-02, initially flat; its first 7-day funding-rank decision can occur on 2026-08-03.
- Initial equity: 100 USDT each.
- Universe: same fixed 13 USDT pairs (BTC, ETH, SOL, BNB, XRP, ADA, DOGE, LTC, BCH, LINK, AVAX, DOT, TRX).
- Gross exposure: 1.0x for both. MEAFLOW72 uses bull both legs, bear short-only, sideways hold-existing; basis uses 0.5x long + 0.5x short, daily.
- Costs: 5 bp commission + 2 bp slippage per side.
- PnL and adverse drawdown use Binance USD-M hourly markPriceKlines for both strategies.
- Basis signal: prior completed daily spot close / perpetual close - 1; long top 3 and short bottom 3; daily rebalance.
- MEAFLOW72: frozen 7-day funding-score lookback, 7-day rebalance and regime-change rebalance, bottom 20% funding score long / top 20% short, bull both legs, bear short-only, sideways hold-existing, unknown flat.

## Final comparison

| Metric | MEAFLOW72 | Basis | Basis minus MEAFLOW72 |
|---|---:|---:|---:|
| Final equity | 119.845984 USDT | 108.006328 USDT | -11.839656 USDT |
| Net return | +19.8460% | +8.0063% | -11.8397 pp |
| Hourly adverse-mark max DD | -8.8677% | -11.0411% | -2.1734 pp (worse) |
| Rebalances | 22 | 90 | — |
| Liquidation proxy | No | No | — |

**Strict two-part acceptance gate: FAIL.** Basis did not improve either net return or drawdown.

## PnL and costs

| Component | MEAFLOW72 | Basis |
|---|---:|---:|
| Price PnL | +20.529026 USDT | +14.990262 USDT |
| Funding PnL | +0.605685 USDT | +0.479600 USDT |
| Commission | 0.920520 USDT | 5.331096 USDT |
| Slippage | 0.368208 USDT | 2.132438 USDT |

## Regime attribution (net contribution, USDT)

| Regime | MEAFLOW72 | Basis |
|---|---:|---:|
| Bull | +14.460290 | +11.478787 |
| Bear | -5.339527 | +3.631678 |
| Sideways | +10.725221 | -7.028479 |

Basis' main weakness in this window is sideways-market performance; its daily rebalancing also generated materially higher trading costs. MEAFLOW72's sideways hold-existing rule contributed positively in this sample.

## Audit and limitations
- Basis accounting residual: approximately (1.14\times10^{-13}) USDT; MEAFLOW72 reconciliation difference is below 0.02 USDT.
- Both portfolios had no liquidation proxy; this is not proof of live liquidation safety.
- Hourly OHLC cannot reconstruct intrahour order of events or exact fills. Maintenance margin and liquidation fee are simplified proxies.
- The basis simulator applies funding events within hourly intervals, whereas MEAFLOW72 applies funding at settlement timestamps before same-timestamp rebalances. Small boundary-timing differences remain.
- The strategies retain their native rebalance cadences (daily basis vs weekly/regime-triggered MEAFLOW72); this is an intentional strategy-level comparison, not a same-trade-count experiment.
- Single 90-day historical window; not pristine forward OOS. No promotion or live use based on this result.

## Research decision
- Keep MEAFLOW72 unchanged as main.
- Do not add EXP-071 basis to MEAFLOW72.
- Do not repeat EXP-071 against a random control as if that proved superiority over MEAFLOW72.
- Next research lead: examine the **unsigned price-volume factor** described in Luo's 2024 University of Edinburgh thesis and the related 2024 *Journal of Futures Markets* paper. The paper distinguishes unsigned price-volume (non-monotonic/U-shaped) from signed price-volume imbalance (monotonic, order-flow-like). Because OBI/OFI/order-flow tests have already been attempted in this project, do not repeat signed imbalance/OFI. First implement a standalone, point-in-time unsigned price-volume diagnostic and verify its precise definition, then test whether it adds information to the frozen MEAFLOW72 baseline. This is a new research hypothesis, not an established edge.
