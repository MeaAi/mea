# PUMP-02 — Point-in-time universe and matched-control audit

Status: PRE-REGISTERED — IMPLEMENTATION PENDING
Branch: `research/pump02-universe-controls`
Parent: `research/pump01-episodes`
Protected MEAFLOW72 main SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`
No changes to MEAFLOW72 main, MEAFLOW-52 archive, Fixed13 archive, or prior experiment branches.

## Why this experiment comes next
PUMP-01's 33-symbol basket has survivorship/selection bias and its event study had no matched non-event controls. Before proposing another detector, establish whether any observed association survives a broader historical universe and matched controls. This is a data/design validation experiment, not a new trading signal.

## Data-source audit
- Binance Vision's official public archive documents USD-M futures klines, aggregate trades and trades, with daily/monthly downloadable files.
- The standard USD-M `/futures/data/openInterestHist` endpoint exposes only the latest month of history; it cannot supply 2024–2026 historical OI for this study. OI will not be backfilled, inferred, or fabricated.
- Historical order-book depth/spread and OI are excluded unless a verified public archive with matching dates and symbols is located.
- Source references: https://github.com/binance/binance-public-data ; https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Open-Interest-Statistics

## Frozen design
1. Enumerate Binance USD-M symbols from public archive evidence, including delisted symbols where monthly klines exist. Record first/last available month and missing months; do not use today's active-symbol list as historical truth.
2. Build the event labels exactly as PUMP-01 for comparability: first hourly high crossing +20/+50/+100/+200% relative to the close 24h or 7d earlier, with 168h cooldown per symbol/threshold/horizon.
3. Preserve PUMP-01's original watch rule unchanged as a benchmark only. Do not tune its thresholds on the full sample.
4. For each event, select up to five non-event control timestamps from the same symbol and calendar quarter, outside the event/cooldown windows. Match on prior 30d drawdown bucket and trailing 7d quote-volume bucket, using only data known at the control timestamp. Report unmatched events and control availability.
5. Chronological split: 2024–2025 development; 2026-01 through 2026-10 untouched OOS. No random row split.
6. Report event capture/recall, control signal rate, odds/lift with confidence intervals, lead-time distribution, and results by event threshold/horizon. Cluster uncertainty by symbol and event episode; do not treat hourly timestamps as independent.
7. If point-in-time historical universe reconstruction cannot be verified, stop and report the limitation rather than presenting the 33-symbol sample as unbiased.

## Decision rules
- This phase does not approve a trade or modify MEAFLOW72.
- Reject the detector if the OOS event capture is not materially higher than matched-control signal incidence, or if the edge vanishes under the historical universe.
- Do not add leverage, execution assumptions, or PnL claims until the control comparison passes.
- OI is a deferred feature pending a verifiable historical source; the one-month API history is insufficient.

## Prior-work guardrails
Do not repeat or rename the prior momentum EXP32/33, unsigned price-volume EXP073, OBI/OFI, funding acceleration EXP127, funding sign consistency EXP128, volatility-compression breakout NEXUS-01, or PUMP-01 watch-rule tests. This audit adds historical-universe and matched-control validity, not a renamed indicator.


## PUMP-02A archive audit outcome (2026-12-03)

The archive listing succeeded on workflow run 46978893436 using commit d61a3905bbd056889860725fa72653db386ff171. The 34-month inventory contains 911 USDT-ending symbols with any monthly 1h archive, 597 with at least 12 monthly files, and 244 with all 34 months; 17,037 USDT monthly objects were listed. These are archive-coverage counts, not tradability or liquidity claims. All-quote inventory is 999 symbols / 18,322 objects and is not the study universe.

Before event/control computation, the implementation must define and log a deterministic symbol eligibility/exclusion rule (including handling of leveraged tokens, stablecoin-underlying contracts, unusual/non-ASCII tickers and symbols with interior month gaps). Preserve a raw inventory and a separate eligible sample manifest. Event/control performance remains pending; no PUMP-02 detector result exists yet.


## Deterministic eligibility rule after archive inspection

- Use the 911 USDT-ending symbols as the point-in-time archive universe, not only the 244 symbols with a complete 34-month history. Each symbol enters the observable universe at its first published monthly archive file; it is not backfilled into earlier months.
- Audit of all 911 symbol manifests found no missing monthly archive objects between a symbol's first and last listed month. Leading missing months are treated as pre-archive/listing history; trailing missing months are outside the archive window. This is archive continuity only, not proof of uninterrupted exchange trading.
- Do not impose a 12-month or full-window survivorship filter. Pump events on recently listed contracts must remain labelable. For any feature needing 30d or 60d history, mark it unavailable until the required prior candles exist; do not fill missing history or use future data. PUMP-01 watch signals are evaluated only when every required input has valid trailing history.
- Keep all symbols in the raw inventory, including unusual ticker strings. No name-based exclusions (e.g., “leveraged-looking” or non-ASCII names) unless an independently verified contract-type rule is documented before analysis. Any excluded symbols must be listed with reason.
- Event labels can be counted from the first available valid close/high and prior 24h/7d reference. Matched controls must additionally have the required 30d drawdown and 7d quote-volume features; events without valid same-quarter matches are reported as unmatched, not dropped silently.


## PUMP-02B download preflight (2026-12-03)

- Workflow: https://github.com/MeaAi/mea/actions/runs/46982442263 (success).
- 60 deterministic HEAD requests sampled from 17,037 USDT monthly archive objects; 60 succeeded.
- Estimated compressed download size: 476,520,631 bytes / 454.45 MiB (sample-mean estimate; not a complete download).
- Preflight confirmed that archive retrieval is within a manageable research-run volume, but full archive download, event labels, matched controls and OOS statistics remain pending.


## Implementation record (2026-12-03)

The first PUMP-02C implementation is committed on the research branch:
- Script: `research/pump02_event_controls.py`
- Workflow: `.github/workflows/pump02-event-controls.yml`
- Run: https://github.com/MeaAi/mea/actions/runs/46988805342

The script reconstructs the USDT archive manifest from Binance Vision, downloads monthly 1h files in bounded symbol batches, applies the PUMP-01 rule unchanged, labels threshold crossings with 168h cooldown, and samples up to five matched controls per event. The run is in progress at the time of this entry. Its output is descriptive and does not establish predictive edge or tradable profitability. Any code/result corrections must be logged before interpreting the output.


## PUMP-02C preliminary output and correction (2026-12-03)

The first full run https://github.com/MeaAi/mea/actions/runs/46988805342 completed and produced artifact 15669790932. It processed 906/911 archive symbols and 17,037 listed monthly files; 36 monthly requests failed because five Unicode tickers were not percent-encoded in the request URL. The affected symbols were present in the point-in-time archive inventory and must not be excluded.

Preliminary prior-48h PUMP-01 watch rates were lower in events than matched controls: development 24h +20% 16.22% vs 31.81% (ratio 0.510), OOS 2026 19.92% vs 37.53% (ratio 0.531); development 7d +20% 15.26% vs 23.92% (ratio 0.638), OOS 16.47% vs 24.78% (ratio 0.665). +50% event strata were also below controls. This does not support the detector, but the first output is incomplete and is classified preliminary.

Fix commit 0cf8c64c6a17c71ad8d5b8474ab535fa24bc8ccf percent-encodes S3 object keys. Corrected full run https://github.com/MeaAi/mea/actions/runs/47056813203 is in progress. Final decision requires artifact verification: all 911 symbols accounted for, zero Unicode request failures, and a review of unmatched/control counts. High-threshold control counts are sparse and no cluster-adjusted confidence intervals are currently available. No trade/PnL claim is permitted.


## PUMP-02C corrected full-run audit and decision (2026-12-03)

- Corrected workflow run: https://github.com/MeaAi/mea/actions/runs/47056813203 (success; commit `0cf8c64c6a17c71ad8d5b8474ab535fa24bc8ccf`). Artifact `pump02-event-controls`, ID `15701271584`, SHA-256 `259e4438b4dd3522091d2af8a6c5e03ac4a75ab2016ea59c56a6fc81a45a548d`.
- Downloaded and parsed the artifact JSON. Verification: 911/911 symbols downloaded; all 17,037 monthly objects accounted for; 0 failed files; 0 failure records. All five Unicode tickers are now represented in the coverage output. The first run remains preliminary only; use this corrected output as the final PUMP-02C dataset.
- Study period 2024-01 through 2026-10; status `descriptive_not_trade_backtest`. PUMP-01 rule and event/control definitions were unchanged.
- Final development results (prior-48h watch presence):
  - 24h +20%: events 6,515; event watch 16.21%; matched controls 11,346; control watch 31.84%; ratio 0.509.
  - 24h +50%: events 1,069; event watch 12.44%; controls 683; control watch 40.70%; ratio 0.306.
  - 24h +100%: events 239; event watch 10.88%; controls 52; control watch 34.62%; ratio 0.314.
  - 7d +20%: events 9,675; event watch 15.27%; controls 24,566; control watch 23.92%; ratio 0.638.
  - 7d +50%: events 2,083; event watch 9.41%; controls 2,037; control watch 25.33%; ratio 0.371.
  - 7d +100%: events 546; event watch 7.14%; controls 125; control watch 28.00%; ratio 0.255.
- Final untouched OOS (2026-01 through 2026-10):
  - 24h +20%: events 4,015; event watch 19.85%; controls 6,405; control watch 37.53%; ratio 0.529.
  - 24h +50%: events 855; event watch 14.50%; controls 575; control watch 42.96%; ratio 0.338.
  - 24h +100%: events 224; event watch 8.93%; controls 103; control watch 33.98%; ratio 0.263.
  - 7d +20%: events 5,599; event watch 16.47%; controls 12,331; control watch 24.82%; ratio 0.664.
  - 7d +50%: events 1,407; event watch 10.66%; controls 1,169; control watch 30.54%; ratio 0.349.
  - 7d +100%: events 462; event watch 4.98%; controls 204; control watch 42.65%; ratio 0.117.
- The signal's prior-48h presence is consistently lower in pump-threshold events than in matched controls for the adequately represented +20/+50/+100% strata, both development and OOS. Thus PUMP-01 does not show a positive early-pump association in this study and is rejected as an early-pump detector; keep it only as an archived benchmark, do not tune/rebrand or deploy it as a trading signal.
- +200% strata are sparse and/or heavily unmatched (e.g. OOS 24h +200%: 56 events, 18 controls, 48 unmatched; OOS 7d +200%: 148 events, 47 controls, 135 unmatched). Do not draw strong conclusions from these rows.
- Limitations remain: mechanical high-crossing labels rather than curated episodes; descriptive matched rates without cluster-adjusted confidence intervals; prior-48h watch is not executable lead time; no fees, funding, spread, order-book depth, fills, position sizing or PnL. This does not test or change MEAFLOW72.
- Decision: close PUMP-02C as a negative detector validation. Keep scripts, artifact and logs on `research/pump02-universe-controls`; no changes to MEAFLOW72 main or MEAFLOW-52/Fixed13 archives.
