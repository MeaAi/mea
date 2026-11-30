# EXP-091 — 90-day crypto-only 13/30/50 Binance USD-M universe replay

## Research question
Does broadening the MEAFLOW72 3x SL60 + TP10 trading universe from the fixed 13-symbol universe to the top 13, 30, or 50 crypto USD-M perpetuals by pre-period liquidity improve BOTH net return and hourly adverse-mark maximum drawdown?

## Protected versions
- Parent research lineage: EXP-090.
- MEAFLOW72 main and archived MEAFLOW-52 must remain unchanged.
- All code and results are isolated on `research/exp091-90d-30-50-crypto-universe`.

## Frozen test design
- Test period: 2026-08-03 00:00 UTC through 2026-11-01 00:00 UTC exclusive (90 calendar days).
- Liquidity lookback: 2026-07-04 through 2026-08-03 exclusive (30 complete daily bars; no test-period data used for universe ranking).
- Initial equity: 100 USDT.
- Leverage: 3x.
- Stop loss: 60% ROE of initial position margin.
- Take profit: 10% ROE of initial position margin.
- Commission: 5 bp one-way; slippage: 2 bp one-way.
- Regime policy: bull = both long and short; bear = short only; sideways = hold existing positions with no additions; unknown = flat.
- Regime: BTC trailing 30-day mark-price return > +5% bull, < -5% bear, otherwise sideways.
- Exactly 2 long and 2 short positions when the active regime permits both sides; 2 shorts in short-only regime. Position count is held constant across universe sizes. Total gross exposure remains governed by the existing simulator.
- Compare four universes: original fixed MEAFLOW72 13-symbol set; top 13; top 30; top 50 by median daily quote-asset volume during the 30-day pre-period lookback. Top-N universes are nested (top 13 ⊂ top 30 ⊂ top 50).
- Common downloaded data is used for all portfolio runs so the event timeline and data universe are matched.
- Require 30/30 pre-period daily volume bars; at least 99% of expected hourly mark-price bars; at least 99% of inferred expected funding events; no funding gap greater than 2.01x the inferred normal interval. Fixed 13 control must also pass.
- Crypto classification (corrected revision): Binance USD-M archive symbols must match an active CoinGecko coin symbol after normalizing Binance multiplier contracts; stablecoins and explicit non-crypto tickers are excluded. In addition, any symbol colliding with a current Nasdaq-listed or other US-exchange-listed equity/ETF ticker is conservatively excluded using NasdaqTrader public nasdaqlisted.txt and otherlisted.txt directories. If either directory is unavailable or malformed, the run aborts (fail closed). CoinGecko/NasdaqTrader are current classification snapshots, not authoritative historical Binance contract metadata.
- If fewer than 50 top-ranked symbols pass coverage, abort. Do not relax thresholds or silently reduce universe size.

## Acceptance
A candidate passes only if its net return is higher AND its hourly adverse-mark maximum drawdown is less negative than the fixed 13-symbol control. A return-only or drawdown-only improvement is rejected. No result is promoted on this 90-day in-sample window; any passing candidate requires chronological out-of-sample validation and accounting audit.

## Known limitations
- CoinGecko's active list is current, not a historical snapshot; a crypto asset removed after the test period could be omitted.
- Binance Vision archive/funding/mark presence supports that historical USD-M data existed but does not reconstruct official historical contract status or delisting timestamps.
- Hourly OHLC cannot resolve intrahour order or exact liquidation fills; static 0.5% maintenance margin and 1% liquidation fee are simplified proxies, not Binance's exact symbol-specific cross-margin engine.
- The 90-day period is an in-sample screening test, not proof of future performance or live safety.

## Status at registration
- Implementation and workflow added to isolated branch.
- Performance run not yet verified; no PnL figures exist at registration.
