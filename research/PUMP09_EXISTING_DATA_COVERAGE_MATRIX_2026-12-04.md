# PUMP-09 existing-data coverage matrix — 2026-12-04

Branch: `research/pump07-early-accumulation`  
Purpose: decide which PUMP-09 feature families can be explored using already-retained data, without downloading new market archives.  
MEAFLOW72: untouched.

## Verified retained sources

| Source | Exact retained coverage | What it can support | What it cannot support |
|---|---|---|---|
| PUMP-07 compact artifact `15772106813` | 4 symbols; 8 matched event/control pairs; 16 anchors; 48h each; 2,880 rows/window; 46,080 rows total; QA complete | Event-window price/volume and existing trade descriptors; descriptive QA | Continuous coin-day alert rate; broad universe; independent OOS; historical OI/funding |
| PUMP-07 compact columns | OHLC, base/quote volume, trade count, aggTrade buy/sell counts and quote/base, p95/p99 tail summaries | Coverage verification and exploratory descriptions | Medium/small size-band distribution or inter-arrival/burstiness; raw trade-level recomputation |
| PUMP-08 feature artifact `15782616175` | Existing inspected 16-symbol/32-pair/64-anchor P95 validation; artifact available until 2027-01-02 | Reuse documented FAILED P95 result and its QA | Fresh confirmation or renamed P95 test; untouched OOS |
| PUMP-08 kline baseline artifact `15782808208` | Existing compact baseline output; 7,927 bytes; artifact available until 2027-01-02 | Reuse prior baseline result after content check | Continuous coin-day panel unless artifact explicitly contains it |
| PUMP-09 Stage 0 inventory `15793415151` | 737 archive/checksum pairs; 734 accessible, 3 missing; 22.29 MB known compressed bytes across daily+monthly spot inventory | Archive existence/byte feasibility | Actual CSV schema, timestamp semantics, candle completeness, point-in-time feature values |
| Tracked `ETHUSDT_5m.csv` | 23,808,806 bytes in repository | ETH-only historical price/volatility diagnostics if timestamp/range validated | Broad cross-coin panel or event/control matched coverage by itself |
| PUMP-02 label artifact `15701271584` | 911 symbols; 2024-01–2026-10; 33,108 events and 59,688 controls | Event/control labels and anchor selection | Candidate predictor values; continuous non-event coin-day features |

## Feature-family decision

| PUMP-09 hypothesis | Existing coverage | Decision |
|---|---|---|
| H1 OI build-up / price compression | No retained historical OI/metrics feature panel identified; Stage 0 is HEAD-only | BLOCKED; schema, units, timestamp and publication availability unresolved |
| H2 funding/premium/crowding | No retained funding/premium feature rows identified | BLOCKED; archive schema/point-in-time availability not validated |
| H3 cross-coin/spot-futures discovery | Kline event windows + ETH 5m file; no verified continuous, aligned multi-coin panel | Limited exploratory price diagnostics only; no broad propagation test |
| H4 trade-size distribution | Existing compact artifact has only p95/p99 tail summaries; no retained raw trades or medium/small bands/interarrival series | Do not rerun failed p95/OFI/whale/imbalance families; new H4 implementation requires a separately approved data acquisition plan |
| H5 jump clustering | 1m kline rows exist in 16 event/control windows | Descriptive event-window diagnostics only; no false-alert/coin-day evaluation |

## Coverage rules

1. Feature-specific cohorts are allowed; missing symbols or sources do not invalidate unrelated features.
2. Missing values remain null/excluded, never zero-filled.
3. Report coverage by symbol, timestamp, source and feature; include post-exclusion event/control counts.
4. Event-window continuity is not continuous coin-day coverage.
5. PUMP-08 inspected anchors are not untouched OOS.
6. No new market archive download/extraction is authorized by this matrix.

## Next action

Reuse existing event-window outputs for QA and descriptive checks. If pursuing H1/H2, request approval for the smallest schema-inspection sample only after reporting exact source files, expected compressed bytes, and why existing artifacts cannot answer the question. Do not proceed to a prediction test until point-in-time data validity passes.
