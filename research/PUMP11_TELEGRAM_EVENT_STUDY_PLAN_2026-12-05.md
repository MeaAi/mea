# PUMP-11 Pre-registered Descriptive Event-Window Study Plan — 2026-12-05

## Objective

Describe market activity before and after independently sourced Binance Telegram pump announcements. This is not a natural-pump detector validation and is not a live signal test.

## Frozen sample

- Source: SystemsLab-Sapienza `pump_telegram.csv`.
- Include exchange=Binance only.
- Deduplicate exact symbol/date/hour/exchange rows; retain group as metadata.
- Expected 338 anchors, 318 unique symbol-event dates.
- Use only the verified daily artifact from workflow run 47433843838.
- Exclude any anchor whose fixed event-2/event-1/event/event+1 daily archive window is incomplete. The known YOYOW gaps imply five excluded anchors; no imputation or replacement.
- Expected complete sample: 333 anchors / 314 symbol-event dates.

## Time semantics and leakage control

- Interpret source date/hour as UTC.
- Pre-announcement feature windows are half-open intervals [event_time - horizon, event_time), so the announcement minute and all later data are excluded.
- Horizons: 6h, 12h, 24h, 48h.
- Post-announcement outcomes are diagnostics only, over [event_time, event_time + 1h/6h/24h); they must never be used as signal inputs.
- Absent minute bars remain absent. They are not zero-price candles and are not forward-filled. Summed volume/trade counts naturally include only reported trades.
- Nearby announcements from the same symbol are not independent observations. This first pass is descriptive only and performs no train/test split or inferential claim.

## Frozen features

For each pre-event horizon: observed kline count, quote volume, trade count, taker-buy quote-volume share, first-open to last-close return, high/low range, realized volatility using only consecutive observed one-minute close pairs, and maximum observed timestamp gap.

Adjacent-window activity acceleration:
- last 6h / preceding 6h (6–12h before event)
- last 12h / preceding 12h (12–24h before event)
- last 24h / preceding 24h (24–48h before event)

Post-event diagnostics: 1h/6h/24h observed bar count, close return from last pre-event close, and maximum high return from that base.

## Prohibited in this pass

- No threshold selection, model fitting, feature selection, or optimization.
- No claim of precision, recall, PR-AUC, false alerts per coin-day, or actionable lead time.
- No use of post-announcement data in pre-event features.
- No filling missing archives, bars, or events.
- No assumption that Telegram announcement time equals actual market pump onset.

## Interpretation gate

This output is an exploratory event-window description. A separate non-event control-window sample is required to estimate false alerts and compare event vs non-event behavior. Any later model must be preregistered, split chronologically with same-symbol event clusters kept together, and evaluated on untouched out-of-sample periods.
