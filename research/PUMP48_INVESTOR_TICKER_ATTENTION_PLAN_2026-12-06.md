# PUMP48 — investor-originated abnormal ticker attention (2026-12-06)

Branch: `research/pump14-microstructure-sample`
Status: **NEW HYPOTHESIS / FEASIBILITY PLAN ONLY — NOT TESTED**
Priority: highest new candidate for feasibility review; not live approved.

## 1. Prior-art audit

The current PUMP_MASTER_LOG.md was searched in full for Twitter, tweet, social, sentiment and attention terms: no prior PUMP experiment or result was found for public investor-originated ticker mentions. Existing PUMP11/Telegram work concerns scheduled pump announcements and target-coin prediction from Telegram event/group history; it is not a Twitter/X investor-ticker attention time series. PUMP11 is not valid as a natural pump base-rate benchmark. Existing PUMP32 price gate and PUMP35/36 contemporaneous relative-return tests are distinct. Do not reuse Telegram announcement labels as social attention features.

## 2. External evidence

1. Maître, Pugachyov & Weigert, *Journal of Banking & Finance* (2025), studies abnormal Twitter attention across crypto assets in 2018–2022. Feature: log count of ticker-related investor posts on a day minus 30-day average. Abnormal investor ticker attention is positively associated with contemporaneous and one-day-ahead returns; posts from official crypto channels do not show the same return predictability. This is return prediction, not proof of +20%/48h pump detection.
   - https://doi.org/10.1016/j.jbankfin.2025.107518
   - https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5010136
2. Ardia & Bluteau, *International Review of Financial Analysis* (2024), studies 1,160 pump-and-dump events and Twitter activity. Abnormal tweets have a positive, statistically significant association with pre-event abnormal returns; one SD increase in cumulative abnormal tweets corresponds to 0.778% contemporaneous cumulative abnormal return in the pre-event window. The sample is organized pump-and-dump events, not organic +20%/48h events.
   - https://doi.org/10.1016/j.irfa.2024.103479
3. *What drives cryptocurrency pump and dump schemes: Coin versus market factors?* (Finance Research Letters, 2024), 1,457 events: social media buzz is among characteristics associated with P&D incidence, along with low market cap/volume and developer activity. This supports attention as a candidate predictor but also highlights confounding by small/illiquid coins.
   - https://doi.org/10.1016/j.frl.2024.105861

## 3. Frozen feature hypothesis

Use public investor-originated ticker posts, not official project posts, Telegram pump-group histories or generic sentiment scores.
- Primary feature: log(1 + unique investor-originated ticker mentions per completed hour) relative to the trailing 30-day same-coin baseline, robustly standardized using past observations only.
- Separate: investor accounts vs official/project accounts; deduplicate reposts/bots where measurable; mention count and unique author breadth kept distinct.
- Exclude official announcements and Telegram channel messages from primary feature.
- Data timestamp must be publication/first-seen timestamp available at decision time; edits/deletes and late ingestion need treatment.
- No text sentiment model in first test; avoid adding another unregistered dimension.
- Outcome remains future max high >= +20% within 48h, excluding decision candle. Secondary report +10% and +30% only descriptively, no threshold search.
- Compare PUMP48 alone, frozen PUMP32 alone, and PUMP32+PUMP48 on the common valid sample.
- Report event recall, false alerts per coin-day, precision/PR-AUC, median lead time, coverage, unique-author breadth, chronological and symbol-group stability.

## 4. Feasibility gates

1. Establish whether a legal/reliable historical X/Twitter data source with hourly post timestamps and historical author classification is accessible at acceptable cost.
2. Verify coverage for the exact PUMP anchor symbols and historical dates; estimate API credits/bytes before retrieval.
3. Ensure author/account type and first-seen timestamps are historically valid; current account bios cannot be backfilled as historical labels.
4. If only daily aggregate data is available, it cannot be treated as hourly early warning. Run only a separately preregistered daily test and disclose the horizon limitation.
5. If historical coverage or cost fails, stop; do not substitute Telegram, current social dashboards or synthetic counts.
6. Existing PUMP11 event dataset may be used only for a separate coordinated-P&D sensitivity study, never as the natural-pump control base rate.
7. Sealed holdouts remain closed. No live alerts/scanner modifications.

## 5. Decision

**PUMP48 is the strongest new direct-pump candidate found in this literature pass**, ahead of PUMP47 and PUMP46 for feasibility review. It is not yet proven to predict organic +20%/48h events. Main risks: social data access/cost, bot manipulation, timestamp leakage, small-coin confounding, and the gap between announced P&D and natural pump labels.

No social data downloaded, no features calculated, no model/performance test run, no live scanner/alert/order changed. MEAFLOW72 and default branch untouched.
