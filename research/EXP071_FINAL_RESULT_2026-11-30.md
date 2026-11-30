# EXP-071 — Spot/perpetual basis cross-section
## Final 90-day result — 2026-11-30

**Disposition: promising research candidate; not promoted.**

### Research hypothesis
Using only the prior completed UTC daily close, calculate:

`basis = spot_close / perpetual_close - 1`

Long the three highest-basis assets and short the three lowest-basis assets. Equal-weight each leg, 0.5x long + 0.5x short, 1.0x gross exposure. Rebalance daily at 00:00 UTC.

Matched control: deterministic date-specific pseudo-random selection of three longs and three shorts from the same fixed 13-symbol universe, with identical sizing, execution and costs.

### Test conditions
- Period: 2026-08-03 through 2026-10-31 (90 calendar days)
- Starting capital: 100 USDT
- Universe: BTC, ETH, SOL, BNB, XRP, ADA, DOGE, LTC, BCH, LINK, AVAX, DOT, TRX (USDT spot and USD-M perpetual)
- Gross exposure: 1.0x (0.5x long / 0.5x short)
- Commission: 5 bp per side
- Slippage: 2 bp per side
- Funding cash flows included
- PnL: hourly futures trade-klines; adverse drawdown and liquidation stress: hourly mark-price klines
- Data coverage: 92 Spot daily rows per symbol (2026-08-01 through 2026-10-31); all 90 signal dates had aligned Spot/perpetual prices; 90/90 rebalances in both portfolios.

### Performance

| Metric | Basis candidate | Random control |
|---|---:|---:|
| Initial equity | 100.00 USDT | 100.00 USDT |
| **Final equity** | **108.238404 USDT** | **92.197606 USDT** |
| **Net return** | **+8.2384%** | **-7.8024%** |
| **Hourly adverse-mark max DD** | **-11.0036%** | **-15.9967%** |
| Rebalances | 90 | 90 |
| Selected symbol-days | 540 | 540 |
| Unique symbols selected | 13 | 13 |
| Turnover | 10,566.399343 USDT | 13,440.372023 USDT |
| Commission | 5.337357 USDT | 6.766317 USDT |
| Slippage | 2.134943 USDT | 2.706527 USDT |
| Funding PnL | +0.480051 USDT | -0.025691 USDT |
| Price PnL | +15.230652 USDT | +1.696141 USDT |
| Funding events | 1,620 | 1,620 |
| Liquidation proxy | No | No |
| Accounting residual | -1.56e-13 USDT | -3.41e-13 USDT |

### Candidate minus control
- Final equity: **+16.040798 USDT**
- Net return: **+16.0408 percentage points**
- Maximum drawdown: **4.9931 percentage points less negative**

The registered numerical acceptance gate (higher return AND lower drawdown than the matched control) is passed.

### Regime attribution

| Regime | Days | Basis candidate PnL | Control PnL |
|---|---:|---:|---:|
| Bull | 56 | +11.554811 USDT | -4.833004 USDT |
| Bear | 4 | +3.679795 USDT | -0.398004 USDT |
| Sideways | 30 | -6.920382 USDT | -2.506802 USDT |

Sideways trading remains a weakness. The four-day bear sample is too small for a reliable bear-regime conclusion.

### Verification
- Archive-based run: [GitHub Actions #12](https://github.com/MeaAi/mea/actions/runs/46426695578), artifact `15380458715`, source SHA `7f58c5b52661ec9da4e7346551684beda4168b24`.
- Independent REST-source replay: [GitHub Actions #13](https://github.com/MeaAi/mea/actions/runs/46426876829), artifact `15381771807`, source SHA `9d5a5c16741bd796103eeb8a5137daacf7431b16`.
- Both workflows succeeded; all five unit tests passed in each; both result artifacts match to floating-point precision.
- All 90 candidate/control sessions were complete; accounting residuals were effectively zero.

### Decision and limitations
**Do not promote to MEAFLOW72 yet.** This is one 90-day in-sample window, a fixed 13-coin universe, and a deterministic pseudo-random control rather than a broad market benchmark. Next gate is a frozen chronological out-of-sample replay, then universe and basis-definition sensitivity tests.

Hourly OHLC cannot resolve intrahour ordering or exact fills. The 0.5% maintenance-margin and 1% liquidation-fee assumptions are simplified portfolio-level proxies, not Binance's exact liquidation engine. No simulated liquidation is not proof of live safety. Historical listing eligibility is not reconstructed from point-in-time exchangeInfo.

MEAFLOW72 main and archived MEAFLOW-52 were not modified.
