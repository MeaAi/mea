# PUMP46 — cross-crypto lead–lag spillover hypothesis (2026-12-06)

Branch: `research/pump14-microstructure-sample`
Status: **NEW HYPOTHESIS / PREREGISTERED PLAN ONLY — NOT TESTED**
Scope: research only; no live scanner, alerts, orders, or MEAFLOW72 changes.

## 1. Why this is not a repeat

The master log and relevant scripts were checked before proposing this experiment:
- PUMP35 compares an altcoin's 12h return with BTC's 12h return at the same decision time.
- PUMP36 compares an altcoin's 12h return with the contemporaneous median 12h return of BTC/ETH/BNB/SOL/XRP/DOGE.
- PUMP37 tests futures-vs-spot basis change and was rejected (2/16 event hits; 11/80 control alerts).
- PUMP09 H5 tested within-coin temporal clustering of price jumps, not cross-asset lagged return transmission.
- PUMP14 flow/imbalance tests and PUMP42C aggTrade inter-arrival tests are separate microstructure families.
None of these tests the specific directional question: whether completed returns in a fixed set of leader assets precede and predict a later return or +20%/48h event in a different focal altcoin. PUMP46 must not be described as a proven signal.

## 2. External research rationale

Guo, Sang, Tu & Wang (Journal of Economic Dynamics and Control, 2024) report cross-cryptocurrency return predictability using Binance data. Lagged returns of other coins predict focal-coin returns; adaptive LASSO and PCA results are reported as robust, with stronger effects discussed for lower-attention coins. This is evidence for a distinct mechanism, not evidence that the method predicts organic +20%/48h pump events.
- https://doi.org/10.1016/j.jedc.2024.104863
- https://research-information.bris.ac.uk/en/publications/cross-cryptocurrency-return-predictability/

## 3. Frozen hypothesis

At a focal coin's decision time t, measure whether a fixed leader basket has already moved up while the focal coin has not yet fully responded:
- Leaders: BTCUSDT, ETHUSDT, BNBUSDT (fixed in advance; no data-driven leader selection).
- Bar size: completed 5-minute candles only.
- Primary lead window: 60 minutes ending strictly before t.
- Primary continuous feature: median(leader 60m returns) minus focal-coin 60m return.
- Secondary fixed diagnostics: same spread at 15m and 180m; report separately, no threshold sweep.
- Outcome: existing mechanical label, future maximum high >= +20% within 48h after t, excluding the signal candle.
- Main question: does the lagged leader-minus-focal spread rank event anchors above controls, and does it add information conditional on the frozen PUMP32 development gate?

## 4. Evaluation protocol

- Start with the already frozen PUMP35 anchor table (144 rows: 24 events, 120 controls) strictly as development data; never call it independent OOS.
- Reuse PUMP36's leader price archive where possible; fetch only missing 5m leader bars after a HEAD size audit. No new large download without a size estimate and cap check.
- Align every leader bar to completed UTC close timestamps; enforce a maximum 10-minute staleness bound; missing inputs remain NA.
- Compare AUC and event/control medians for each fixed lead window. Report paired/group slices PUMP24–PUMP27, valid coverage, and missingness.
- Compare the frozen PUMP32 gate alone versus PUMP32 AND positive primary lead–lag spread. Do not optimize a cut-off on these anchors.
- Any promising development result requires a new chronological, symbol/event-purged sample; PUMP32/PUMP33/PUMP34 sealed holdouts remain closed.
- Promotion criteria remain stricter than a positive AUC: adequate independent event/control counts, positive lift in every chronological slice, improved precision at a controlled false-alert/coin-day rate, and no concentration in one leader or focal symbol.

## 5. Explicit stop conditions

Stop without feature scoring if leader archive coverage is incomplete, timestamp alignment is stale, or the data cap is exceeded. Do not silently replace leaders, shorten the horizon, or fill missing values. If the lead–lag feature is not stable across groups, reject it rather than threshold-tune it.

## 6. Current result

**No PUMP46 market feature test has been run yet.** This record only registers a distinct, literature-motivated hypothesis and prevents accidental duplication. No new market data downloaded; no live scanner change; no alert/order; MEAFLOW72 and default branch untouched.
