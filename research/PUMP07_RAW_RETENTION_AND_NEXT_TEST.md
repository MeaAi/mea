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


## Repository and Actions storage audit (2026-12-03, paginated GitHub API inventory)
- Repository API `size`: 12,447 KB (GitHub's repository-size field; approximately 12.16 MiB). This is not the account-wide storage quota.
- Actions artifacts: all 253 listed artifacts are currently unexpired; combined `size_in_bytes`: 877,594,110 bytes (~877.59 MB / 836.94 MiB) for this repository.
- Largest artifact is `pump07-binance-raw-and-features` (ID 15753020839): 856,378,936 bytes, approximately 97.58% of the listed Actions artifact bytes. The remaining 252 artifacts account for about 21.22 MB.
- This inventory covers the repository's Actions artifacts, not other repositories, Git LFS, packages, or the user's account-wide billing quota. The connected GitHub read interface does not expose that account-wide quota/remaining-space value.
- Storage decision: do not upload another raw-data artifact or duplicate the existing BTC May–June artifact. Reuse it for QA. Any future predictive run must upload compact feature windows and a small report only; raw archives stay ephemeral unless a specific retention need is justified. Do not delete existing artifacts without explicit approval.

## Latest QA status and label-sample audit (2026-12-03)
- Parser/unit workflow run 47163993653: success; compile and synthetic parser tests passed.
- Retained-artifact replay QA run 47163993610: success; it downloaded the retained artifact (no market-data re-download) and passed archive/checksum/feature metadata validation.
- Recovered PUMP-02 label artifact 15701271584 was re-opened for sample planning: 33,108 event rows and 59,688 matched-control rows. The rows are mechanical threshold-crossing labels, not curated pump episodes.
- For the 24h horizon, the +20% label has 10,530 events across 728 symbols; +50% has 1,924 events across 556 symbols; +100% has 463 events across 276 symbols. The BTC May–June 2024 retained sample has no BTC events and only two ETH plus two SOL events, so it remains parser QA only.
- Next step is a predeclared, stratified event/control sample and exact symbol-month partition manifest, including the full prior 30 calendar days plus feature lead windows. Do not start any new Binance download until that manifest and a conservative byte estimate are reviewed. No predictive PUMP-07 result exists yet.


## PUMP-07 pilot sample narrowed for immediate execution (2026-12-03)
To prevent a 150+ partition download, the first predictive pilot is deliberately limited to 3 symbols with repeated 24h +20% events and matched controls, covering 2025 and 2026. This is a pilot only, not universe-wide evidence.

- Selected symbols: MAVIAUSDT, WIFUSDT, 1000RATSUSDT.
- Event anchors: 6 total (one per symbol/year, 2025 and 2026).
- Matched controls: 6 total (one deterministic median control per selected event).
- Unique symbol-month partitions required: 26, including 78 calendar days before each event/control anchor. The 78-day window covers the 48h lead-time features plus the 30-day prior-only size threshold history and calendar readiness.
- Event anchors UTC:
  - MAVIAUSDT: 2025-09-11 10:00; 2026-02-26 12:00
  - WIFUSDT: 2025-02-14 10:00; 2026-01-04 13:00
  - 1000RATSUSDT: 2025-02-04 01:00; 2026-04-15 20:00
- Control anchors UTC:
  - MAVIAUSDT: 2025-07-24 06:00; 2026-02-12 08:00
  - WIFUSDT: 2025-02-21 16:00; 2026-01-18 23:00
  - 1000RATSUSDT: 2025-01-22 12:00; 2026-05-02 01:00
- This sample was selected from PUMP-02 event rows only where a matched control exists. One control per event was selected to reduce data volume. The selected controls are matched records from PUMP-02, not arbitrary negative labels.
- Required symbol-month pairs:
  - MAVIAUSDT: 2025-05, 2025-06, 2025-07, 2025-08, 2025-09, 2025-11, 2025-12, 2026-01, 2026-02
  - WIFUSDT: 2024-11, 2024-12, 2025-01, 2025-02, 2025-10, 2025-11, 2025-12, 2026-01
  - 1000RATSUSDT: 2024-11, 2024-12, 2025-01, 2025-02, 2026-01, 2026-02, 2026-03, 2026-04, 2026-05
- Download has NOT started. Next action: obtain exact remote archive size/availability metadata for these 26 pairs, then use a one-symbol/month-bounded extension of the existing pipeline. Do not retain raw archives in Git or upload another ~856 MB artifact. The output should be compact event/control feature windows and QA metadata only.
