# PUMP42 — H4 aggTrades archive audit result (2026-12-06)

## Result
GitHub Actions run: 47661870111 (success).
Artifact: 15993411543, `pump42-h4-head-audit.zip` (9,945 bytes).
Manifest: 811 unique symbol/day archive keys for 35 frozen PUMP32 candidates (15 events, 20 controls).
HEAD availability: 811/811 HTTP 200; zero missing/unavailable archives.
Total compressed archive size: 577,699,337 bytes = 577.699 MB (decimal; ~550.9 MiB).
The predeclared acquisition cap was 100,000,000 bytes. Therefore decision = **BLOCK DOWNLOAD: 5.78x cap**.
No aggTrades ZIP body was downloaded; market-data download in this stage = 0 bytes. Only the 9.9 KB audit artifact was downloaded.

## Interpretation
The original 30-day H4 hypothesis is technically source-covered, but the full daily-archive request is not a small download. Do not silently weaken the 30-day protocol or download 578 MB. A shorter lookback (e.g. 3 or 7 days) would be a different, explicitly versioned hypothesis and needs a separate size audit and result label; it must not be presented as the original PUMP09 30-day test.

## Decision
Status: **AUDIT COMPLETE / FULL 30-DAY DATA COVERAGE COMPLETE / DOWNLOAD BLOCKED BY SIZE / FEATURE TEST NOT RUN**.
Next step requires explicit choice: approve ~578 MB compressed raw aggTrades data, or authorize a separately logged shorter-lookback variant. No raw data deleted; none acquired here.
No ranking/live scanner changes; PUMP32 unchanged; PUMP38/PUMP40 NO PROMOTION; closed holdouts untouched; MEAFLOW72/default branch untouched; no trades/orders.
