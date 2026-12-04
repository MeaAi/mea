# PUMP-11 source dataset audit and Stage 0 status (2026-12-04)

## Source
SystemsLab-Sapienza/pump-and-dump-dataset, `pump_telegram.csv`, associated with the 2020 ICCCN paper “Pump and Dumps in the Bitcoin Era: Real Time Detection of Cryptocurrency Market Manipulations”.
- Repository README: https://github.com/SystemsLab-Sapienza/pump-and-dump-dataset
- Source CSV: https://raw.githubusercontent.com/SystemsLab-Sapienza/pump-and-dump-dataset/master/pump_telegram.csv

The repository documents the fields as symbol, group, date, UTC hour and exchange; the events are pump-and-dump operations announced by Telegram groups. README says actual price action may begin before or after the announcement and its original labeling manually moved some starts by up to 120 seconds.

## Reproducible CSV audit
- Source file size observed through GitHub fetch: 36,788 characters (UTF-8 CSV).
- Rows: 1,110; symbols: 372; date range: 2017-07-05 to 2021-01-18.
- Exchange counts: Binance 520; Yobit 276; Cryptopia 210; Bittrex 102; Kucoin 2.
- Binance subset: 520 rows; 338 unique symbol + date + hour + exchange anchors after deduplicating repeated group announcements; 182 duplicate group rows; 85 unique Binance symbols.
- 37 unique Binance SYMBOLBTC/month partitions.
- Published paper summaries report 902 unique operations in one description; the raw CSV's 338 Binance unique anchors and 914 unique overall symbol/date/hour/exchange anchors are not directly equivalent to the paper's multi-exchange/group reconciliation. This discrepancy is recorded rather than silently corrected.

## Stage 0 status
- Workflow [47424416743](https://github.com/MeaAi/mea/actions/runs/47424416743) on branch `research/pump07-early-accumulation`.
- At report creation, run status was `in_progress`; HEAD-only archive/checksum step was still running.
- The script checks 37 monthly Binance Vision Spot 1m klines for historical SYMBOLBTC pairs. It issues HTTP HEAD requests only; no market ZIP body is downloaded.
- Exact availability and byte total are pending artifact creation. Do not infer from a generic average archive size.

## Interpretation
This is an independent source of *organized Telegram pump announcement* timestamps, not a representative dataset of natural recoveries after long declines. Event-window-only analysis cannot calculate false alerts per coin-day. Any next stage must keep the announcement time as a separate anchor, use strict pre-announcement predictors, and treat the source's documented up-to-120-second event-time discrepancy as a fixed sensitivity check.
