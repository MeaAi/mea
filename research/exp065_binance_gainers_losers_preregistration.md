# EXP-065 — Binance USD-M Futures daily Top Gainers / Top Losers (PREREGISTRATION)

## Research question
Does a daily cross-sectional momentum portfolio formed from Binance USD-M Futures 24-hour percentage-change rankings produce positive net equity after realistic trading costs?

## Protected strategy
- MEAFLOW-72 protected parent SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- MEAFLOW-72 main and archived MEAFLOW-52 must remain unchanged.
- This experiment is isolated on `research/exp065-binance-gainers-losers`, branched from the EXP-064 research lineage.

## Pre-registered signal and execution
- Venue/universe: Binance USDⓈ-M perpetual contracts quoted in USDT; exclude non-perpetuals, delivery contracts, stablecoin/stablecoin pairs, and contracts not yet listed at the ranking timestamp.
- At each 00:00 UTC daily decision point, compute trailing 24-hour return using only observations available through the decision point.
- Long the 10 highest-return eligible contracts; short the 10 lowest-return eligible contracts.
- Execute at the next available daily bar open, never at the price used to form the ranking.
- Rebalance daily; close removed names and resize retained/new names to equal weights.
- Initial equity: 100 USDT. Gross exposure: 1.0x equity (50% long / 50% short, equally weighted within each sleeve). No leverage amplification.
- Include taker commission at 5 bp per side, slippage at 2 bp per side, and realized funding payments at actual historical funding timestamps/rates.
- Portfolio equity and maximum drawdown must be marked hourly with adverse intrabar prices if hourly mark-price data is available. If only daily OHLC is available, report that limitation and do not compare the DD metric directly with hourly adverse-mark results from earlier experiments.

## Required data integrity
- Reconstruct the eligible contract universe as it existed at each timestamp, including listing and delisting history. A current-contract-only universe is survivorship-biased and must be explicitly labelled a preliminary proxy, not the definitive Binance leaderboard test.
- Ranking timestamps, execution timestamps, symbol eligibility, missing bars, and tie-breaking must be deterministic.
- Exclude a symbol from a ranking if its complete prior-24-hour price history is unavailable.
- No use of future bars, future contract lists, or revised future information in ranking or execution.

## Controls and reporting
- Control A: same daily portfolio timing and universe, but random deterministic long/short selection as a sanity benchmark.
- Control B: buy-and-hold BTCUSDT over the same dates, reported separately (not a matched-risk control).
- Report final equity, net return, hourly adverse-mark maximum DD (if available), turnover, total fees, slippage, funding PnL, number of rebalances, average holdings, and top/bottom symbols' contribution.
- Split results by bull / bear / sideways regimes as descriptive attribution, not as an optimization target.
- Acceptance for any candidate: net return must be positive and hourly adverse-mark DD must be materially lower than the current strategy baseline; relative improvement against a pathological control is insufficient.
- No promotion based on in-sample results. Require chronological OOS validation and accounting reconciliation.

## Data availability gate (must pass before performance simulation)
The existing EXP-060–064 data set is a fixed 13-symbol / 8-alt universe, not a complete historical Binance USD-M contract universe. It cannot support a truthful historical Top-10 Gainers/Losers reconstruction.
Before running performance simulation, obtain and audit a timestamped historical contract universe (including delisted symbols), daily/hourly price history and funding history. If historical listing/delisting coverage cannot be established, run only a clearly labelled current-universe proxy and do not present it as the actual historical Binance leaderboard.

## Initial status
- Registered on isolated research branch.
- Performance simulation: NOT RUN; no result figures exist.
- Reason: historical full-universe contract membership and delisting coverage are not yet verified. Running on EXP-064's fixed coin subset would misrepresent Binance's Top-10 rankings.
