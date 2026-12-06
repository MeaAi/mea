# PUMP52 — Rose-style price-structure backtest (2026-12-06)

Branch: `research/pump14-microstructure-sample`  
Input artifact: PUMP10 continuous panel QA baseline, artifact `15884941676`  
Input ZIP: 9,903,208 bytes; extracted hourly feature CSV: 28,875,466 bytes  
No new market data downloaded. No raw data committed.

## Data coverage and limitation

The existing panel contains 63,310 hourly rows / 2,635 complete daily coin-bars across four symbols:
- FUSDT: 2025-06-19 to 2026-12-03 (533 complete days; shorter history)
- LPTUSDT: 2025-01-02 to 2026-12-03 (701 days)
- PORTALUSDT: 2025-01-02 to 2026-12-03 (701 days)
- ZEREBROUSDT: 2025-01-03 to 2026-12-03 (700 days)

The raw panel's QA had 3,798,555 minute rows and 2,639 checksum-verified daily archives. This test aggregates only complete 24-hour daily bars from the existing hourly panel. 180–600 day base windows are available only for the older symbols and are not available for FUSDT at the longest horizons.

Target: after the completed daily close, did the maximum high in the next 48 hours reach +20%? Positive daily labels are overlapping observations, not independent pump episodes. There are 239 positive days and 2,396 negative days in the 2,635-row daily panel (9.07% positive-day base rate).

## Fixed definitions

- Daily resistance breakout: completed daily close strictly above the maximum high of the prior 20 completed daily bars.
- Trend filters: close above daily EMA25; optional additional close above daily EMA200.
- Retest variant: after a breakout, within the next five completed daily bars, low revisits within +1% of the breakout level, close remains at least 0.5% above it, and close remains above EMA25.
- Base-compression diagnostics: trailing 30d or 60d high/low range width capped at 70%; longer 180/365/500/600-day ranges were audited separately.
- Signals use a 48-hour per-symbol cooldown to reduce overlapping 48-hour outcome windows.
- No threshold sweep was performed to optimize target labels. The variants above are fixed diagnostics; because several variants were inspected on this same four-symbol panel, this is exploratory and not an independent OOS validation.

## Main result

| Rule | Signals | +20% within 48h | Precision | Recall of positive days | Control FPR |
|---|---:|---:|---:|---:|---:|
| 20d breakout + close above EMA25 | 36 | 13 | 36.11% | 5.44% | 0.960% |
| **20d breakout + close above EMA25 and EMA200** | **15** | **7** | **46.67%** | **2.93%** | **0.334%** |
| Breakout + 30d range width <=70% | 11 | 2 | 18.18% | 0.84% | 0.376% |
| Breakout + 60d range width <=70% | 7 | 2 | 28.57% | 0.84% | 0.209% |
| 20d breakout then 5d retest + EMA25 | 22 | 4 | 18.18% | 1.67% | 0.751% |

The strongest fixed candidate in this audit is **daily close > prior 20-day high + close > daily EMA25 + close > daily EMA200**. Across the whole panel it produced 15 signals, 7 target hits and 8 false alerts (46.67% precision). The unfiltered 20d breakout + EMA25 generated more hits (13) but 36 signals and 23 false alerts.

The retest condition did not improve this dataset: it fell to 4/22 (18.18%). Base compression filters also reduced hits disproportionately. 365/500/600-day compression filters produced no breakout candidates in this panel; this does not disprove the long-base concept, because the four-symbol sample is small and the resistance definition is deliberately strict.

## Temporal breakdown of the best candidate

Using the 48h cooldown:
- 2025 exploratory: 4 signals, 2 hits (50.0%).
- 2026 temporal slice: 11 signals, 5 hits (45.45%).

2026 daily baseline positive-day rate was 107/1,348 = 7.94%. The candidate's 2026 precision was 45.45% (5/11), with 6 false alerts / 1,348 coin-days = 0.00445 false alerts per coin-day. The 2026 PUMP10 reference rule `decline15_recovery_volume` recorded 10/38 precision 26.32% and 28 false alerts / 1,340.17 coin-days = 0.02089 false alerts per coin-day. This is a directional reference only: the PUMP10 rule used a 24h cooldown, while PUMP52 uses 48h; and the PUMP52 candidate/variants were inspected on the same panel, so 2026 is not untouched OOS after this analysis.

The best candidate's 2026 hits were spread across PORTALUSDT (2) and ZEREBROUSDT (3); 2025 hits were FUSDT (2). Symbol concentration and small n remain material risks.

## What did not help

- Breakout followed by a five-day retest was weaker than breakout-close entry.
- Adding 4h EMA25 proximity within ±3% reduced the breakout candidate to only 2 signals and 0 hits; 4h EMA25 rising over 24h did not improve the base candidate.
- 30d/60d compression filters reduced precision to 18.18% / 28.57%; long 180–600d filters were too sparse or empty.
- Daily EMA200 was the only simple tested filter that improved precision while reducing alert count.

## Decision

**PUMP52 shows a promising development candidate, not a validated signal.** Keep it separate from PUMP32 and do not merge into the live scanner. Do not tune thresholds on this panel. The exact next validation must use a broad, point-in-time eligible coin universe with delisted symbols retained, chronological event-level splits, and symbol/event purge; include BTC-relative strength and market-cap/liquidity strata when reliable data are available. The current four-symbol panel cannot test BTC-relative rank robustly (no BTC reference series in this artifact).

No OI/funding was added because PUMP09's historical schema / point-in-time publication issues remain unresolved. No live alerts or orders changed. MEAFLOW72/default branch unchanged.

Reproduction script: `research/pump52_rose_structure_backtest.py`.
