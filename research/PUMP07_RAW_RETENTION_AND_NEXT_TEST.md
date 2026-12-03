# PUMP-07 retained archive confirmation and next QA stage (2026-12-03)

## Raw archive retention confirmed
- GitHub Actions run: 47157338729
- Status: success; archive download/QA and artifact upload steps both completed.
- Artifact: `pump07-binance-raw-and-features`
- Artifact ID: 15753020839
- Size: 856,378,936 bytes (~856 MB)
- SHA-256 digest (GitHub artifact archive): 1206d1944d8e4ef6c63ab981b071892e147feacc960782e90e99a33bdfea83da
- Expiration: 2027-03-03 17:00:25 UTC
- Contents uploaded from `research-output/`: original Binance ZIP archives, CHECKSUM files, gzip minute features and `qa_report.json`.
- Source commit/workflow: c0abf8ee940862e0a28acc5afe1f43f59e59ff79; workflow file SHA 77321e550ed46da425170cc04112eab599818ce1.
- The prior run 47155940483 used the old cleanup workflow and is not the retained data source. The new successful run above is the retained artifact.
- Raw data was not committed into the repository and MEAFLOW72/main was not touched.

## What this artifact can and cannot test
This retained sample is BTCUSDT USD-M Futures, May–June 2024. It is adequate for archive/checksum/parser/feature QA and rolling-window warm-up validation. It is not an event-level PUMP-07 predictive test: the recovered PUMP-02 labels show no BTC pump events in this sample period. Do not report prediction, event recall, or profitability from it.

## Immediate next QA
Create a workflow that downloads this artifact by run ID (rather than downloading the Binance archives again), inspects the preserved ZIP/checksum/feature/report files, validates month row counts and feature schema, and checks the rolling p95/p99 readiness transition and 30-day prior-only threshold metadata. Keep raw files intact throughout.
Then build the predictive test on a predeclared stratified symbol/event sample joined to PUMP-02 event/control artifact 15701271584; this will require verified raw aggTrades for selected symbol-months plus at least 30 full prior calendar days. The BTC May–June sample must not be treated as predictive evidence.
