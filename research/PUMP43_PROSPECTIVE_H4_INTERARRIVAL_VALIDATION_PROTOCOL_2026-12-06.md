# PUMP43 — prospective point-in-time H4 inter-arrival validation protocol

Date: 2026-12-06  
Branch: `research/pump14-microstructure-sample`  
Status: **PROTOCOL ONLY — NOT DEPLOYED; NO MARKET DATA DOWNLOADED**

## Why this is the next distinct step

PUMP42C tested small/medium/large/extreme trade-size bands and inter-arrival CV on 35 PUMP32 development anchors (15 events, 20 controls). Small inter-arrival CV had the highest exploratory AUC (0.653; Mann–Whitney p=0.1294), but slice consistency was weak and the data were not independent OOS. PUMP07/PUMP08 P95/P99 tail share and PUMP14 buy/sell imbalance, trade count, and large-trade concentration are explicitly excluded from repetition.

PUMP12 collectors were inspected. They capture hourly klines for four fixed symbols and cannot reproduce H4 aggTrades inter-arrival CV. PUMP09 four-symbol minute-kline panel is a different data source/feature family; its prior HEAD audit measured 127,939,362 bytes, above the current 100,000,000-byte limit, and no ZIP bodies were downloaded in that audit.

## Frozen hypothesis

At a PUMP32 candidate decision timestamp, the coefficient of variation of inter-arrival times among **small-quantity trades**, with quantity bands learned only from the preceding three completed UTC days, may distinguish future natural pump events from matched non-events.

No threshold, score weight, composite score, or scanner change is proposed. The feature is descriptive until independent evaluation.

## Prospective collection design

1. Keep PUMP32 rule and event definition unchanged: future maximum high >= +20% within 48h is the event label; use only timestamps strictly before decision time for predictors.
2. Collect a point-in-time sample prospectively. For each eligible symbol, persist completed UTC-day aggTrades needed to establish P50/P80/P95 quantity bands and the trailing six-hour pre-decision trade timestamps.
3. Capture both PUMP32-triggered decision times and pre-registered control decision times sampled independently of future returns. Do not select controls after seeing outcomes.
4. Store raw event timestamps/quantities, source timestamps, decision timestamp, archive checksum, symbol, and data-coverage flags. Derive small-band inter-arrival CV with a documented minimum trade-count rule; missing/insufficient observations remain NA, never zero.
5. Keep forward 24h/48h prices solely for labels. Enforce chronological split and purge overlapping events and symbols between development and OOS.
6. Report event/control coverage, missingness, per-symbol and chronological-slice AUC, effect direction, confidence intervals, precision/recall at a frozen candidate budget, and false alerts per coin-day.
7. Promotion gate remains PUMP39: at least 30 independent OOS events and 150 controls, OOS Top-5 precision >=1.5x the PUMP32 candidate base rate, positive lift in every chronological slice, and symbol/event purging. AUC alone is not a promotion criterion.

## Resource and safety gates

- No archive body downloads or workflow deployment are authorized by this protocol.
- Before any collection, run HEAD-only scope/size audit for the frozen symbols/dates; hard stop at 100,000,000 compressed bytes unless the user separately approves a higher cap.
- Do not reuse PUMP24–PUMP27 development rows as OOS. Keep PUMP32/PUMP33/PUMP34 holdouts closed.
- No live scanner changes, alerts, orders, or trading.
- Main/default branch and MEAFLOW72 remain untouched.

## Decision

**PUMP43 = PROTOCOL ONLY / NOT TESTED.** The PUMP42C small inter-arrival CV remains an unconfirmed exploratory lead. Next technical step is to define a feature-blind prospective symbol/control sampling frame and run a HEAD-only size/availability audit before collecting any aggTrades.
