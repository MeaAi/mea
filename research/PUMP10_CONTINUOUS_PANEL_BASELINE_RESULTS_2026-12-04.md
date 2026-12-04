# PUMP-10 continuous panel — QA and first rule metrics (2026-12-04)

## Run and artifact
- Branch: `research/pump07-early-accumulation`
- GitHub Actions run: [47412547730](https://github.com/MeaAi/mea/actions/runs/47412547730), success.
- Artifact: `pump10-continuous-panel-qa-baseline`, ID `15884941676`, 9,903,208 bytes; expires 2027-01-03.
- Source: Binance Vision USD-M Futures daily 1m klines; symbols FUSDT, ZEREBROUSDT, PORTALUSDT, LPTUSDT; through 2026-12-03.
- Downloaded 2,639 ZIPs / 127,939,362 compressed bytes (~127.94 MB); all 2,639 SHA256 checks passed.
- 3,798,555 minute rows; 0 missing hourly bars. FUSDT and ZEREBROUSDT first UTC days are partial due to listing time. QA status PASS.
- Raw ZIPs were ephemeral on Actions runner and were not committed. Derived artifact contains QA JSON, archive manifest, hourly features, and rule metrics.

## Frozen diagnostic
Hourly future maximum high >= +20% from current close over 6/12/24/48h; current bar excluded. Past-only rolling features and 24h per-symbol cooldown. 2025 exploratory; 2026 chronological temporal holdout, but **not untouched confirmatory OOS** because prior 2026 anchors were examined. These are hourly alert-level metrics, not independent pump-event recall.

## 48h horizon results
| Split | Rule | Alerts | True | False | Precision | False alerts / coin-day |
|---|---|---:|---:|---:|---:|---:|
| 2025 exploratory | volume_p95 | 146 | 42 | 104 | 28.8% | 0.081 |
| 2025 exploratory | decline15_volume_p95 | 75 | 24 | 51 | 32.0% | 0.040 |
| 2025 exploratory | decline15_recovery_volume | 44 | 13 | 31 | 29.5% | 0.024 |
| 2026 temporal holdout | volume_p95 | 169 | 31 | 138 | 18.3% | 0.103 |
| 2026 temporal holdout | decline15_volume_p95 | 65 | 17 | 48 | 26.2% | 0.036 |
| 2026 temporal holdout | decline30_volume_p95 | 46 | 8 | 38 | 17.4% | 0.028 |
| 2026 temporal holdout | decline15_recovery_volume | 38 | 10 | 28 | 26.3% | 0.021 |

## 2026 24h horizon
- `decline15_recovery_volume`: 38 alerts, 8 true, 30 false; precision 21.1%; false alerts 0.022/coin-day.
- `decline15_volume_p95`: 65 alerts, 11 true, 54 false; precision 16.9%; false alerts 0.040/coin-day.
- `volume_p95`: 169 alerts, 19 true, 150 false; precision 11.2%; false alerts 0.112/coin-day.

## Interpretation / decision
- Plain drawdown rules generate hundreds of alerts and very high false-alert rates; not suitable as standalone warning.
- Combining drawdown with high volume reduces alerts substantially. The recovery-band variant has the lowest false alerts per coin-day in 2026 and comparable 48h precision to decline15+volume p95.
- However, precision remains around 26% at 48h in 2026, meaning roughly three of four alerts are false under this label. Do not promote as a live signal or claim pump-event recall.
- 2025 results are exploratory; 2026 is temporal holdout but not fully untouched OOS. No threshold tuning was performed.
- Next required analysis: fixed event-level clustering/de-duplication of overlapping positive label hours, alert-to-event coverage and lead-time distribution, then uncertainty intervals. This is a metric-definition follow-up using the existing artifact, not new market-data download or rule tuning.
- Decision: **QA PASS; preliminary rule screen completed; no validated early-warning model yet.**
- MEAFLOW72 untouched; no raw data/artifact deleted.
