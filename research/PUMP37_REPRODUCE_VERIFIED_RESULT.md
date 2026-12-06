# PUMP37 verified result — reproducible source reference

Date: 2026-12-06
Branch: `research/pump14-microstructure-sample`

## Canonical code

- HEAD coverage/size audit script that produced the screenshot figures: [research/pump37_spot_basis_head_audit.py](https://github.com/MeaAi/mea/blob/research/pump14-microstructure-sample/research/pump37_spot_basis_head_audit.py)
- HEAD audit Git blob SHA: `2adb8f310e4248b3b34b74fd904ca6e9b888eae7`
- Original HEAD audit run: [47585698301](https://github.com/MeaAi/mea/actions/runs/47585698301); artifact [15960446243](https://github.com/MeaAi/mea/actions/runs/47585698301/artifacts/15960446243)
- Basis calculation script (follow-on exploratory test): [research/pump37_spot_basis_exploratory.py](https://github.com/MeaAi/mea/blob/research/pump14-microstructure-sample/research/pump37_spot_basis_exploratory.py)
- Basis script Git blob SHA: `a0dcb2c5a6dcf582933f2eddad53c8643fbd56bb`
- Original successful basis-test run: [47631027421](https://github.com/MeaAi/mea/actions/runs/47631027421)
- Job: `146023361540` (`spot-head-audit`)
- Output artifact: [pump37-spot-basis-exploratory, artifact 15978934316](https://github.com/MeaAi/mea/actions/runs/47631027421/artifacts/15978934316)

## What the source reproduces

The script reads the frozen PUMP37 anchors, the HEAD audit CSV and the compact PUMP35 baseline. It downloads only approved Spot 5m ZIP/checksum pairs, checks byte size, SHA-256 and ZIP CRC, normalizes 2025+ microsecond timestamps, aligns completed candles with the 10-minute freshness bound, calculates:

`basis_change_3h = ln(F_end/S_end) - ln(F_start/S_start)`

It then compares the fixed candidate `PUMP32_rule AND basis_change_3h > 0` on available-case rows. It writes `basis_rows.csv`, `download_manifest.json`, `summary.json`, and `summary.txt` under `pump37_exploratory_results/`.

## Verified run facts

- HEAD-confirmed Spot ZIPs: 74; combined ZIP bytes: 709,130 (~0.709 MB decimal)
- Available before price validation: 16/24 events and 80/120 controls
- Valid basis rows: 96 (16 events, 80 controls)
- Same-row PUMP32 baseline: 9/16 event hits; 15/80 control alerts
- Candidate: 2/16 event hits (12.5% recall); 11/80 control alerts (13.75% FPR)
- Decision: candidate rejected; it loses 7 baseline event hits to remove 4 control alerts.

## Re-run context

The script expects the workflow to stage:
- `research/PUMP37_BASIS_FUTURES_ANCHORS.csv`
- `pump37_head_source/head_audit.csv` from HEAD-audit artifact `15960446243`
- `pump35_source/analysis/valid_decisions.csv` from compact baseline artifact `15960715339`

Use the original workflow/run configuration as the reproducibility reference. The historical Actions artifact is retained by GitHub according to its artifact retention policy; the source script and this note are committed in the research branch. This is a research-only, available-case exploratory run, not independent validation or live-trading approval.
