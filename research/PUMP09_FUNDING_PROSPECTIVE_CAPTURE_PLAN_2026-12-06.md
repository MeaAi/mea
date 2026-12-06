# PUMP-09 H2 — Prospective funding-rate capture protocol

Date: 2026-12-06  
Branch: `research/pump14-microstructure-sample`  
Status: **PROTOCOL ONLY — no collector deployed, no data collected, no live trading**

## Objective

Determine whether settled USD-M funding-rate context adds point-in-time information to PUMP early-warning research. Historical monthly archives cannot be joined as if their entire contents were available at each row timestamp. This protocol builds an auditable receive-time record before attempting any predictor.

## Source facts and limits

- Binance Public Data README: daily archives become available the next day; monthly archives become available on the first Monday of the month. FundingRate is monthly. Monthly ZIPs are retrospective and must not be treated as live inputs at their internal settlement timestamps.
- USD-M REST `GET /fapi/v1/fundingRate` returns `fundingTime`, `fundingRate`, and associated `markPrice`. The public documentation reviewed does not specify an exact first-publication latency guarantee.
- Public issue #519 asks whether archive `calc_time/last_funding_rate` map to REST `fundingTime/fundingRate`, and whether `funding_interval_hours` describes the interval ending or beginning at settlement. Do not assume the mapping without verification.
- Public issue #500 reports funding archive rows beyond announced contract settlement for several migrated symbols. Exclude rows after verified contract cessation/settlement; do not treat them as valid tradable history.
- The existing Stage 0 funding HEAD sample was 23 archive/checksum pairs, 35,376 compressed bytes total. This is only availability metadata, not a verified point-in-time dataset.

## Capture design (requires separate user approval before deployment)

1. **Universe:** freeze a versioned, timestamped list of eligible USD-M USDT perpetual symbols. Preserve symbol incarnation/listing/settlement boundaries. Do not silently add currently listed symbols to historical periods.
2. **Poll:** query only the latest settled funding records, with a bounded request schedule and explicit rate-limit budget. A proposed pilot is 30–50 symbols, polling every 5 minutes; expand only after observing response size, endpoint weight, and errors. This is a prospective data logger, not an alert or trading bot.
3. **Store every response:** UTC local receive timestamp (monotonic and wall clock), request start/end, HTTP status, endpoint/parameters, exchange `fundingTime`, raw `fundingRate`, raw `markPrice`, symbol, response hash, collector version, and any retry/error. Never overwrite a previous observation; deduplicate only by exact symbol + fundingTime + raw payload hash.
4. **Verify settlement mapping:** compare newly observed REST rows with the corresponding monthly archive after it is published. Record row-level equality, archive revision/checksum, and publication lag. Treat archive-only rows as unavailable until their actual receive time.
5. **Causal feature rule:** at decision timestamp (t), use only records whose local receive time is strictly <= (t), and whose fundingTime is <= (t). Do not forward-fill across a missing poll or symbol boundary. A funding value becomes eligible only after it was observed by the collector.
6. **Warm-up:** require at least 30 days of continuously received settled records for a per-symbol historical percentile; before then, report raw latest settled funding only, not a percentile/z-score. No retrospective backfill counts toward live-availability warm-up.
7. **QA:** report poll coverage, response latency, missed settlements, symbol-level missingness, archive agreement, post-settlement contract rows, clock drift, and exact received-at distribution.
8. **Evaluation:** once enough prospective event/control anchors exist, freeze one candidate rule and compare on the same rows against PUMP32 and simple volume/volatility/momentum baselines. Use only development data; keep PUMP32/PUMP33/PUMP34 holdouts closed. No threshold sweep or live alerting.

## Acceptance gate

Funding H2 remains **BLOCKED** until:
- receive-time capture is continuous and independently auditable;
- REST/archive settlement mapping is verified;
- first-observed latency is measured rather than assumed;
- at least 30 days of causal warm-up exists for percentile features;
- event/control coverage and false alerts per coin-day can be measured.

No collector or workflow is created/deployed by this protocol. No API polling, market ZIP download, feature computation, or trading action occurred.
