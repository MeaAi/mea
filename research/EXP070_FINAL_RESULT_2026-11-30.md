# EXP-070 final replay result — 2026-11-30

- Experiment: liquid-winner continuation confirmation.
- Branch: `research/exp070-liquid-winner-confirmation`.
- Authoritative workflow: [run 46423169007](https://github.com/MeaAi/mea/actions/runs/46423169007), run #9, conclusion `success`.
- Tested source SHA: `2663e6c51e20da562ca39eb56730401f513ca845`.
- Unit tests: 5/5 passed.
- Period: 2026-08-03 through 2026-10-31 (90 calendar days); initial equity 100 USDT.
- Costs: 5 bp commission + 2 bp slippage per side; funding cash flows included.
- Universe: 887 daily-data symbols; 218 symbols in intraday union. Liquidity = top quartile by trailing 30 completed daily median quote-asset volume.
- Coverage fix: monthly loader starts at the month containing START - 35 days. Daily rank diagnostics confirm 90 candidate days and 90 control days, with zero empty-ranking days. This resolves the earlier 62/90 rebalance defect.

## Results

| Metric | Candidate: 7d-confirmed winners | Matched control: top 24h winners |
|---|---:|---:|
| Final equity | 61.991208 USDT | 66.403755 USDT |
| Net return | -38.008792% | -33.596245% |
| Hourly adverse-mark max DD | -62.451806% | -62.956163% |
| Rebalances | 90 | 90 |
| Selected symbol-days | 900 | 900 |
| Unique symbols | 204 | 204 |
| Turnover | 16,221.189000 USDT | 16,271.749457 USDT |
| Commission | 8.141612 USDT | 8.169100 USDT |
| Slippage | 3.256645 USDT | 3.267640 USDT |
| Funding PnL | +5.500076 USDT | +7.008723 USDT |
| Price PnL | -32.110612 USDT | -29.168228 USDT |
| Liquidation proxy | No | No |
| Accounting residual | -2.13e-14 USDT | -9.95e-14 USDT |

Candidate minus control:
- Final equity: -4.412547 USDT.
- Net return: -4.412547 percentage points.
- Max drawdown: +0.504357 percentage points (candidate DD is slightly less negative).

## Disposition: REJECTED

The candidate marginally reduced max drawdown but materially worsened final equity and net return. It fails the mandatory dual acceptance gate (both net return higher and max drawdown lower). No promotion. Do not add this filter to MEAFLOW72.

## Regime attribution and limitations

This run did not emit regime-attribution totals; therefore bull/bear/sideways contributions are not reported and must not be inferred. Hourly mark OHLC cannot resolve intrahour event order or exact liquidation fills; 0.5% maintenance margin and 1% liquidation fee are simplified portfolio proxies; hourly close PnL and adverse-mark extremes are approximations; archive presence is only a proxy for historical contract eligibility. No liquidation proxy was triggered, which is not proof of exchange liquidation safety.

Protected MEAFLOW72 main (SHA `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`) and archived MEAFLOW-52 were not modified. This result is isolated research only.

Artifact: [EXP-070 results artifact](https://github.com/MeaAi/mea/actions/runs/46423169007/artifacts/15379868348).
