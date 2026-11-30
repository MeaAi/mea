# EXP-073 — Unsigned price-volume cross-sectional test (2026-11-30)

## Disposition
**REJECTED.** None of the six pre-registered unsigned price-volume portfolios beat frozen MEAFLOW72 on both required dimensions. No signal was integrated into MEAFLOW72; no main-branch files were changed.

## Literature definition verified
Primary source: Pengfei Luo, *Three Essays on Futures Expected Returns: From Dated Futures to Perpetual Futures*, University of Edinburgh PhD thesis (2024), Chapter 3, Table 23 and Table 28.
- Table 23 defines Mean(Price-Volume) as the log mean of eight-hour price times volume over the prior L days, with three rolling eight-hour contracts per day.
- Table 28 and its discussion describe a non-monotonic / negatively U-shaped cross-sectional return pattern: the lowest price-volume quintile tends to have strong returns; the second-highest quintile often has the weakest returns. Low-minus-high and low-minus-second-high spreads are significant in the paper's larger sample for several lookbacks.
- Signed Price-Volume Imbalance is a separate variable and has a different, approximately monotonic positive return relationship. It was excluded from this experiment because it overlaps with previously tested order-flow / OBI / OFI work.
- Sources: [University of Edinburgh thesis PDF](https://era.ed.ac.uk/bitstream/handle/1842/43608/Luo2025.pdf?sequence=1); [peer-reviewed Journal of Futures Markets article page](https://www.research.ed.ac.uk/en/publications/anatomy-of-cryptocurrency-perpetual-futures-returns/).

## Implementation
- Isolated branch: `research/exp073-unsigned-price-volume`.
- Final run: [GitHub Actions 46432746758](https://github.com/MeaAi/mea/actions/runs/46432746758), conclusion success; unit tests 4/4 passed; replay and artifact upload succeeded.
- Final code SHA: `b2130497b5b2fe422c6195d9eff2f8e81499d3fe`.
- Artifact ID: `15385985636`; SHA-256 `abb4f191856b01c368e32bc207819e629e36d4bcf83238f163dde561739d8308`.
- Scored period: 2026-08-03 00:00 UTC to 2026-11-01 00:00 UTC (90 days), 100 USDT start.
- 28-day PV feature warm-up; MEAFLOW72 comparator uses a separate 7-day flat warm-up and starts scoring/rebalancing on 2026-08-03, so its equity period matches the candidates.
- Same fixed 13 USDT perpetual symbols as EXP-071/072; 1.0x gross exposure; 5 bp commission + 2 bp slippage per side; funding included.
- Feature: `log(mean(close_8h * base_volume_8h))` over the previous L completed days. Eight-hour bars are aggregated from eight complete Binance USD-M hourly klines; signals use only bars ending at or before the rebalance timestamp.
- Portfolios: low-PV quintile long 0.5x gross, with either highest-PV quintile short (Q1-Q5) or second-highest-PV quintile short (Q1-Q4); equal-weight legs; rebalance every eight hours.
- 270/270 signal intervals valid for each lookback; all 13 symbols eligible in every interval. Quintile sizes are only 2-3 symbols due to the narrow universe.

## Results

MEAFLOW72 frozen comparator:
- Final equity **119.845984 USDT**
- Net return **+19.8460%**
- Hourly adverse-mark maximum drawdown **-8.8677%**
- 22 rebalances; no liquidation proxy.

| PV lookback | Portfolio | Final equity | Net return | Max DD | Rebalances | Strict gate vs MEAFLOW72 |
|---:|---|---:|---:|---:|---:|---|
| 1 day | Q1 long / Q5 short | 96.997411 | -3.0026% | -13.8906% | 270 | Fail |
| 1 day | Q1 long / Q4 short | 98.743584 | -1.2564% | -15.2370% | 270 | Fail |
| 7 days | Q1 long / Q5 short | 98.031705 | -1.9683% | -13.2789% | 270 | Fail |
| 7 days | Q1 long / Q4 short | 102.824822 | +2.8248% | -13.4181% | 270 | Fail |
| 28 days | Q1 long / Q5 short | 92.979570 | -7.0204% | -14.4229% | 270 | Fail |
| 28 days | Q1 long / Q4 short | 96.251221 | -3.7488% | -14.6128% | 270 | Fail |

The best PV candidate was 7-day Q1-Q4 at 102.824822 USDT (+2.8248%, DD -13.4181%). Versus MEAFLOW72 it finished **17.021162 USDT lower**, earned **17.0212 percentage points less**, and had drawdown **4.5504 percentage points worse**. Thus it fails both criteria.

## Cost / accounting audit
- Best PV candidate (7d Q1-Q4): price PnL +3.062680 USDT; funding PnL +0.591771; commission 0.592592; slippage 0.237037; residual (5.68\times10^{-14}) USDT.
- MEAFLOW72: price PnL +20.529026; funding +0.605685; commission 0.920520; slippage 0.368208.
- No candidate had a liquidation proxy; this is not proof of live liquidation safety.
- Candidate turnover varied from 403.92 to 4,153.24 USDT. The one-day lookback generated much higher turnover/costs than the 7- and 28-day signals.

## Interpretation and caveats
- The academic relation did not translate to this 13-coin universe, cost model and 90-day period.
- The 13-symbol universe is too small for robust quintile estimation (only 2-3 coins per bucket); this materially limits comparability with the paper's broader futures universe.
- `close_8h * summed_base_volume_8h` is an operational proxy for the paper's eight-hour price-times-volume measure, not a verified exact replication of the authors' price construction.
- Candidate PnL uses hourly mark-price open/close and adverse hourly mark extremes; MEAFLOW72 uses its frozen engine's mark-price accounting. Hourly OHLC cannot resolve intrahour event ordering or exact fills.
- Funding is charged at settlement timestamps before same-time eight-hour rebalances. Static 0.5% maintenance margin and 1% liquidation fee are simplified proxies.
- One historical 90-day window is in-sample, not pristine forward OOS.

## Research decision
- Keep MEAFLOW72 unchanged.
- Reject all six EXP-073 variants; do not add unsigned PV to MEAFLOW72.
- Do not repeat signed PV imbalance / taker-flow / OBI / OFI.
- Next sensible research step is to assess whether the same unsigned PV effect survives on a wider, point-in-time eligible universe, using historical contract listing dates and survivorship controls. The 923-symbol archive-presence audit from EXP-065 is not sufficient by itself to establish point-in-time eligibility or continuous data. Before any expanded-universe replay, construct and validate timestamped contract eligibility and bar coverage. No promotion without chronological OOS and the strict two-part gate.
