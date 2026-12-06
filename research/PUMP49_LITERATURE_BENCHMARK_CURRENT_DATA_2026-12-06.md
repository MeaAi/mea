# PUMP49 — literature benchmark mapped to current PUMP data (2026-12-06)

Branch: `research/pump14-microstructure-sample`
Status: **LITERATURE BENCHMARK / NO NEW PERFORMANCE TEST**

## 1. Relevant published configurations

### Fantazzini & Xiao (Econometrics, 2023)
- 351 Binance pump signals, 2021–2022; Pumpolymp labels + CCXT trade history.
- Best reported approach: original imbalanced dataset, Random Forest, 30-second chunks, 60-minute rolling feature window, pump labels expanded to cover 60 minutes before public announcement.
- RF: 200 trees, max depth 5. Also tested Logistic Regression and AdaBoost (10 weak learners).
- Features: rush-order volume mean/std, trade-count std, trade-volume mean/std, closing-price mean/std, cyclical hour/minute. Rush orders inferred by grouping trades filled at identical millisecond timestamps.
- Used 3-sigma rule to flag unusual volume in exploratory event analysis; nearly 50% of studied P&D events had significant abnormal volume within 1h before announcement.
- Probability thresholds: 50%, 0.18% (prevalence when labeling 1–2 min before), 2.6% (prevalence when expanding label to 60 min). Threshold near observed prevalence improved sensitivity; synthetic balancing often did not improve threshold-independent metrics and sometimes worsened them.
- 5-fold CV, reported ROC AUC, H-measure, accuracy, sensitivity, specificity. Accuracy alone is misleading with severe imbalance.
- Authors tested up to 24h pre-announcement but found worse results than 60m.
- Sources: https://www.mdpi.com/2225-1146/11/3/22

### La Morgia et al. (2021 / 2023)
- Binance transaction-level P&D research.
- Best F1 configuration reported: 25-second chunks, 7-hour rolling window; F1 94.5%, precision 98.2%, recall 91.2% in their own verified P&D dataset.
- Fast configuration: 5-second chunks, 35-minute window (some earlier conference version reports 50m; do not silently merge versions).
- Features include rush-order mean/std, trade count, volume and price mean/std, average chunk max/min price, cyclical time features. RF best F1; AdaBoost offered more stable precision/recall in smaller chunks in follow-on work.
- Repeated alert suppression: 30-minute cooldown.
- Sources: https://doi.org/10.1145/3561300 ; https://arxiv.org/abs/2105.00733

### Maître, Pugachyov & Weigert (JBF 2025)
- Twitter ticker attention, 2018–2022.
- Abnormal attention = log current-day ticker-post count minus log trailing 30-day mean; investor ticker posts had contemporaneous and 1-day-ahead return association; official-channel posts did not show same return predictability.
- This is daily return cross-section, not an hourly +20%/48h pump classifier.
- Sources: https://doi.org/10.1016/j.jbankfin.2025.107518 ; https://www.cfr-cologne.de/download/workingpaper/cfr-25-02.pdf

### Ardia & Bluteau (IRFA 2024)
- 1,160 organized P&D events, 322 classified successful; 1-minute price/volume/tweet series from 2 days before to 12h after scheduled time.
- Success label: event 5-minute volume among top 3 of the 2-day event window.
- Abnormal tweet = (tweet count - training-window mean) / training-window standard deviation; abnormal return = observed 1m log return minus training-window expected return.
- Pre-event cumulative abnormal tweets positively associated with pre-event CAR; +1 SD corresponded to +0.778% contemporaneous CAR.
- Sources: https://doi.org/10.1016/j.irfa.2024.103479

## 2. Mapping to our current PUMP data

Our development set is a matched event/control sample (24 events, 120 controls; 16.7% event share), not a natural live stream. The 16.7% sample share is design-induced and must NOT be used as the live probability threshold. Likewise, published prevalence thresholds 0.18% and 2.6% are specific to Fantazzini & Xiao's Telegram announcement labels and their data generation process; they cannot be copied into our +20%/48h target.

- Our 1-minute candles cannot reconstruct the published 25s/30s chunk features. Need transaction-level aggTrades with timestamps/IDs and quantity/price to reconstruct rush-order proxies; trade IDs/identical-millisecond grouping and aggregation assumptions must be validated.
- PUMP42C aggTrades data covered only 35 anchor rows across a three-day sample and tested size bands/inter-arrival CV; it did not test the full rush-order feature set (same-millisecond grouped notional mean/std plus rolling 30s/60m or 25s/7h). This is a distinct, testable feature engineering configuration, but check PUMP14/PUMP28 code/results before implementation to ensure exact same-millisecond rush-order aggregation was not already attempted.
- The current +20%/48h event label differs fundamentally from scheduled P&D announcement labels and from the top-three-volume success label. Do not relabel our events to fit the papers. Use the papers' features/configurations as candidate inputs only.
- PUMP48 social attention is daily in the cited JBF paper. It cannot be treated as an hourly lead signal without hourly historical post data; do not infer hourly success from daily results.

## 3. Proposed metrics and threshold discipline

For our matched development sample and later natural prevalence prospective sample, report:
- Event recall (sensitivity), control FPR (1-specificity), precision, PR-AUC, ROC-AUC, lift over baseline, false alerts per coin-day, median lead time, and per-cohort/per-symbol consistency.
- Report calibration (Brier score/reliability) only if probability model is calibrated on chronological natural-prevalence validation data.
- Never select threshold by maximizing accuracy or use 50% by default.
- Select operating threshold on training/validation only to meet an explicit false-alert budget; report the resulting recall and precision. Because matched 24:120 controls are sampled, precision from this sample is not live precision.
- Keep group/purged chronological holdout sealed; no threshold sweep on holdout.

## 4. Decision

The most directly transferable published market-data configuration to investigate is a **rush-order microstructure family**: transaction-level same-millisecond trade grouping; 30s chunks; 60m rolling window; RF 200 trees/depth 5 as a benchmark, with 25s/7h as a separate slower-window benchmark. But it is not yet proven new against all PUMP14/PUMP28 implementation details, and current 35-anchor PUMP42C data are too limited to claim performance. First inspect exact PUMP14/PUMP28 code and full aggTrades coverage; no duplicate test until confirmed.

No model or threshold test was run, no data downloaded, no scanner/alert/order changed. MEAFLOW72 and default branch untouched.
