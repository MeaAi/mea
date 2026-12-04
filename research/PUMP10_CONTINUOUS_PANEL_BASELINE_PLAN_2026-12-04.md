# PUMP-10 — continuous panel data QA and first baseline rules

Date: 2026-12-04
Branch: research/pump07-early-accumulation
Status: IMPLEMENTED; corrected workflow run pending
MEAFLOW72: untouched

## Objective

Move from sparse event/control windows to a continuous four-symbol panel. First validate the minute data and then measure whether predeclared, past-only accumulation-context features distinguish future upside jumps while controlling false alerts per coin-day.

## Frozen data scope

- Binance Vision USD-M Futures daily 1m klines only.
- FUSDT from 2025-06-18 (contract launch day, partial UTC day); ZEREBROUSDT from 2025-01-02 (partial first UTC day); PORTALUSDT and LPTUSDT from 2025-01-01.
- Through 2026-12-03 inclusive.
- 2,639 post-listing daily ZIP archives; expected compressed total from HEAD metadata 127,939,362 bytes.
- Download only to ephemeral GitHub Actions runner storage. No raw ZIPs committed to Git. Retain compact derived CSV and QA outputs as a 30-day Actions artifact.
- Verify each ZIP against its matching .CHECKSUM before parsing.
- Require chronological unique minute timestamps and 60-second continuity within and across archive boundaries. Missing data are not zero-filled.
- First listing UTC day is partial and flagged; it is not treated as a full 24h session.

## First predeclared exploratory rules

Hourly bars are aggregated from validated 1m klines. Features use only current and prior observations; rolling baselines are shifted so the current hour cannot influence its own threshold.

- volume_p95: trailing 6h quote volume is at/above the prior 720-hour rolling 95th percentile of trailing 6h quote volume.
- decline15: close is at least 15% below the trailing 7-day high.
- decline30: close is at least 30% below the trailing 30-day high.
- decline15_volume_p95: decline15 AND volume_p95.
- decline30_volume_p95: decline30 AND volume_p95.
- decline15_recovery_volume: decline15 AND 6h return in [-2%, +5%] AND volume_p95.

These are transparent diagnostic rules, not fitted ML models. They are not the previously rejected OBI/OFI, whale imbalance, or PUMP-08 P95 notional-share test: the tested variable here is rolling 6h quote-volume level conditional on price drawdown context.

## Labels and evaluation

- At each hourly close, future maximum high over the next 6, 12, 24 and 48 hours is compared with that close; label is positive at +20%.
- The current hour is excluded from the future label. Future labels are shifted to align with the prediction timestamp.
- A 24-hour per-symbol cooldown suppresses repeated hourly pings.
- Report alerts, true/false alerts, precision, false alerts per coin-day, and positive-hour counts.
- 2025 is exploratory; 2026 is a chronological temporal holdout. Past-only rolling baselines may use earlier observations from 2025.
- The four-symbol panel is small and selected from coverage strata; 2026 is not untouched OOS in the broader project because earlier anchors from 2026 were examined. Do not claim confirmatory universe-wide performance.
- Overlapping positive hours are not independent pump events. These initial metrics are a screening diagnostic; event-level clustering and confidence intervals are a later gate.

## Workflow / execution history

- Workflow: .github/workflows/pump10-download-qa-baseline.yml.
- Script: research/pump10_download_qa_baseline.py.
- Two initial runs failed immediately due to CSV header/schema assumptions. A subsequent parser correction aligned with Binance Vision column names and corrected future-label alignment. These failed runs downloaded no meaningful dataset and are not counted as experiments.
- Current corrected run: https://github.com/MeaAi/mea/actions/runs/47412547730, status pending at plan creation.

## Decision gates

1. PASS only if all 2,639 post-listing ZIPs checksum-verify and minute continuity is exact (with only documented partial first listing days).
2. If QA fails, stop and repair data handling; do not calculate performance metrics on a broken panel.
3. If QA passes, inspect 2025 exploratory and 2026 temporal-holdout metrics. No threshold tuning on the holdout.
4. Any apparently useful rule requires event-level de-duplication, lead-time analysis, uncertainty estimates, and later validation on a broader pre-registered symbol set before promotion.

No live trading, no leverage simulation, no additional data source, no raw archive committed, no existing artifact deleted.