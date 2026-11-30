# EXP-089 — 3x SL60 + TP10 sideways-policy diagnostic (completed)

- Branch: `research/exp089-3x-sl60-tp10-sideways-policy-diagnostic`
- Workflow: [46496743712](https://github.com/MeaAi/mea/actions/runs/46496743712), job `142123568053`, success.
- Artifact: `15415396488`; SHA256 `ef2fc38657d521b86ab46c600155edabc454806146460f8cbb594c546005ac4d`.
- Period: 2023-01-01 through 2026-11-01 exclusive; 1,400 days; December 2022 warmup.
- Start equity: 100 USDT; 3x; SL60 + TP10 as ROE percentages of initial position margin.
- Costs: 5 bp one-way commission + 2 bp one-way slippage.
- Fixed universe: 13 USDT perpetual symbols; 7-day lookback/rebalance; 20% cross-sectional tails.
- Same data, simulator, costs and execution order across all variants. Only sideways handling differs.

## Results

| Sideways policy | Final equity | Net return | Hourly adverse max DD | SL exits | TP exits | Hourly sideways exits | Liquidated |
|---|---:|---:|---:|---:|---:|---:|---|
| Hold existing positions; no additions | 2,249.651595 | +2,149.6516% | -68.9805% | 17 | 399 | 0 | No |
| Flat at next scheduled/regime rebalance | 1,055.684545 | +955.6845% | -70.6302% | 11 | 349 | 0 | No |
| Immediate flat at first sideways hour | 257.984995 | +157.9850% | -68.6514% | 10 | 287 | 110 | No |

## Attribution and interpretation

- Relative to hold, scheduled flattening reduced terminal equity by 1,193.967050 USDT (-53.1%); max DD worsened by 1.6497 percentage points.
- Immediate flattening reduced terminal equity by 1,991.666600 USDT (-88.5%); max DD improved by only 0.3291 percentage points.
- Hold variant: price PnL +2,642.807142; funding PnL +212.948626; fees 504.364826; slippage 201.739348 USDT.
- Scheduled-flat variant: price PnL +1,293.158769; funding PnL +74.784010; fees 294.472300; slippage 117.785935 USDT.
- Immediate-flat variant: price PnL +278.364179; funding PnL +24.145796; fees 103.232704; slippage 41.292277 USDT.
- Market-regime time attribution for hold: bull +393.181449; bear +3,491.931262; sideways -1,735.461115 USDT.
- Scheduled-flat market-regime attribution: bull +634.886947; bear +839.541689; sideways -518.744091 USDT.
- Immediate-flat market-regime attribution: bull +105.539750; bear +176.747086; sideways -124.301841 USDT.
- These regime buckets are PnL attribution by the regime in which PnL/execution occurred; they are not themselves a causal estimate of what would have happened had positions been closed.

## Conclusion / disposition

Removing exposure during sideways conditions does reduce the loss booked during sideways hours, but the test shows a much larger reduction in subsequent bull/bear profits and funding capture. Immediate hourly flattening also generates 110 forced exits and materially lowers total market exposure. Scheduled flattening is less disruptive than immediate flattening, but still halves ending equity relative to hold and does not improve drawdown.

Therefore, for this exact 3x SL60+TP10 setup and this in-sample period, the evidence does **not** support removing sideways exposure. The hold policy is the clear terminal-equity winner; neither flattening policy provides a meaningful drawdown improvement. This is diagnostic evidence only, not a promotion decision.

## Limitations

Hourly OHLC cannot resolve intrabar sequencing or gaps. The simulator uses approximate cross-portfolio margin and static 0.5% maintenance-margin / 1% liquidation-fee assumptions, not Binance's exact symbol-specific liquidation engine. Fixed-universe survivorship/listing-history bias and in-sample period dependence remain. No simulated liquidation flag does not establish live liquidation safety. MEAFLOW72 main and archived MEAFLOW-52 were not modified.
