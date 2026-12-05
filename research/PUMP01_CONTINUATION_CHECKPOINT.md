# PUMP01 continuation checkpoint

Last updated: 2026-12-05
Active research branch: `research/pump07-large-flow`
Parent branch: `research/pump01-early-breakout`
Latest checkpoint commit: `d8777917449f733fe8dacbe4428af343a0988521`
Primary registry: `research/PUMP01_EXPERIMENT_LOG.md`

## Resume instructions
1. Read this file and the complete `research/PUMP01_EXPERIMENT_LOG.md` before doing any work.
2. Preserve MEAFLOW72 main, MEAFLOW-52 archive, Fixed13 archive, and all prior experiment branches. Do all PUMP work only on `research/pump07-large-flow`.
3. Do not repeat PUMP-01's rejected unsigned price/volume heuristic or unchanged single-minute OFI/whale/absorption tests.
4. Continue PUMP-07: multi-hour persistence of large aggressive-trade notional flow + flow/price-impact divergence, matched controls, independent episode deduplication, chronological OOS.
5. Before downloading aggTrades, estimate remote compressed sizes and enforce the 150 MB pilot cap. Start with BTCUSDT alone if the BTC/ETH/SOL combined pilot exceeds the cap. Reuse existing klines and do not commit raw archives.
6. Current status is plan registered only. No PUMP-07 download or test result exists. Never report a proposed test as executed.
7. Record every run, failure, correction, data hash, script hash, metrics, and decision in the primary registry immediately after execution. Record tested/not-tested status so experiments are not repeated.
8. Stop only when a candidate passes pre-registered chronological OOS tests against matched controls and realistic execution costs. If it fails, reject and design a genuinely different hypothesis; do not tune on the test set.

## Known PUMP-01 baseline rejection
- 33 Binance USD-M symbols, 2024-01 through 2026-10.
- 931 watch signals.
- 7d +50% event capture within 48h: 5.814%; +100%: 3.448%; +200%: 0%.
- Initial heuristic rejected. It was not an executable trading backtest.

## Important execution limitation
A chat response cannot keep running indefinitely or send itself messages after the session ends. This GitHub checkpoint is the durable handoff mechanism for a later session. Resume from the branch and registry above; do not assume unattended work has happened between sessions.
