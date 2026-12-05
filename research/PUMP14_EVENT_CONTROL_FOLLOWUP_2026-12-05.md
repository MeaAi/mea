# PUMP-14 event/control follow-up — correcting event labels and testing the observed PORTAL burst (2026-12-05)

## Why this correction is necessary

The earlier 9.74 report treated three label-derived anchor dates as if they were pump events. A later minute-level audit showed that none of FUSUSDT 2026-09-09, ZEREBROUSDT 2026-10-12, or PORTALUSDT 2026-11-25 crossed +20% relative to the previous 24h close within the sampled 48h. Those anchors were unsuitable for event-level signal scoring. The earlier report's statement that PORTAL first crossed +20% on Dec 2 02:25 UTC was also incorrect and is superseded here.

## Confirmed price-defined move in the available sample

PORTALUSDT on 2026-12-04:
- Reference close at 2026-12-03 23:59 UTC: **0.01068**.
- +20% threshold: **0.012816**.
- First 1-minute high crossing in the available sample: **06:45 UTC**.
- At 06:30 UTC, the preceding 15-minute bar had about **3.70M USDT** quote volume, roughly **39.8x** the trailing 24h 15-minute median, but its aggressive buyer imbalance was **-3.1%** and its 15-minute return was already **+8.8%**. The preceding 1h return was about **+9.5%**.
- At 06:45 UTC, quote volume rose to about **7.52M USDT** in 15 minutes, 15-minute return about **+15.4%**, and 1h return about **+26.5%**. That is a sharp onset/acceleration detector, not a clean pre-move warning.

## Candidate alert checked against the trading target

A simple exploratory 15-minute rule was checked on the available PORTAL data after the rolling baseline had a full 24h history:
`15m quote-volume ratio >= 3`, `15m aggressive-buy imbalance >= +10%`, and `15m return <= +5%` (also checked with `1h return <= +5%`).

- One alert occurred: **2026-12-03 03:00 UTC**.
- It had volume ratio **3.81x**, buyer imbalance **+23.2%**, 15m return **+1.0%**, and 1h return **+1.3%**.
- Maximum subsequent high within 48h was only **+12.3% from the alert close**. It did **not** achieve the +20% trade target.

This is one alert and one missed trading target; it is not evidence of positive expectancy. The Dec 4 high-volume burst would trigger only after price had already moved substantially.

## Expanded historical event/control sample prepared

From the existing hourly panel, selected 8 price-defined +20% crossing episodes (2 per symbol) and 8 same-symbol controls with no +20% future-high label in the next 48h. Controls were selected by within-symbol feature-rank proximity on 7d drawdown, 24h volatility, 6h quote volume and 24h return; some matches remain imperfect, especially extreme events, and will be disclosed rather than hidden.

Events:
- FUSDT: 2026-02-01 09:00, 2026-09-18 16:00 UTC
- LPTUSDT: 2026-04-10 15:00, 2026-10-10 07:00 UTC
- PORTALUSDT: 2026-04-18 06:00, 2026-11-27 10:00 UTC
- ZEREBROUSDT: 2026-04-16 07:00, 2026-10-21 02:00 UTC

The 64 daily archive dates (event/control, -1 to +2 days) are set in the new workflow with a strict HEAD audit and 50 MB cap. The first workflow attempt failed before HEAD requests because pandas was not installed for the audit step; that step was rewritten to use Python's standard library. **The corrected workflow has not yet been executed**: GitHub's connected actions in this session can commit files and read/rerun existing jobs, but do not expose the workflow-dispatch operation, and commits made by the connected app do not trigger a push workflow. No archives for this expanded sample have been downloaded yet.

## Decision so far

- The previously described three anchor windows are not valid pump-event examples.
- The only confirmed +20% move in the currently downloaded minute sample is PORTAL Dec 4; the candidate flow rule did not hit +20% from signal price within 48h.
- High quote volume and aggressive buyer imbalance are not consistently aligned before the move; the large burst is mostly an onset/after-momentum signal.
- No improved, validated early-warning signal has been established. Continue with the 8-event/8-control test when the corrected workflow can be dispatched, then report all event/control pairs, lead-time hit rates, false alerts and per-symbol results. Do not tune solely to the PORTAL case.

## Reproducibility

- Current analysis source: local calculation from artifact `pump14-raw-aggtrades-and-features` (Actions artifact ID `15939447791`) and existing hourly panel artifact `15884941676`.
- Expanded workflow: [PUMP14 event/control workflow](https://github.com/MeaAi/mea/blob/research/pump14-microstructure-sample/.github/workflows/pump14-event-control.yml)
- Latest corrected workflow commit: `b946e98b7b0f632d03ce037bafa574cf49a7f502`.
- No live alerts or orders; PUMP-12 and MEAFLOW72 remain untouched.


## Same-millisecond trade-burst (“rush order”) proxy

I reopened the nested raw aggTrades for PORTALUSDT Dec 2–4 and Nov 25. Binance aggTrades do not expose the original order ID; therefore, same-millisecond/same-aggressor clusters are only a **rush-trade proxy**, not verified individual orders.

For the 1h immediately before the Dec 4 06:45 +20% crossing:
- Total quote volume: **3.571M USDT**.
- Overall aggressive-buy imbalance: **-3.3%**.
- Quote volume in same-ms clusters containing at least two aggTrade rows: aggressive buys **0.850M**, aggressive sells **0.645M**; rush-proxy imbalance **+13.7%**.

Matched clock-time control windows:
| Date / window ending 06:45 UTC | Total quote volume (1h) | Overall buy imbalance | Rush-buy quote | Rush-sell quote | Rush imbalance |
|---|---:|---:|---:|---:|---:|
| Nov 25 (non-event control) | 0.136M | -0.7% | 0.016M | 0.009M | +29.0% |
| Dec 2 | 0.594M | -4.4% | 0.073M | 0.114M | -21.9% |
| Dec 3 | 0.454M | -6.6% | 0.027M | 0.099M | -57.1% |
| Dec 4 event | 3.571M | -3.3% | 0.850M | 0.645M | +13.7% |

The rush proxy is directionally positive before the Dec 4 move, but the Nov 25 non-event control is even more positive (+29%), so **positive rush imbalance alone creates a false positive**. Dec 2 also has far greater total 6h volume than the event pre-window, without a +20% trade target within the next 48h from the corresponding signal close. The event’s rush-volume scale is largely associated with the price/volume acceleration already underway.

## Updated interpretation

The best feature in this one event is not a standalone buy imbalance; it is the **joint state** of very abnormal quote-volume acceleration, burst concentration and positive short-horizon price momentum. But the sample shows that volume bursts and rush-buy clusters can occur without a profitable +20% entry, and by the time the Dec 4 burst becomes extreme the price has already advanced. This is still an onset detector candidate, not an early accumulation signal. Keep it exploratory until the 8-event/8-control dataset is run.
