# PUMP44 — feature-blind prospective symbol frame for H4 shadow collection

Date: 2026-12-06  
Branch: `research/pump14-microstructure-sample`  
Status: **FRAME FROZEN / HEAD AUDIT NOT RUN / NO DOWNLOAD**

## Selection basis

PUMP08's pre-registered 16-symbol cohort was selected using four equal-count historical hourly-coverage strata and deterministic SHA-256 symbol ranking, with `feature_values_used: false`. This is used here only as a prospective observation frame, not as PUMP43 outcome evidence. PUMP08 historical event/control labels are not reused because its 24h event definition is not the PUMP32 natural +20%/48h label. PUMP24–PUMP27 development rows and closed PUMP32/PUMP33/PUMP34 holdouts remain excluded.

## Frozen prospective symbol universe

| Coverage stratum | Symbols |
|---|---|
| 1 | FUSDT, ZKJUSDT, MITOUSDT, ZORAUSDT |
| 2 | ZEREBROUSDT, PIPPINUSDT, HIVEUSDT, GPSUSDT |
| 3 | PORTALUSDT, 1000PEPEUSDT, ALICEUSDT, PIXELUSDT |
| 4 | LPTUSDT, STXUSDT, CYBERUSDT, WLDUSDT |

No substitution based on observed H4 feature values or future outcomes is allowed. If a contract is delisted/unavailable, mark unavailable; do not silently replace it.

## Prospective observation rules

- Start only after the frame and feature definitions are frozen. No historical PUMP08 outcomes are pooled into the prospective evaluation.
- Use PUMP32 candidate-gate triggers as event-candidate decision times; label only future maximum high >= +20% within 48h.
- Sample control decision times from eligible symbol-hours independently of subsequent returns, using a deterministic hash of symbol + UTC hour + frozen seed. Exclude hours within 48h of a candidate/event window and enforce symbol/event purging at evaluation.
- Feature inputs: 3 completed UTC days of aggTrades to establish quantity bands; decision-time trailing 6h strictly pre-decision aggTrades for small-quantity inter-arrival CV. No post-decision trade may enter a predictor.
- Persist source timestamp, trade timestamp, quantity, decision timestamp, archive checksum, coverage/missingness and feature calculation version. Insufficient trade counts/gaps are NA, not zero.
- Store future 24h/48h price paths only for labels; never expose them to feature generation or sampling.

## Immediate bounded audit

Next action is a HEAD-only audit for the frozen 16 symbols over the three completed UTC days before the prospective start plus the start-day partial archive (4 archive dates per symbol; 64 symbol/day keys maximum). Record HTTP status, Content-Length, checksum-sidecar status, exact total bytes, and unknown sizes. Do not download any ZIP bodies. Hard stop if total exceeds 100,000,000 bytes or any required archive is missing/unknown; report the exact shortfall/size before requesting any cap change.

## Evaluation and promotion

The PUMP39 gate remains unchanged: at least 30 independent OOS events and 150 controls; chronological evaluation; symbol/event purging; OOS Top-5 precision at least 1.5x the PUMP32 candidate base rate; positive lift in every chronological slice; report false alerts per coin-day. No score, weights, threshold tuning, scanner modification, alerting or trading before this gate passes.

## Decision

**PUMP44 = PROSPECTIVE FRAME FROZEN / NOT YET COLLECTING.** This is a new forward-only sample frame, not a retrospective backtest. The 16 symbols are frozen solely from a prior feature-blind coverage-stratified cohort; PUMP08 labels and all PUMP24–PUMP27/PUMP32–34 rows remain excluded. No workflow deployed and no market data downloaded.
