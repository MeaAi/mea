# PUMP-09 H5 jump-clustering diagnostic — exploratory results

Date: 2026-12-04  
Branch: `research/pump07-early-accumulation`  
Plan: `PUMP09_H5_JUMP_CLUSTERING_DIAGNOSTIC_PLAN_2026-12-04.md`  
Artifact reused: PUMP-07 compact feature artifact `15772106813` (3,381,675 bytes)  
Status: **COMPLETED EXPLORATORY DIAGNOSTIC — NOT A VALIDATED SIGNAL**  
MEAFLOW72: untouched

## 1. Data and QA

- Reused the existing compact artifact only; no new market archive was downloaded.
- Downloaded ZIP SHA-256: `f52b560c54fb7a8aa66117f0efa441525e75a966262acf60a4f4e473581be5ae`. No previously registered expected digest for this ZIP was available for an independent digest-to-digest comparison; ZIP integrity and internal QA/schema were checked during extraction.
- 16/16 windows present; 4 symbols; 8 event/control comparisons (one event and one control per symbol-year); 46,080 total 1m rows.
- Every window contains exactly 2,880 unique minute timestamps.
- Every first timestamp is exactly 48h before its anchor; the last candle closes exactly at the anchor. All features use only candles strictly before the anchor.
- No timestamp gaps or duplicate minute rows were found in these windows.
- Primary 6h feature has 360/360 valid scale observations in every window; 1h/12h/24h features also have complete scoring-window scale coverage.
- Robust scale was calculated from the preceding 360 completed 1m returns only (rolling median absolute deviation × 1.4826); jump threshold was 3× that scale. No forward observations were used.

## 2. Primary endpoint: 6h jump intensity

Jump intensity = count of 1m returns with absolute return greater than 3× trailing robust scale, divided by 360 valid minutes.

| Symbol | Year | Event jumps | Control jumps | Event intensity | Control intensity | Event − control |
|---|---:|---:|---:|---:|---:|---:|
| CATIUSDT | 2025 | 35 | 11 | 0.09722 | 0.03056 | +0.06667 |
| CATIUSDT | 2026 | 54 | 19 | 0.15000 | 0.05278 | +0.09722 |
| MUBARAKUSDT | 2025 | 33 | 19 | 0.09167 | 0.05278 | +0.03889 |
| MUBARAKUSDT | 2026 | 23 | 35 | 0.06389 | 0.09722 | -0.03333 |
| THETAUSDT | 2025 | 19 | 12 | 0.05278 | 0.03333 | +0.01944 |
| THETAUSDT | 2026 | 51 | 20 | 0.14167 | 0.05556 | +0.08611 |
| USELESSUSDT | 2025 | 8 | 9 | 0.02222 | 0.02500 | -0.00278 |
| USELESSUSDT | 2026 | 6 | 22 | 0.01667 | 0.06111 | -0.04444 |

Summary:
- Event intensity higher in 5/8 comparisons.
- Median paired difference: +0.02917 jumps/minute.
- Exact two-sided sign-test p-value: 0.7266 (descriptive; tiny sample).
- Direction is not consistent across symbols: both USELESS comparisons are negative, and MUBARAK 2026 is negative.

## 3. Secondary horizon checks

| Scoring horizon | Event higher | Median paired difference (jumps/min) | Exact two-sided sign-test p |
|---|---:|---:|---:|
| 1h | 4/8 | +0.01667 | 1.0000 |
| 6h (primary) | 5/8 | +0.02917 | 0.7266 |
| 12h | 5/8 | +0.01597 | 0.7266 |
| 24h | 4/8 | -0.00208 | 1.0000 |

No horizon shows a stable, statistically persuasive paired direction. The longer 24h window is effectively neutral in this sample.

## 4. Acceleration and directional diagnostics

The final-1h versus preceding-5h jump-intensity ratio is unstable when the preceding-5h jump count is zero or very small. It is retained as descriptive only and is not considered a reliable candidate from this sample. Directional asymmetry and absolute-return concentration likewise remain secondary; they are not promoted or threshold-tuned.

## 5. Decision

**H5 jump clustering is NOT validated as an early-warning signal.** The primary endpoint is higher in only 5/8 matched comparisons, the exact sign-test result is weak, and the effect is not consistent across symbols. This sample is too small and selected to estimate false alerts per coin-day.

Do not use this feature as a live alert and do not tune thresholds on these same anchors. H5 may remain a descriptive price-activity diagnostic, but it does not justify new data downloads or a model build at this stage.

## 6. Next research decision

- Keep PUMP-08 P95, OFI/OBI, simple imbalance and whale branches excluded.
- Do not repeat this H5 calculation under alternate thresholds on the same 16 anchors.
- The next defensible route toward a genuine early-warning test is to establish continuous coin-day coverage for a frozen universe and point-in-time labels, then test a genuinely distinct feature family. Historical OI/funding remains blocked until archive schema, timestamp semantics and first-publication availability are validated.
- No further market ZIP download is proposed in this result. MEAFLOW72 remains unchanged.
