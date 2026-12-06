# PUMP52 — Rose (@rose) Telegram methodology audit (2026-12-06)

Branch: `research/pump14-microstructure-sample`  
Status: **PUBLIC-SOURCE REVIEW / HYPOTHESIS CANDIDATE / NO DATA TEST**

## Identity match
The supplied screenshot shows “Rose 🌹” and 84.5K subscribers. The public channel `t.me/rose` is an exact match at 84,516 subscribers on 2026-12-06 according to TeleAdda. Its description links the Rose Street Trading Collection and says it shares technical analysis, sentiment/psychology, risk/opportunity and market research. The Telegram bio warns about impersonators. Treat `@rose` as the likely intended account, not every similarly named “Rose Premium/Signals” channel.

Sources:
- https://www.teleadda.com/channel/rose
- https://t.me/s/rose
- https://t.me/RoseStreetTradingCollection

## Publicly observable methodology
Examples from the main channel's publicly indexed posts:
1. **Multi-timeframe accumulation and breakout/retest**
   - “4hourly: steady accumulation around EMA25; Daily: Breakout daily resistance” (#AVAAI).
   - “Broke out accumulation; Retested daily” (#TUT / #ARIA).
   - “#MUBARAK broke out EMA200/MA200; broke out the mainline resistance.”
   - A public post explicitly distinguishes breakout outcomes: break-and-run, break-and-retest (demand confirmation), break-and-stall, and break-and-fail.
2. **Long-duration base / compression**
   - Examples mention 50+ days in a range, 500-day and 600-day accumulation, long-lasting accumulation, U-shaped base and ascending triangle at the bottom.
3. **Derivatives positioning / crowding**
   - Posts refer to price vs open-interest direction (price grinding down while OI rises; price down/OI up described as difficult for bulls), Bitfinex long positioning decreasing, and maximum negative funding near an ATH zone.
   - Another indexed post uses negative funding + rising OI + rising price with main trend still up.
4. **Relative strength and market rotation**
   - The channel compares mid/large-cap altcoin performance against BTC over multi-month windows, asks which assets may outperform BTC in the next leg, and discusses sector/narrative rotation.
5. **Market structure / regime**
   - Macro bull-phase change after a prior high breaks; references S2 phase, Wave-5 and distribution/S3 language.
6. **Market capitalization / narrative context**
   - Examples use market cap as a cheapness/context filter and compare candidates within a narrative or predecessor/leader cohort.

Sources:
- https://t.me/s/rose?after=14842
- https://t.me/s/rose?before=16387
- https://t.me/s/rose?before=15715
- https://t.me/s/rose?q=%23TAO
- https://t.me/s/rose?q=%23FUN
- https://t.me/s/rose

These are observed public examples, not a complete indicator specification. The main channel mostly posts chart/image-based discretionary analysis; it does not publish a fully specified, timestamped entry/exit/stop rule or a verified full trade ledger. A third-party review of a separate 276-post sample also notes that many calls lack entry/target/stop and that losing calls are not systematically revisited; treat that as a reviewer assessment, not an independently verified performance audit:
- https://cryptoflash.ink/blog/rose-crypto-review/

## Comparison with existing PUMP experiments
- Exact master-log scan: no previous PUMP experiment named EMA25, EMA200 or MA200; no recorded standalone multi-timeframe EMA25 + daily resistance-break/retest rule. The explicit word “retest” appears only in an unrelated prior PUMP28 flow-filter result. Thus this precise price-structure rule is not recorded as tested.
- Existing PUMP10/PUMP12/PUMP13 explored drawdown + volume/recovery and momentum rules. PUMP32/PUMP34/PUMP35 tested price momentum, recovery/range, and BTC-relative excess return. These overlap with some broad concepts (momentum, recovery, relative strength) but are not the same as a multi-timeframe base-break-retest structure.
- PUMP-09 previously registered OI/funding as candidate feature families, but implementation was blocked: historical Binance metrics schema/units/timestamp semantics and first-publication point-in-time availability were unresolved. Historical REST OI is only one month. Do not reuse OI/funding as if validated or simply backfill current definitions into old history.
- Long-duration base length (50/500/600 days), EMA25/EMA200, breakout/retest, and leader-vs-peer relative strength have not been tested as this combined rule in the PUMP log.

## Candidate for a controlled test (not yet run)
**Rose-style multi-timeframe base-break-retest candidate**:
- Daily trend regime: daily close above EMA25; secondary fixed variant EMA200/MA200 breakout (keep variants separate, do not tune).
- 4h structure: stable base/consolidation around EMA25, measured using range compression and distance to EMA25.
- Base age: report 30–60d and 180–600d cohorts separately; do not select a single “best” duration after seeing outcomes.
- Trigger: completed daily close above a resistance level derived only from prior bars, followed by a completed retest that holds that level; break-and-run vs break-and-retest kept as separate entry variants.
- Context: BTC-relative 30d/90d excess return and peer/narrative cohort rank, with market-cap/liquidity strata to control small-cap illiquidity.
- Primary target remains +20% future max high within 48h from the actionable retest close; report +10/+30 descriptively. Measure recall, FPR, precision, false alerts/coin-day, median lead time, return distribution after signal, and cohort stability.
- This is a candidate design only. Do not import discretionary labels like “S2/S3”, “wave 5” or “cheap market cap” without objective, point-in-time definitions.

## Data / validation gates
- First inventory existing PUMP10/PUMP12 hourly candle panel and determine if it has sufficient history for 30–600 day base construction. The known panel covers only four symbols and is an exploratory dataset; do not imply broad universe coverage.
- PUMP24–PUMP27 24-event/120-control sample has already been reused by PUMP32/PUMP35/PUMP49/PUMP51; it is development data only, not untouched OOS. If used, label result exploratory and avoid threshold search.
- Do not fetch OI/funding history until the PUMP09 schema and point-in-time publication issues are resolved.
- No new market data downloaded, no feature/model test run, no holdout opened, no live alert/order/scanner change.

## Decision
**PUMP52 = DISTINCT PRICE-STRUCTURE HYPOTHESIS / NOT TESTED / INVENTORY FIRST.** It is the most directly testable part of Rose's public method from existing OHLCV without requiring the currently blocked OI/funding series. It is not yet shown to outperform PUMP32. MEAFLOW72/default branch unchanged.
