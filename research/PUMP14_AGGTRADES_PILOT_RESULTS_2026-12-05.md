# PUMP-14 aggTrades pilot — download, feature extraction and preliminary findings (2026-12-05)

## Status and scope

The bounded data acquisition and feature pipeline **completed successfully** in GitHub Actions run [47536155790](https://github.com/MeaAi/mea/actions/runs/47536155790). The earlier run failures were fixed: (1) the manifest was not available on the runner, so the audited 24-row manifest was embedded in the workflow; (2) Binance aggTrades CSV includes a header row, so parsing now consumes the header instead of treating `transact_time` as data.

- 24 exact daily USD-M Futures aggTrades archives downloaded.
- Compressed size: **12,180,431 bytes (12.18 MB / 11.62 MiB)**; each archive matched the HEAD Content-Length.
- SHA-256 generated for every archive; raw ZIPs retained in Actions artifact **90 days** and downloaded to the current working file area.
- 1-minute and 5-minute feature CSVs, daily summary, anchor-distance context and checksum manifest generated.
- Workflow artifact: `pump14-raw-aggtrades-and-features`, ID `15939447791`.
- Branch: `research/pump14-microstructure-sample`. Main branch, PUMP-12 frozen shadow, and MEAFLOW72 unchanged.

## Feature definitions

Binance aggTrade `is_buyer_maker=true` means the buyer was passive; therefore the aggressor was a **seller**. Aggressive-buy quote volume is assigned when buyer-is-maker is false. Per 1m and 5m bars, the pipeline calculates aggressive buy/sell quote volume, total quote volume, trade count, buy imbalance, top-1%-by-quote trade share proxy, close/high/low and close-to-close return. Daily summary also records UTC coverage and SHA-256.

## Preliminary event-window inspection

The previously selected dates are **label-derived sample anchors**, not verified pump events or price-defined onsets. We compared the 24 hours before each anchor UTC day with the anchor day itself, and inspected the final 6 hours before the anchor. These are descriptive comparisons only, not a trained/tested predictive signal.

| Symbol / anchor | Quote volume pre-24h | Quote volume anchor day | Anchor/pre ratio | Buy imbalance pre-24h | Buy imbalance pre-6h | Buy imbalance anchor day | Anchor-day return* |
|---|---:|---:|---:|---:|---:|---:|---:|
| FUSDT / Sep 9 | 1.47M | 2.54M | 1.73x | +1.90% | +3.93% | -3.79% | -4.45% |
| ZEREBROUSDT / Oct 12 | 0.53M | 2.30M | 4.36x | -5.38% | -13.19% | -1.78% | -2.64% |
| PORTALUSDT / Nov 25 | 1.00M | 2.26M | 2.25x | +3.14% | +1.36% | -3.03% | +6.36% |

*Close-to-close within the respective UTC window, not the pump target return.

### What this supports—and what it does not

1. Quote-volume expansion is visible on the selected anchor days, but it is **not by itself an early-warning feature**; it can rise after activity/price has already accelerated.
2. Aggressive-buy imbalance is not consistently positive ahead of these anchors. The last-6h values vary materially and the anchor-day imbalance is negative for all three. This small descriptive sample does **not** support a universal “large buyers accumulate before pump” rule.
3. In the sampled date span, FUSDT and ZEREBRO did not reach +20% relative to the prior sampled day’s close. PORTAL first crossed +20% versus its prior sampled close on **2026-12-02 02:25 UTC**, not on the Nov 25 anchor. This demonstrates why the anchor date cannot be treated as the actual pump onset.
4. This is not a precision/recall or profitability test. We have not yet constructed properly matched non-event controls, identified a robust onset across all symbols, or evaluated a frozen signal on unseen episodes. No signal is promoted.

## Next research step

Rebuild event/control windows from the existing hourly label panel using **actual price-defined onset** and matched controls, then calculate rolling 1m/5m flow features at multiple lead times (e.g. 1h, 3h, 6h, 12h, 24h). Use grouped episode/symbol evaluation and a strict timestamp cutoff. L2 order-book depletion remains untested; historical aggTrades cannot reconstruct depth. A prospective synchronized depth stream is required.

## Reproducibility

- Workflow: [PUMP14 aggTrades sample workflow](https://github.com/MeaAi/mea/blob/research/pump14-microstructure-sample/.github/workflows/pump14-aggtrades-pilot.yml)
- Run: https://github.com/MeaAi/mea/actions/runs/47536155790
- Artifact ID: `15939447791`
- Artifact retention: 90 days; raw ZIPs and SHA-256 manifest included.
- Analysis files: `daily_summary.csv`, `daily_anchor_context.csv`, 1m/5m per-symbol-day CSVs.

**Decision:** keep PUMP-14 as exploratory. No robust pre-pump signal established; continue with properly matched controls and lead-time testing. No live alerts or orders.
