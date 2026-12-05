# PUMP-14 Microstructure Pilot — 2026-12-05

## Status
Protocol/episode selection only. **No aggTrades/L2 microstructure result has been measured yet.** No new market-data archives were downloaded in this step. PUMP-12 prospective shadow remains frozen and separate.

## Objective
Test whether aggressive buyer flow, trade-size concentration, spread/depth changes and short-horizon price impact appear **before** the first +20% move, rather than merely detecting a pump after it starts.

## Episode candidates selected from the existing hourly panel
These are candidate windows from the existing label panel, not verified manipulation events:
- FUSDT: 2026-09-09 (large contiguous 48h positive-label run).
- ZEREBROUSDT: 2026-10-12 (large contiguous 48h positive-label run).
- PORTALUSDT: 2026-11-25 (large contiguous 48h positive-label run).
- Common recent cross-symbol episode: 2026-12-02 to 2026-12-04 (positive-label run for FUSDT, LPTUSDT, PORTALUSDT; ZEREBROUSDT also has nearby event episodes).
The panel labels future +20% within 48h and are overlapping hourly labels; their contiguous runs must be collapsed before sampling to avoid counting each hour as an independent event.

## Pilot sampling design
1. Event windows: for each candidate, collect 72h before candidate onset through 24h after (4 days per symbol/date; actual days deduplicated).
2. Controls: choose 1-2 non-event windows for the same symbol, matched on prior 7d drawdown, 30d drawdown, 24h realized volatility and quote-volume percentile; controls must not have a +20% future-high label in the following 48h.
3. First source: Binance USD-M Futures daily aggTrades; sample only selected coin-days. Validate archive checksum and timestamp coverage.
4. Initial feature set: 1m/5m aggressive-buy quote volume, buy/sell quote imbalance, count and concentration of large trades, trade arrival-rate acceleration, short-window return/price impact and realized volatility. Derive buyer side from aggTrade maker flag correctly (buyer-is-maker means aggressor is sell).
5. L2 is a separate prospective phase: capture 100ms diff-depth + snapshot synchronization; historical public archive is not assumed to exist. Do not infer order-book depletion from aggTrades.

## Test rules / leakage prevention
- Use only information timestamped at or before the candidate signal time.
- Report lead time relative to a price-defined pump onset; do not use the beginning of a future-label run as the event onset.
- Use event-level and symbol-level grouped evaluation; never random-split adjacent minutes from the same episode.
- Include false-positive controls and per-symbol results. A signal is useful only if it increases event recall/precision at an earlier lead, without being driven by one coin.
- No parameter search on the final test windows. The pilot is for data/feature feasibility and directional diagnosis, not strategy promotion.
- No live orders or user-facing live alerts.

## Download gate
Before fetching any archive, issue HEAD requests for the exact coin-day files and record Content-Length. Download only after calculating the combined compressed size; hard pilot cap **50 MB**. If a HEAD request does not return a reliable length, skip that archive until a measured small sample establishes size. Keep raw archives and SHA256 manifest; do not delete raw data.

## Current conclusion
Hourly results identify where to look, but they cannot establish whether order-flow/depth changes lead price. PUMP-14 is pending data acquisition and must not be reported as a completed microstructure test.
