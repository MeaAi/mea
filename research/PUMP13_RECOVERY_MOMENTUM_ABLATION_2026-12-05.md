# PUMP-13 Recovery-Momentum Ablation — 2026-12-05

## Status
Exploratory research only. No live alerts/orders. PUMP-12 frozen rules and its prospective shadow workflow were not modified. Work is isolated on `research/pump13-recovery-momentum`.

## Question
Can a recovery/momentum confirmation reduce false alerts from PUMP-12's `decline15_volume_p95` rule while preserving useful +20% moves?

## Research findings
- The Doge of Wall Street (ACM 2023) reports a market-only detector based on abnormal growth in market-buy orders. Its reported 25-second detection is **after the pump begins**, not a reliable pre-pump forecast; the paper reports high precision/recall on its verified manipulation dataset. [Paper](https://doi.org/10.1145/3561300)
- Fantazzini & Xiao (Econometrics, 2023) study 351 scheduled Telegram pump signals and report a random-forest approach using 30-second chunks and 1-hour rolling features, with detection up to 60 minutes before public announcement. This is a scheduled-announcement task, not the same as forecasting organic market pumps. [Paper](https://doi.org/10.3390/econometrics11030022)
- Hu et al. (SIGMOD 2023) use 709 Telegram-organized events and sequence history of pump channels to predict targets before scheduled announcements. This requires social/channel history unavailable in the current PUMP-10 panel. [Paper and public dataset/code](https://github.com/Bayi-Hu/Pump-and-Dump-Detection-on-Cryptocurrency)
- A 2025 Journal of Financial and Quantitative Analysis study documents pre-event run-ups, abrupt price/volume/volatility increases, and quick reversals. This supports treating downside and reversal risk as part of the label, not counting every +20% high as a successful signal. [Paper](https://doi.org/10.1017/S0022109025000201)
- A 2026 Journal of Financial Markets study finds order flow predictive for cross-sectional crypto returns, especially with nonlinear models, but its daily/weekly cross-asset task is not a direct pump detector. [Paper](https://doi.org/10.1016/j.finmar.2026.101047)

## Data and protocol
- Reused existing GitHub Actions artifact `15884941676` (`pump10-continuous-panel-qa-baseline`, 9,903,208 bytes compressed); no market data was downloaded again.
- Hourly feature panel: 63,310 rows, four symbols (FUSDT, ZEREBROUSDT, PORTALUSDT, LPTUSDT), 2025-01-01 through 2026-12-04. FUSDT coverage starts 2025-06-18.
- Train threshold window: 2025-01-01 through 2025-09-30. Validation: 2025-10-03 through 2025-12-31 (48-hour purge). Holdout: 2026-01-01 through 2026-12-04.
- Candidate frozen from training only: PUMP-12 Rule 1 (`drawdown_7d <= -15%` AND `qv_6h >= prior qv_6h P95`) AND `ret_7d >= 2025-training 90th percentile`. Threshold = **+17.6444%**.
- Alert cooldown 24h per symbol. Entry at signal-hour close. Trade simulation: +20% TP, -10% SL, maximum 48 hourly bars; if TP and SL both touch in the same hourly candle, conservatively count SL first. One open position per symbol; signals during an open trade are skipped. No funding, spread, slippage, or actual fee tier is modeled.
- Risk-aware success label: +20% barrier reached before -10% barrier within 48h. A high that eventually reaches +20% after an earlier -10% stop is **not** a successful trade.

## 2026 chronological holdout results

| Metric | PUMP-12 Rule 1 | PUMP-12 Rule 2 | Candidate q90 |
|---|---:|---:|---:|
| Alerts after cooldown | 65 | 38 | 26 |
| Future high ever reaches +20% | 17 | 10 | 15 |
| +20% before -10% | 13 | 9 | 11 |
| Risk-aware success / alert | 20.0% | 23.7% | **42.3%** |
| Positive episodes matched | 17/147 | 10/147 | 10/147 |
| Matched-alert precision | 26.2% | 26.3% | **38.5%** |
| Episode recall | 11.6% | 6.8% | 6.8% |
| Median lead to episode onset | 20h | 29h | 19h |

### Non-overlapping +20% / -10% trade replay

| Metric | Rule 1 | Rule 2 | Candidate q90 |
|---|---:|---:|---:|
| Trades | 61 | 36 | 26 |
| TP exits | 13 | 9 | 11 |
| SL exits | 21 | 10 | 14 |
| 48h time exits | 27 | 17 | 1 |
| Mean gross return/trade | +1.19% | +2.08% | **+3.17%** |
| Median gross return/trade | +0.05% | -0.15% | -10.00% |
| Gross profit factor | 1.30 | **1.60** | 1.59 |
| Mean return after illustrative 0.20% round-trip cost | +0.99% | +1.88% | **+2.97%** |
| Profit factor after illustrative 0.20% cost | 1.24 | 1.53 | 1.54 |

The 0.20% round-trip cost is a sensitivity assumption, not a claim about the user's actual fee tier. Slippage and funding are still excluded.

### Concentration warning
Candidate trades by symbol:
- FUSDT: 2 trades, 1 TP / 1 SL, mean +5.0%.
- PORTALUSDT: 13 trades, 4 TP / 9 SL, mean -0.77%.
- ZEREBROUSDT: 11 trades, 6 TP / 4 SL / 1 time exit, mean +7.48%.
- LPTUSDT: no candidate trades.

Almost all aggregate profit came from ZEREBROUSDT; PORTALUSDT was negative. This is not yet cross-coin robust.

## 2025 validation
Only 7 candidate trades: 5 TP and 2 SL (71.4% TP-first). The sample is too small to establish reliability. Rule 1 had 19 trades (5 TP, 10 SL, 4 time exits); Rule 2 had 12 trades (4 TP, 3 SL, 5 time exits). The attractive candidate validation result must not be treated as strong evidence.

## Other experiments that did not qualify
- One-hour taker-buy imbalance and six-hour buyer imbalance were tested as extra filters. They did not produce stable holdout improvement; strict buyer-imbalance thresholds sharply reduced signal count and did not improve the risk-aware result consistently.
- An ExtraTrees classifier trained on early 2025 and evaluated on late-2025/2026 was also tested. Its higher-score alerts could raise label precision, but the signals had materially worse 48h adverse movement and negative median 48h close return. It was not promoted.
- In that model, 6h buyer imbalance and 1h taker-buy ratio had very low feature importance (about 1.3% and 0.5%); 30d drawdown and 24h realized volatility dominated. This is exploratory feature importance, not causal evidence.

## Decision
**Do not promote candidate q90 to live or replace PUMP-12.** It is worth retaining as a research candidate because it cuts alert count from 38 (Rule 2) to 26 and improves matched-alert precision from 26.3% to 38.5%, with the same 10 matched episodes. Its trade replay has a slightly higher mean return than Rule 2, but profit factor is effectively unchanged and gains are concentrated in one coin. It also gives a shorter median lead (19h vs 29h), so it is a later confirmation rather than a strong early-accumulation detector.

## Next required experiment
The current panel is hourly OHLCV. It cannot validate the literature's strongest market-buy burst / order-book depletion signals, which require trade-level or L2 order-book data. Next, build a small, targeted 1-minute/aggTrade and shallow-L2 shadow sample around the existing four coins, with event and matched-control windows, then test buyer-initiated volume acceleration, multi-level order-flow imbalance, depth depletion, spread expansion, and price impact per unit aggressive buy volume. Keep the sample small and preserve the frozen PUMP-12 prospective test unchanged.

## Reproduction
Run:
```bash
python research/pump13_recovery_momentum_ablation.py --features pump10_hourly_features.csv --output pump13_results.json
```


## Data-source feasibility for the next microstructure test
Binance's official public-data archive provides daily/monthly Spot and USD-M Futures `aggTrades` files, and kline intervals down to 1 minute; files include checksums. This supports a low-cost, targeted historical aggressive-trade-flow sample without downloading the full market. Binance's public WebSocket also exposes 100ms diff-depth updates and 1-second top-5/10/20 partial-book streams. The official archive README documents aggTrades and klines, while depth is documented as a live WebSocket stream; I did not find historical L2 depth files in that archive listing. Therefore: use archived aggTrades for historical event/control windows, and collect shallow-L2 prospectively in shadow mode. [Binance public data](https://github.com/binance/binance-public-data/blob/master/README.md) · [Binance depth streams](https://github.com/binance/binance-spot-api-docs/blob/master/web-socket-streams.md)
