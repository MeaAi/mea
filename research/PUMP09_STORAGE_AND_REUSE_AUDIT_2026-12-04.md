# PUMP-09 storage and reuse audit — 2026-12-04

Branch: `research/pump07-early-accumulation`
Scope: GitHub Actions artifact inventory and existing-data reuse policy. No market archive downloaded or deleted. MEAFLOW72 untouched.

## Actions artifact inventory

A paginated GitHub Actions artifact listing was read across three pages.

| Measure | Result |
|---|---:|
| Listed artifacts | 277 |
| Combined artifact bytes | 2,657,492,190 bytes |
| Decimal size | 2.657 GB |
| Binary size | 2.475 GiB |
| Large PUMP-07 raw+features artifacts | 3 |
| Combined size of those three artifacts | 2,569,247,232 bytes (~2.569 GB) |

The three large artifacts are:
- `pump07-binance-raw-and-features`, ID `15753020839`, 856,378,936 bytes, run `47157338729`.
- `pump07-binance-raw-and-features`, ID `15764460338`, 856,434,148 bytes, run `47181674384`.
- `pump07-binance-raw-and-features`, ID `15761619900`, 856,434,148 bytes, run `47181750143`.

Together they account for about 96.7% of the currently listed Actions artifact bytes. All three were listed as unexpired at audit time. This is Actions artifact storage, not the normal Git repository size and not a full account-wide quota reading.

## Reuse and storage decision

1. Do not create another copy of the 856 MB PUMP-07 raw+features artifact.
2. Reuse an existing retained artifact when raw archive access is genuinely required; prefer the earliest valid copy for reproducibility unless a later copy is specifically needed.
3. Do not delete any existing artifact without explicit user approval.
4. New experiments should retain only compact feature outputs, manifests, QA summaries and Markdown reports. Raw ZIPs should remain ephemeral after checksum validation unless retention is specifically justified.
5. Before any new market-data download, record exact source files/date range, HEAD Content-Length total, expected compressed bytes, extraction/runtime estimate, and why existing data cannot answer the question.
6. Prefer a small schema-inspection sample before any multi-day extraction. Stop if schema/timestamp/publication semantics fail validation.
7. Do not start the previously estimated 3.350 GB PUMP-08 extraction; its P95 hypothesis was later rejected and must not be repeated.

## Current research consequence

The retained PUMP-07 compact artifact (3.38 MB) supports only event/control-window descriptions, not continuous coin-day false-alert evaluation. PUMP-02 label artifact supports labels, not predictor features. Stage 0 OI/metrics/funding checks are metadata-only; they do not establish field schema or point-in-time availability. Therefore no new prediction test is justified from the currently verified compact feature rows.

Next low-cost step: use the existing Stage 0 inventory and source documentation to identify the single smallest metrics/funding schema sample and its exact byte size. Do not download market archives as part of this step. Any sample extraction must be separately recorded with its actual byte count and QA.

## Status

- Actions artifact inventory: PASS (277 artifacts enumerated across three pages).
- Duplicate large-artifact finding: PASS (three ~856 MB copies identified).
- Market archive downloads in this audit: 0.
- Artifact deletion: 0.
- Prediction experiment: not run.
- MEAFLOW72: untouched.
