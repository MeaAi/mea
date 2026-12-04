# PUMP-11 independent Telegram-announcement event benchmark — Stage 0 plan (2026-12-04)

## Why this is separate
PUMP-10 used future-price labels and continuous Binance Futures data. PUMP-11 uses independently recorded public Telegram pump-announcement timestamps as an event reference, to test whether pre-event market conditions contain an early-warning pattern. It is not a natural-pump dataset: these are organized pump-and-dump announcements and should be analyzed as a distinct event class.

## Source audit
Public dataset: SystemsLab-Sapienza/pump-and-dump-dataset, `pump_telegram.csv`, associated with the ICCCN 2020 paper “Pump and Dumps in the Bitcoin Era: Real Time Detection of Cryptocurrency Market Manipulations”.
Repository README documents symbol, group, UTC date/hour and exchange. It also notes some actual price pumps started before or after the announced time; labeled start was manually shifted up to 120 seconds earlier in its original work.

CSV audit performed from the published file:
- 1,110 rows; 372 symbols; date range 2017-07-05 through 2021-01-18.
- 520 Binance rows; 338 unique symbol + date + hour + exchange anchors after collapsing repeated group announcements; 182 group-level duplicate rows.
- 85 unique symbols and 37 unique symbol-month partitions among Binance anchors.
- These counts differ from some paper summaries (which describe 902 unique operations); preserve raw rows and report deduplication rule explicitly. This mismatch is a QA item, not something to silently reconcile.

## Stage 0 scope
- HEAD-only audit of Binance Vision Spot monthly 1m kline ZIPs for the 37 unique Binance symbol-month partitions.
- Pair format: historical symbol + BTC (e.g., SYMBOLBTC), because the source dataset states all listed Binance targets are BTC pairs.
- For each partition, check archive and CHECKSUM HTTP status, Content-Length, Last-Modified/ETag if present.
- Download no market ZIP bodies. Do not fetch all trades or minute data at this stage.
- Keep raw source CSV only as an external public source; no copy of market data is committed.

## If Stage 0 passes
1. Report exact available/missing partitions and byte total.
2. Only after a separate approval, download available monthly 1m klines, verify checksum, and extract only fixed pre-event windows (24h/48h) plus an explicitly matched control window.
3. The announcement time is the primary event anchor; also run sensitivity at -2 minutes due to source's documented timing discrepancy.
4. Predictors must end strictly before the announcement time (with a pre-registered embargo), and the event window itself is excluded from predictors.
5. Use chronological split by event date, group/coin deduplication, and no random row split. Repeated targets and group announcements must not leak across train/test.
6. This benchmark can test scheduled/coordinated pump announcements only. It cannot establish broad natural-pump detection, and event-only windows cannot estimate false alerts per coin-day.

## Stage 0 decision gate
- PASS means archive availability and byte estimate only.
- Missing archive means exclude that event window; never impute or substitute another symbol after viewing outcome.
- If monthly archive size is too large, stop and redesign window extraction before downloading.
- No live trading, threshold tuning, or signal promotion in this stage.
- MEAFLOW72 remains untouched; existing artifacts are not deleted.
