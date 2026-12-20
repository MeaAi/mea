# NEXUS-01 independent strategy experiment log

## EXP-NX01-001 — volatility-compression breakout v1

- Status: first backtest executed and rejected; corrected execution-cost/minimum-order version is queued for a second run. First-run commit: `9654514fcceed1a627217a3d1da09d30b80097d1`; Actions run `46940817687`; artifact `15639952678`.
- Branch: `research/nexus01-breakout-v1`; created from the completed research ledger head `b791cc32b2cd6b695c7b6da6926b4e5b07a1e10f`. No MEAFLOW72, MEAFLOW-52 or Fixed13 branch is used as the strategy base.
- Strategy is independently specified: 5-minute volatility compression (Bollinger bandwidth in trailing 288 bars at/below its rolling 20th percentile), then close breaks prior 20-bar high/low, volume exceeds prior 20-bar mean by 1.5x, and direction agrees with completed 1-hour EMA50.
- Execution: signal at bar close, entry at next available 5-minute open; one portfolio position at a time; ATR14 initial stop at 2x ATR; trailing stop at 2.5x ATR; no averaging down; risk budget 1% equity per trade; notional capped at 3x equity.
- Markets: BTCUSDT, ETHUSDT, SOLUSDT USD-M perpetuals; Binance Vision monthly 5m klines, Jan 2024 through Oct 2026 (exclusive end 2026-11-01).
- Costs: 5 bp taker commission and 2 bp slippage each way; historical funding cash flows are now fetched from Binance USD-M funding history. At entry, quantity is rounded down to the live MARKET_LOT_SIZE/LOT_SIZE step and orders below live minQty/MIN_NOTIONAL are skipped; the run records exchange filters and skip count. Initial equity 100 USDT.
- Validation: chronological development period 2024-2025; untouched 2026 period reported separately. No parameter optimization in this first run.
- First-run output was produced as GitHub Actions artifact `nexus01-breakout-v1` (artifact `15639952678`, SHA-256 ZIP `e073ba90611bb2608901ec8102803b229ed2572e6c05b972a38b76ee4e4ec7f7`).
- EXP-NX01-001 first-run result (100 USDT, 2024-01-01 to 2026-10-31): final equity `0.00000098 USDT`; net return `-99.999999%`; max drawdown `-99.999999%`; 4,909 trades; win rate `22.306%`; profit factor `0.5359`; best month `-20.1949%`; worst month `-56.5041%`; no month reached 10x. Rejected. The first run used 5 bp taker fee + 2 bp slippage each way, but did NOT include historical funding or live exchange minQty/minNotional rules. It is not a fully realistic exchange-executable result.
- First-run decomposition: gross winning PnL `+115.4484 USDT`, gross losing PnL `-215.4484 USDT`; 1,095 winners / 3,814 losers. Net PnL by symbol: BTC `-56.1757`, ETH `-26.7382`, SOL `-17.0861` USDT. The signal has negative expectancy across all three symbols; increasing leverage or optimizing the same v1 parameters is not justified.
- Corrected implementation commit `25e5ceb928ec29fac86543af130e4817d2741bec`: fetches USD-M exchange filters and historical funding, rounds quantity down to market lot step, skips below-minimum orders, includes funding cash flows, and reports 2026 OOS equity/return/DD. This corrected version has not yet been run. A clean runner branch `research/nexus01-breakout-v1-exec` was created from the corrected source and a dedicated workflow was added at commit `608a68c3dcaf8321ea5432c1793400d4a0ad88b7`; GitHub created run `46948237237` for commit `608a68c3dcaf8321ea5432c1793400d4a0ad88b7`; it failed during the corrected replay before producing an artifact. Original strategy branch and protected MEAFLOW branches remain untouched.
- Required report: final equity, net return, 5-minute adverse-mark max drawdown, trade count, win rate, profit factor, monthly returns, best/worst month, 2026 OOS trade count/results.
- Acceptance: a high return alone is insufficient. Reject if accounting/data integrity fails, OOS collapses, or drawdown/liquidation risk is unacceptable. 10x monthly is an aspirational research target, not a promised or assumed outcome.
- Model limitations: 5m OHLC cannot resolve intrabar ordering; stop fill is approximated at stop price plus adverse slippage; no exact Binance liquidation engine; single-position simulation. No live deployment or promotion.

- Infrastructure follow-up: created a harmless marker commit `c97922face0cb4c2da9706a4ef96328acc81c5fd` on `research/nexus01-breakout-v1-exec` to force a fresh `push` event. GitHub created run `46947808807` for this commit; it also failed before producing an artifact. Job logs show the 5m Binance Vision archives downloaded successfully for all three symbols and all months, then the first call to `https://fapi.binance.com/fapi/v1/exchangeInfo` returned HTTP 451 from the GitHub runner (region eastus). The root cause is geo-restriction on Binance's REST API, not a missing workflow trigger. A follow-up source fix was committed on the runner branch as `3df01ddb5a563ef6c232068551659414678a3200`: historical funding is now loaded from official Binance Vision monthly `fundingRate` ZIPs; the blocked REST exchangeInfo dependency is removed; current lot increments and published minimum notionals are recorded with explicit caveats, including BTC's documented 2026-04-14 06:30 UTC minimum-notional change. A marker commit `5ca530deb231b87fce0e98ca53dabee56c43ddb8` was then added to request a rerun, but GitHub currently returns no workflow run for either new commit. No corrected metrics or artifact exist yet. No protected strategy branch was modified.


## EXP-NX01-002 — archive-based data-access correction (execution pending)

- Diagnosis: failed Actions runs `46947808807` (job `143700791664`) and `46948237237` (job `143702276447`) both downloaded the full Binance Vision 5m candle archives for BTCUSDT, ETHUSDT and SOLUSDT, then failed on the USD-M REST `exchangeInfo` request with HTTP 451. This confirms GitHub runner geolocation restriction, not a strategy-code or push-trigger failure.
- Corrective source commit on `research/nexus01-breakout-v1-exec`: `3df01ddb5a563ef6c232068551659414678a3200`. Funding now comes from Binance Vision monthly archives at `data/futures/um/monthly/fundingRate/<SYMBOL>/`; the blocked exchange REST call has been removed.
- Execution-rule caveat: current quantity steps are used as historical proxies; minimum notionals are modelled as BTC 100 USDT before 2026-04-14 06:30 UTC and 50 thereafter, ETH 20, SOL 5. These are explicit assumptions, not a reconstructed complete historical exchange-filter archive. Binance notes minimum notional values can change; the model records this limitation.
- Follow-up marker commit: `5ca530deb231b87fce0e98ca53dabee56c43ddb8`. As of this log update, no Actions run has been returned for either new commit. Corrected test remains unexecuted; no performance result is claimed.
- External data references: Binance documents funding-rate history at `/fapi/v1/fundingRate` and its public archive distributes monthly ZIP datasets. The archived data route is used to avoid the 451 REST restriction. [Binance public data README](https://github.com/binance/binance-public-data/).


## EXP-NX01-003 — corrected archive-based replay (executed; rejected)

- Run: GitHub Actions run `46956824710`, job `143733346689`, workflow conclusion `success`; source/merge commit `47751250dfad255be59c4e8b633ed74338a964d7`.
- Artifact: `nexus01-breakout-v1-corrected`, artifact ID `15646777712`, ZIP SHA-256 `373bbbbdba72a0b84d619e8a9e3c7cedaf0aa8380ab59402dd3ed422c37106` (downloaded and inspected).
- The run completed the corrected replay using Binance Vision 5m klines and monthly funding archives. Historical exchange filters are approximated: current lot increments are used as historical proxies; BTC min notional is modelled as 100 USDT before 2026-04-14 06:30 UTC and 50 thereafter, ETH 20, SOL 5. Therefore this is materially improved over v1 but is not an exact reconstruction of every historical exchange filter.
- Result, 100 USDT initial, 2024-01-01 through 2026-10-31:
  - Final equity: **3.32827109 USDT**
  - Net return: **-96.671729%**
  - Maximum marked drawdown: **-97.009727%**
  - Trades: **1,392**; win rate **24.4253%**; profit factor **0.5407**
  - Funding cash flow: **-0.08024423 USDT**
  - Minimum-order skips: **5,254**
  - Best month: **+5.2170% (2025-05)**; worst month: **-38.3544% (2024-06)**; months at +900% or more: **0**
  - Development period (2024-2025): 1,204 closed trades.
  - 2026 OOS: 188 trades; start equity **6.34665933**, end equity **3.32827109**, net return **-47.558693%**, OOS max DD **-48.1840%**.
- Monthly returns: 2024-01 -31.3937%, 2024-02 -14.4682%, 2024-03 -20.8691%, 2024-04 -6.6043%, 2024-05 -31.1611%, 2024-06 -38.3544%, 2024-07 -27.2306%, 2024-08 -6.3373%, 2024-09 -16.6277%, 2024-10 -5.9414%, 2024-11 -4.6203%, 2024-12 -2.6334%; 2025-01 -2.3372%, 2025-02 -2.2921%, 2025-03 -3.5779%, 2025-04 -6.5589%, 2025-05 +5.2170%, 2025-06 -8.8887%, 2025-07 -3.6959%, 2025-08 -0.8786%, 2025-09 -1.1419%, 2025-10 -0.1011%, 2025-11 -2.1122%, 2025-12 -8.6520%; 2026-01 -7.7789%, 2026-02 -2.7624%, 2026-03 -10.7099%, 2026-04 -13.9308%, 2026-05 -6.0268%, 2026-06 -1.5207%, 2026-07 -9.4984%, 2026-08 -8.6518%, 2026-09 0.0000%, 2026-10 -0.5390%.
- Rejection reason: strongly negative expectancy (PF below 1), severe capital loss, severe drawdown, and poor 2026 OOS. Do not promote, optimize, or deploy this v1. Increasing leverage is not justified.
- Additional interpretation: 5,254 entries were skipped by minimum-order checks; the small account and conservative 1% risk budget often could not meet minimum notional/quantity constraints. This is a meaningful execution constraint, not an edge.
- Model limitations remain: 5m OHLC intrabar order ambiguity, approximate stop fill/slippage, no exact liquidation engine, historical lot-step proxy and approximate historical minimum-notional schedule. No live deployment.
- This completed run supersedes earlier log statements that the corrected replay was still pending. The earlier HTTP 451 blocker was resolved by using Binance Vision monthly funding archives and removing the REST exchangeInfo dependency. A pull_request/workflow_dispatch trigger was added in the isolated research workflow; PR #2 was merged. No MEAFLOW72, MEAFLOW-52, or Fixed13 main/archive branch was changed.
