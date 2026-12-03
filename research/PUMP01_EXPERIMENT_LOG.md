# PUMP-01 — Post-drawdown explosive-move detection

Status: FIRST EVENT STUDY COMPLETE — INITIAL HEURISTIC NOT ACCEPTED FOR TRADING
Branch: `research/pump01-early-breakout`
Parent: `research/exp128-funding-consistency`
Protected MEAFLOW72 main SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`
MEAFLOW72 main, MEAFLOW-52 archive, Fixed13 archive and prior experiment branches must remain unchanged.

## Research question
Can USDT-margined Binance symbols that have experienced a prolonged drawdown be identified before an unusually large positive move (+20%, +50%, +100%, or +200%) begins, with enough lead time and executable liquidity to trade profitably after fees and slippage?

## Hypothesis
A post-drawdown base may exhibit a combination of volatility compression, abnormal but initially non-breakout volume, buyer-initiated trade imbalance, relative strength versus BTC, and changes in open interest/funding before an explosive upside move. No single feature is assumed predictive in advance. Features must be evaluated independently and jointly using only information available at each timestamp.

## Proposed research stages
1. Build a point-in-time universe of Binance USDT symbols, respecting each contract's listing/delisting dates and historical tradability. Avoid survivorship bias.
2. Detect drawdown/base candidates using trailing 30–60 day drawdown and subsequent consolidation/compression. Thresholds are to be selected on a training period only and frozen before OOS.
3. Label events by forward maximum return thresholds +20%, +50%, +100%, +200%, with explicit horizons (initially 24h and 7d); record time-to-event and maximum adverse excursion.
4. Measure lead-time features at 48h, 24h, 12h, 6h, 3h and 1h before event onset: relative volume, volatility compression/expansion, taker buy/sell imbalance, BTC-relative strength, open-interest change, funding and spread/depth where historical data exists.
5. Compare against matched non-event candidates and random/base-rate controls. Prevent look-ahead, label leakage, overlapping-event leakage and duplicate pump episodes.
6. Convert only promising frozen signals into a causal execution backtest with next-bar entry, realistic taker fees, spread/slippage, funding, minimum notional/quantity, and stop/exit logic.
7. Report precision, recall, false-positive rate, lead time, event capture by threshold, net expectancy, profit factor, drawdown, exposure, trade count, monthly results and chronological OOS results.

## Initial test design (not yet executed)
- Venue: Binance USD-M USDT perpetuals initially; spot may be a separate robustness study.
- Candidate formation: 30–60 day prior drawdown followed by a base/compression phase.
- Event thresholds: +20%, +50%, +100%, +200%.
- Lead-time checkpoints: 48h, 24h, 12h, 6h, 3h, 1h.
- Feature families: volume anomaly, volatility compression, taker-flow imbalance, BTC-relative strength, open-interest change, funding, liquidity/spread.
- Execution must assume entry only after the signal is observable; never enter at the event's retrospectively identified low or breakout candle close.
- First stage is event-study/signal validation, not a live-trading strategy.

## Acceptance and rejection rules
- No claim of predictive ability from event examples alone. Compare to matched controls and base rates.
- Freeze thresholds on training data; evaluate on a later chronological OOS period.
- Reject signals whose apparent edge disappears after fees, slippage, liquidity filters or point-in-time universe correction.
- Report missed events and false positives, not only captured winners.
- A one-month 100-to-1,000 USDT objective is an aspirational target, not an acceptance criterion or guaranteed outcome. No live deployment based on in-sample results.
- MEAFLOW72's separate acceptance rule remains unchanged; PUMP-01 must not modify or replace MEAFLOW72.

## Prior-work guardrail
Before implementing features, inspect the existing experiment ledger and avoid relabeling previously tested momentum, unsigned price-volume, OBI/OFI, funding-level/acceleration/sign-consistency, leverage, volatility-weighting or drawdown-throttle experiments as new discoveries. PUMP-01 is distinct only if it tests a point-in-time post-drawdown event-detection problem with explicit lead-time labels and false-positive controls.

## PUMP-01 first event-study result (2026-12-02)

- Workflow run: https://github.com/MeaAi/mea/actions/runs/46961788150 (success).
- Artifact: `pump01-event-study`, artifact ID `15649674409`.
- Source data: Binance Vision USD-M 1h monthly klines, 2024-01 through 2026-10 inclusive.
- Loaded all 33 requested symbols. Each has 24,840 hourly rows except symbols listed later; WIF 24,418, JUP 24,102, ONDO 24,371, RENDER 19,862 (listed 2024-07-26), TURBO 21,225 (listed 2024-05-30). Missing months in the JSON are listing-history periods, not download failures.
- Sampling: 6-hour observations, 133,994 valid symbol-time opportunities. Forward horizons are next 24h and next 7d.
- Watch rule: 30d OR 60d drawdown <= -30%; 7d realized-volatility percentile <=25%; quote volume >=1.25x trailing 7d median; taker-buy base-volume ratio >=0.53; completed 24h return <15%.
- Watch signals: 931 across 31 symbols.

| Forward target | Base rate | Watch precision | Lift vs base |
|---|---:|---:|---:|
| 24h +20% | 1.2030% | 0.9667% | 0.8036x |
| 24h +50% | 0.0694% | 0.0000% | 0.0000x |
| 24h +100% | 0.0030% | 0.0000% | 0.0000x |
| 24h +200% | 0.0000% | 0.0000% | N/A |
| 7d +20% | 14.6066% | 16.4339% | 1.1251x |
| 7d +50% | 2.0359% | 2.3631% | 1.1607x |
| 7d +100% | 0.3358% | 0.3222% | 0.9595x |
| 7d +200% | 0.0493% | 0.0000% | 0.0000x |

- 7d watch-signal median forward maximum high return: +7.6634%; median adverse excursion: -7.4706%.
- Median volume ratio 1.7081x; median taker-buy ratio 0.5543.
- Illustrative fee/slippage assumption: 5bp fee + 10bp slippage per side. The capped +20% net metric is descriptive only, not executable PnL.
- Interpretation: the heuristic provides only a modest lift for 7d +20% and +50% labels, no lift for +100%/+200%, and underperforms the base rate for 24h +20% and 7d +100%. It is NOT accepted as a trading signal.
- Critical limitations: not a trade backtest; overlapping windows are not independent pump episodes; fixed 33-symbol basket has survivorship/selection bias; no historical OI/order-book/spread; no deduplicated event onset or lead-time measurement; forward high is not a realizable fill; no chronological OOS split. Results are exploratory and must not be used for live trading.

## Current status
First event-study run completed successfully, but the initial watch heuristic is not accepted. Next experiment should identify and deduplicate actual pump episodes, then measure whether features are present 48h/24h/12h/6h/3h/1h before the first threshold crossing. Compare against matched non-event controls and reserve a chronological out-of-sample period. Do not tune this first result on the full sample or report it as strategy profitability.


## Follow-on after PUMP-01 rejection (2026-12-03)

- PUMP-01 episode/lead-time analysis was rerun after its log update and completed successfully (workflow run 46969025676); the original event study rerun also completed successfully (workflow run 46969075856). These are reproducibility reruns, not new evidence or a new strategy test.
- Next branch: `research/pump02-universe-controls`.
- PUMP-02 is pre-registered in `research/PUMP02_UNIVERSE_CONTROLS_PREREG.md` (commit `ec08131bc046e1aed477d322162658a08f38f725`). It addresses the two largest validity gaps before trying another indicator: the fixed 33-symbol universe and absence of matched non-event controls.
- Data audit: official Binance Vision documentation lists USD-M futures klines, aggregate trades and trades; the standard historical OI endpoint is limited to the latest month. OI is therefore deferred rather than fabricated for the 2024–2026 sample.
- PUMP-02 is registered only; its data-universe reconstruction and matched-control workflow have not yet run. No results are claimed.
- MEAFLOW72 main and archives remain untouched.


## PUMP-02A execution and retry record (2026-12-03)

- First audit workflow run `46971148882`, attempt 1, failed before producing an artifact. Python's HTTPS TLS handshake to the Binance Vision S3 endpoint timed out after 60 seconds. This is an infrastructure/data-access failure, not a strategy result.
- The audit script was hardened with a 90-second timeout, seven bounded retries with exponential backoff, explicit progress output and a clear terminal error. Fix commit: `28275a13eedc487268a6df0bb67907d4a8139de6`.
- The GitHub API failed-job rerun restarted the original workflow SHA, not the fix commit. It is not a valid test of the fix. A fresh push on the corrected branch head is being used to trigger the audit again.
- No historical universe counts or PUMP-02 matched-control results are available yet. Do not proceed to matched controls until this audit succeeds and its symbol/month coverage is inspected.
- Protected MEAFLOW72 main SHA and all archives remain unchanged.


## PUMP-02A filtered universe audit — verified result (2026-12-03)

- Corrected workflow run: [46978893436](https://github.com/MeaAi/mea/actions/runs/46978893436), conclusion: success; head SHA `d61a3905bbd056889860725fa72653db386ff171`. This is the run using the USDT-only filter. Ignore run 46978757581 for filtered counts because it was triggered from the preceding log commit and used the earlier script revision.
- Artifact: `pump02-universe-audit`, ID `15660856701`, digest `sha256:f1fdac4e9001208a5852f304f340634de5caf685398f51ade6f29b2a23f4ec1e`.
- Window: 2024-01 through 2026-10 inclusive (34 monthly periods), Binance Vision USD-M monthly 1h kline archive object listing.
- Verified counts from the artifact JSON: 999 symbols across all quote types; 18,322 monthly archive objects across all quote types. USDT-filtered: 911 symbols with any archive, 597 with at least 12 monthly files, 244 with all 34 monthly files, and 17,037 USDT monthly archive objects.
- The first unfiltered audit was not the study universe: it included non-USDT quote/index symbols. The corrected audit stores USDT-ending symbols separately and reports all-quote counts only for transparency.
- Archive presence is not proof of continuous tradability, liquidity, or valid historical contract status. Missing files can reflect pre-listing, delisting, archive gaps or symbol migration. The counts are universe-coverage evidence only; event labels, matched controls, detector performance, execution and PnL remain untested.
- Initial S3 TLS timeout run 46971148882 remains an infrastructure failure. The successful filtered run validates the retry-hardened script and corrected USDT filter.
- Next: inspect USDT symbol coverage and decide explicit eligible sample rules before downloading klines and building event/control rows. Do not silently discard leveraged-token or unusual symbols; document any exclusion rule before analysis. MEAFLOW72 and protected archives remain untouched.


- Follow-up coverage check over the downloaded filtered JSON: all 911 symbols have no interior missing monthly archive object between their first and last listed month (there are only leading pre-first and trailing post-last months). This was computed from each symbol's `archive_keys`; it does not establish exchange tradability or rule out intramonth gaps. Eligibility policy was frozen in the preregistration at commit `784df8d4f89734efc0876d762abc6493877d43ce`: retain the full point-in-time 911-symbol archive universe, avoid a 12-month/full-window survivorship filter, and mark feature warm-up periods unavailable rather than backfilling.


## PUMP-02B archive download preflight outcome (2026-12-03)

- Preflight workflow run: https://github.com/MeaAi/mea/actions/runs/46982442263 (success; commit 2e371325390aeb47bd3849f5e2f76d75f23b9ced).
- Artifact: `pump02-universe-audit`, artifact ID `15660649136`, digest `sha256:a1b82f678b51a8dad96b7936af060f25f86ebbd7c577f9caad7fd60bcfad1c4c`.
- Deterministic evenly spaced HEAD sample: 60/60 successful, 0 failed. Sample ZIP sizes: minimum 4,743 bytes, median 31,092 bytes, mean 27,969.75 bytes, maximum 37,489 bytes.
- Estimated total compressed download for all 17,037 USDT monthly 1h archive objects: 476,520,631 bytes (454.45 MiB), based on the sample mean.
- This is a volume estimate, not a full download. Monthly object sizes vary; no candle files were downloaded and no event/control analysis was run by this preflight.
- Next step: download/parse the archive on the research branch with retry/resume and per-symbol processing, then generate event labels and matched controls under the preregistered chronological split. Do not claim PUMP-02 detector results until that analysis completes.
- MEAFLOW72 main and all archives remain unchanged.


## PUMP-02C implementation and first full run (2026-12-03)

- Added `research/pump02_event_controls.py` (commit `01c535e5ac4fb8fe6be00fa6066308b71e546e90`) and workflow `.github/workflows/pump02-event-controls.yml` (commit `7015c49159cd5ea5f5e6fa81184f5ea0cdd4ed0a`) on `research/pump02-universe-controls` only.
- Workflow run: [46988805342](https://github.com/MeaAi/mea/actions/runs/46988805342); status at log entry: in progress. A separate existing PUMP-02A archive audit workflow was also triggered by the script push; it is not the event/control result.
- Implementation downloads monthly Binance Vision USDT 1h klines in 16-symbol batches (12 concurrent requests), computes the PUMP-01 watch rule unchanged, creates event labels for 24h/7d and +20/+50/+100/+200%, applies 168h cooldown, and samples up to five same-symbol/same-quarter controls outside event windows matched on drawdown and quote-volume buckets.
- It reports development (2024–2025), OOS 2026-01–2026-10, and all-period descriptive watch rates over the prior 48h. Output includes event/control rows, coverage and download failures.
- This is still a descriptive event/control study, not a trade backtest. Cluster-adjusted confidence intervals, executable lead time, costs, fills, funding, liquidity and PnL are not provided. No results should be inferred until the workflow finishes and artifact is checked.
- Code is research-only. MEAFLOW72 protected main SHA `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`, MEAFLOW-52 and Fixed13 archives remain unchanged.


## PUMP-02C first full output audit — preliminary, incomplete universe (2026-12-03)

- Workflow run https://github.com/MeaAi/mea/actions/runs/46988805342 completed successfully; artifact ID 15669790932, digest sha256:2ea19a0ec8a7547cc78fbdf0d9300d302de4ba9fadf91e952404f9cc473e96da. JSON was downloaded and parsed; status is descriptive_not_trade_backtest.
- Output counts: 911 archive-universe symbols; 906 symbols processed; 17,037 monthly files listed; 36 file requests failed. The 36 failures were all Unicode/ASCII URL encoding errors affecting 5 Chinese-character symbols: 哈基米USDT, 币安人生USDT, 我踏马来了USDT, 牛来USDT, 龙虾USDT. These five symbols were present in the official archive inventory and were not intentionally excluded.
- Preliminary matched-control results (watch present in prior 48h):
  - Development 24h +20%: events 6,510; event watch rate 16.22%; matched-control rate 31.81%; rate ratio 0.510.
  - OOS 2026 24h +20%: events 3,961; event rate 19.92%; controls 6,337; control rate 37.53%; ratio 0.531.
  - Development 7d +20%: events 9,672; event rate 15.26%; controls 24,566; control rate 23.92%; ratio 0.638.
  - OOS 2026 7d +20%: events 5,548; event rate 16.47%; controls 12,254; control rate 24.78%; ratio 0.665.
  - At 24h +50%, development ratio 0.306 (12.46% event vs 40.70% control); OOS ratio 0.339 (14.63% vs 43.11%). At 7d +50%, development ratio 0.372 and OOS ratio 0.347.
- Preliminary interpretation: the unchanged PUMP-01 watch rule is less frequent before these threshold-crossing events than in matched controls; no positive detector association is evident. This is not a trade backtest and does not measure PnL.
- Important limitations visible in the artifact: no cluster-adjusted confidence intervals; threshold-crossing labels are mechanical, not curated pump episodes; prior-48h watch is not an executable lead-time; no fees/funding/spread/depth/fills/sizing; very sparse controls at high thresholds. For example, OOS 24h +200% had 54 events, only 16 controls and 47 unmatched; OOS 7d +200% had 145 events, 47 controls and 132 unmatched. These strata are not reliable for conclusions.
- Corrective code commit 0cf8c64c6a17c71ad8d5b8474ab535fa24bc8ccf percent-encodes archive object keys before HTTP requests. A full rerun is active at https://github.com/MeaAi/mea/actions/runs/47056813203; do not treat the first output as final until the rerun artifact confirms all 911 symbols and no Unicode download failures.
- MEAFLOW72 main and all protected archives remain unchanged.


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


## PUMP-02 signal forward-MAE audit and PUMP-03 execution-test registration (2026-12-03)

- Added `research/pump02_signal_mae.py` and workflow `.github/workflows/pump02-signal-mae.yml` on the research branch. Successful run: https://github.com/MeaAi/mea/actions/runs/47073593040. Artifact `pump02-signal-mae`, ID `15704218238`, SHA-256 `16eb2e4f6d4477addea95ee7a65c9ba51d47597ec81092f0f6209107ad61f06b`.
- Coverage verified: 911/911 symbols, 17,037/17,037 monthly objects, zero failed files; 122,501 signal episodes overall and 11,755 linked to a mechanical pump-threshold event in the preceding 48h.
- Definition: one episode begins on the first hourly candle close where unchanged PUMP-01 watch rule flips false-to-true. Forward MAE is the minimum low on subsequent candles, excluding the signal candle. This is a descriptive price-path analysis, not an executed trade simulation.
- OOS 2026-01 to 2026-10, event-linked subset (4,622 signals): median adverse move was -0.6156% at 1h, -1.2113% at 6h, -1.5082% at 12h, -1.8765% at 24h, -2.2762% at 48h, and -4.5567% at 168h. The worst observed trough was approximately -85.77%; extreme tails may include thin/illiquid or delisted contracts and must not be used as a standalone stop calibration.
- OOS event-linked frequency of forward troughs beyond loss thresholds: after 24h, 17.16% were worse than -5% and 5.34% worse than -10%; after 168h, 47.25% were worse than -5% and 24.77% worse than -10%.
- Important: MAE excludes fees, funding, spread, slippage, liquidation, position sizing, and TP/SL ordering. It does not establish leveraged account PnL or drawdown.
- Registered next experiment in `research/PUMP03_SIGNAL_TP_SL_BACKTEST_PREREG.md` (commit `3db8c8addf10e29e89f920df10ea61ac173cc8b0`). User-requested parameters: 100 USDT initial equity, 70% of current equity margin per trade, 3x leverage, fixed 3% adverse price stop, and take-profit at the TP explicitly supplied by the signal.
- Gate: the recorded PUMP-01 watch rule has no explicit TP price/field. Do not equate the +20/+50/+100/+200% event-study labels with a signal TP without user confirmation. Execution backtest remains pending until TP semantics are clarified. Planned safeguards: next-hour-open entry, isolated-margin accounting, conservative SL-first resolution when TP and SL touch in the same hourly candle, fees/slippage and funding disclosure, hourly mark-to-market account drawdown, and separate development/OOS reporting.
- Research branch only. MEAFLOW72 main SHA `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`, MEAFLOW-52 archive and Fixed13 archive remain untouched.


## PUMP-03 TP20 / SL3 execution backtest — verified result (2026-12-03)

- User-confirmed execution parameters: long-only PUMP-01 watch signal; enter at the next hourly candle open; TP +20% and SL -3% from actual entry fill; 3x leverage; use 70% of current account equity as isolated margin per accepted trade; initial equity 100 USDT; one global position at a time; signals while a position is open are skipped.
- Cost assumptions: taker fee 5 bps per side and adverse slippage 10 bps per side. Funding is omitted. If TP and SL are both touched in one hourly candle, resolve SL first. Hourly adverse-mark DD uses the conservative candle low.
- Workflow run: https://github.com/MeaAi/mea/actions/runs/47080800435 (success). Artifact `pump03-tp20-sl3`, ID `15709115050`, SHA-256 `59f1383f61aefa4d1784a37982432b1076f6f1000100feb8f3a88df575d44c13`. Full historical output downloaded and parsed.
- Coverage: 911/911 symbols; 17,037 monthly archive objects; 0 failed files. 122,500 signal episodes; 418 executed trades; 122,082 signals skipped while the single global position was open.
- Overall result: starting equity 100 USDT; ending equity 0.956753 USDT; net return -99.0432%; hourly adverse-mark maximum drawdown -99.5127%; 418 trades; 59 profitable trades (14.11%); 359 losing trades; profit factor 0.733; gross PnL -86.1015 USDT; net PnL -99.0432 USDT. Exit reasons from the trade ledger: 58 TP, 359 SL, and 1 position force-closed at the end of its symbol's available data. One hourly candle touched both TP and SL and was conservatively resolved as SL.
- Development 2024–2025: 297 trades, 42 profitable (14.14%), net PnL -95.6208 USDT, profit factor 0.7326; exits 42 TP and 255 SL.
- OOS 2026-01 through 2026-10: 121 trades, 17 profitable (14.05%), net PnL -3.4224 USDT, profit factor 0.7434; exits 16 TP, 104 SL and 1 data-end close. The data-end close belongs to the final open position at the end of the available symbol archive.
- Median holding time was 16 hours; maximum 936 hours. The strategy does not use a time stop. A single position can therefore remain open for a long period and block later signals.
- Audit note: the first artifact's summary field `time_exit` incorrectly displayed 0 because its counter compared against a different exit-reason label; the individual trade ledger showed one `TIME_OR_DATA_END` close. Corrected the counter in code commit `0ddcc232c6f8fff39c6cd3ce6a1a34b2a032df14`; a corrected rerun was triggered as workflow run 47088610084. This is a reporting-count correction only; the already verified equity, PnL, DD, win rate and trade rows are unaffected. Update this entry with the corrected artifact ID/digest after that rerun completes.
- Decision: reject PUMP-01 + TP20/SL3 + 3x + 70%-equity margin as a trading configuration. It loses almost all starting capital and fails in both development and OOS. Do not deploy, do not tune it into a new name, and do not promote it. Preserve the negative result as a benchmark.
- Limitations: this is a historical hourly-OHLC simulation, not live fills. Funding, liquidation engine/maintenance-margin tiers, market-impact curve, partial fills and historical executable liquidity are not modelled. The high 70% margin allocation and 3x leverage produce severe compounding drawdown. The one-position rule also skips almost all signal episodes.
- Research branch only. MEAFLOW72 protected main SHA `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`, MEAFLOW-52 archive and Fixed13 archive remain unchanged.


## PUMP-04 — TP10 / SL3 immediate-entry test (2026-12-03)

- Follow-up to PUMP-03: unchanged PUMP-01 signal; 3x isolated assumption; 70% current-equity margin allocation; 100 USDT start; TP +10%; SL -3%.
- Entry timing changed from next hourly open to signal candle close, modeled with 10 bps adverse slippage. Signal uses completed-candle data; entry is at the earliest observable close, not before candle completion. Signal candle's earlier high/low is excluded from TP/SL evaluation.
- Fees/slippage: 5 bps taker fee and 10 bps adverse slippage per side. One global position; signals while open skipped. Funding and liquidation engine omitted.
- Separate branch `research/pump04-tp10-sl3-immediate`; source `research/pump04_tp10_sl3_immediate.py`; preregistration `research/PUMP04_TP10_SL3_IMMEDIATE_PREREG.md`.
- Status: waiting for GitHub Actions run and artifact. No result claimed yet.
- PUMP-03 negative result remains unchanged; MEAFLOW72 main and protected archives remain untouched.


## PUMP-06 — TP +10% price / SL -20% ROE at 3x (RUNNING; 2026-12-03)

- User-requested change from PUMP-05: keep all other assumptions fixed and change only the stop from -60% nominal ROE to -20% nominal ROE.
- Separate branch: `research/pump06-tp10-sl20roe`; source: `research/pump06_tp10price_sl20roe.py`; workflow: `.github/workflows/pump06-tp10-sl20roe.yml`.
- Frozen settings: initial equity 100 USDT; long-only unchanged PUMP-01 first false-to-true hourly-close signal; entry at next hourly candle open with 10 bps adverse slippage; 3x leverage; 70% current-equity margin; TP +10% underlying price; SL -20% nominal ROE, equivalent to -6.6667% underlying price move before fees/funding; one global position, skip signals while open; taker fees 5 bps per side; adverse slippage 10 bps per side; SL-first on ambiguous same-hour TP/SL; no funding, liquidation engine, maintenance tiers, partial fills, market-impact model, or time stop; development 2024–2025 and OOS Jan–Oct 2026.
- GitHub Actions run: https://github.com/MeaAi/mea/actions/runs/47117703591 (run ID 47117703591; status was in progress at log update). The script and workflow are committed on the isolated branch. No result metrics are recorded until the run succeeds and its JSON artifact is inspected.
- Decision pending. Do not compare or accept/reject until output artifact, coverage, and accounting have been checked. MEAFLOW72 main and the MEAFLOW-52 / Fixed13 archives are unchanged.



### PUMP-06 — completed result (2026-12-03; REJECTED)
- Successful GitHub Actions run: [47117703591](https://github.com/MeaAi/mea/actions/runs/47117703591); tested HEAD `0fe33fa2133fd724d31ec30d4297fcd3ae05c69d`; artifact ID `15730222122`; artifact ZIP SHA-256 `a5b680f77b9f9edf536c245dfaddeea4098b00e722c418a4934e441400b2ad17`.
- Settings: initial 100 USDT; unchanged PUMP-01 long-only hourly-close episode signal; next-hour-open entry; 3x; 70% current-equity margin; TP +10% underlying price; SL -20% nominal ROE (= -6.6667% price move before costs); one global position; 5bp taker fee and 10bp adverse slippage per side; SL-first ambiguity; no funding/liquidation engine/maintenance tiers/partial fills/market-impact/time stop; development 2024–25, OOS Jan–Oct 2026.
- Data: 911 symbols listed and with some data; 17,037 monthly objects; **1 failed file** (`IncompleteRead(16983 bytes read, 15784 more expected)`). Therefore coverage is not fully clean and results must be treated as provisional/descriptive, not fully validated.
- Overall: 122,518 signals; 302 executed trades; 122,216 skipped while a position was open. Final equity 0.247204 USDT from 100; net return -99.7528%; hourly adverse-mark max DD -99.9209%; 120 wins / 302 trades (39.74%); PF 0.8361; gross PnL -85.7205 USDT; net PnL -99.7528 USDT; exits 119 TP, 182 SL, 1 data-end.
- Development 2024–25: 230 trades; 91 wins (39.57%); net PnL -98.9991 USDT; PF 0.8365; exits 91 TP / 139 SL.
- OOS Jan–Oct 2026: 72 trades; 29 wins (40.28%); net PnL -0.7537 USDT; PF 0.7421; exits 28 TP / 43 SL / 1 data-end.
- Compared with PUMP-05 (TP +10% price, SL -60% ROE): PUMP-06 improved ending equity from 0.031258 to 0.247204 USDT and max DD from -99.9885% to -99.9209%; executed trades increased 136→302, win rate fell 66.18%→39.74%, PF rose 0.7497→0.8361. Both variants remain catastrophic losses and are rejected. PUMP-06's single failed archive file further weakens confidence; do not promote or deploy.
- Audit: 302 trade rows match reported count; 0 exit-before-entry timestamp anomalies; exit reasons in trade ledger match summary (119 TP, 182 SL, 1 TIME_OR_DATA_END). No ambiguous TP/SL bars in this run. The final data-end close is not a TP win.
- Decision: **PUMP-06 REJECTED**. The tighter ROE stop reduced loss severity slightly relative to PUMP-05, but did not make the signal profitable; OOS PF <1 and net PnL negative. Do not tune/promote this setup on the strength of the small relative improvement.
- Limitations: funding omitted; hourly OHLC cannot establish intrabar ordering; no liquidation engine or maintenance tiers; no market impact/partial fills; historical archive is not proof of executable liquidity; one global position skips signals while occupied. MEAFLOW72 main and protected archives unchanged.
