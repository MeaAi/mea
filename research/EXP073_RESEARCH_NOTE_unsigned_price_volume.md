# EXP-073 research note — unsigned price-volume factor

## Status
Literature review / pre-registration only. No strategy code or MEAFLOW72 settings changed; no performance claim is made.

## Primary source
Pengfei Luo, *Three Essays on Futures Expected Returns: From Dated Futures to Perpetual Futures*, University of Edinburgh PhD thesis (2024), Chapter 3. The related peer-reviewed article is Yi Cao, Jia Zhai and Pengfei Luo, *Anatomy of Cryptocurrency Perpetual Futures Returns*, Journal of Futures Markets (2024).

- Table 23 defines `Mean(Price-Volume) (L*3,0)` as the **log mean of eight-hour price times volume over the past L days**. The paper uses three rolling eight-hour contracts per trading day and sorts/rebalances portfolios every eight hours. Table 28 and its discussion report a non-monotonic, negatively U-shaped pattern: Q1 (lowest PV) has strong returns, while Q4 (second-highest PV) is often weakest. The paper reports significant Q1-Q5 and Q1-Q4 spreads for multiple horizons.
- Tested lookbacks include 1, 7, 14, 21, 28, 56, 112, 350 and 700 days.
- The paper reports a non-monotonic / U-shaped cross-sectional relation for unsigned price-volume: the lowest price-volume quintile has strong subsequent returns, and the second-highest quintile is often the weakest. The low-minus-high and low-minus-second-high spreads are reported as significant at several formation horizons.
- Raw volume and market-cap-scaled volume were materially weaker; the signed price-volume-imbalance factor is a separate signal and resembles order-flow / taker imbalance.

## Project-specific decision
- Do **not** repeat signed price-volume imbalance, taker imbalance, OBI or OFI experiments; those overlap with prior negative tests.
- Research only the **unsigned** measure first.
- Operational proxy: aggregate eight complete Binance USD-M hourly klines into an 8-hour bar; use `log(mean(close_8h * summed_base_volume_8h))` over the previous L days. This is a practical close-times-volume proxy, not an exact replication of the authors' price construction. Use only completed bars ending at or before the signal timestamp.
- Initial practical lookbacks: 1, 7 and 28 days. These are a predeclared subset of the paper's horizons; 350/700-day windows are excluded until sufficient warm-up and data-history validation exists.
- Initial universe: the same 13 major USDT perpetual pairs used in EXP-071/072, with an explicit warning that quintiles are thin at this universe size. A broader universe may be considered only with point-in-time listing eligibility and survivorship controls.
- Candidate portfolio variants to test: (A) low-PV quintile long vs high-PV quintile short (paper's 1-5 spread); (B) low-PV quintile long vs second-highest-PV quintile short (paper's 1-4 spread). Equal-weight legs, 1.0x gross, same 5 bp commission + 2 bp slippage per side, funding included, hourly mark-price adverse DD.
- Compare each variant directly with frozen MEAFLOW72 and a matched random control. Same 100 USDT starting capital, same 90-day window and costs. The strict acceptance gate remains unchanged: net return must be higher **and** maximum drawdown must be less negative than MEAFLOW72. No promotion from one in-sample window.
- Before any strategy test, unit-test bar completion / no-lookahead, rolling-window coverage, stable tie-breaks, and 8-hour execution/funding boundary ordering.

## EXP-073 outcome (2026-11-30)
- Final report: [EXP073_FINAL_RESULT_2026-11-30.md](EXP073_FINAL_RESULT_2026-11-30.md).
- Run [46432746758](https://github.com/MeaAi/mea/actions/runs/46432746758) succeeded; 4/4 tests passed; artifact ID `15385985636`.
- Frozen MEAFLOW72: final 119.845984 USDT, +19.8460%, max DD -8.8677%.
- Six PV variants all failed both strict criteria. Best: 7-day Q1 long/Q4 short, final 102.824822 USDT, +2.8248%, DD -13.4181%. No PV variant promoted.

## Source links
- University of Edinburgh thesis: https://era.ed.ac.uk/bitstream/handle/1842/43608/Luo2025.pdf?sequence=1
- Peer-reviewed article page: https://www.research.ed.ac.uk/en/publications/anatomy-of-cryptocurrency-perpetual-futures-returns/
- University of Edinburgh peer-reviewed article page: https://www.research.ed.ac.uk/en/publications/anatomy-of-cryptocurrency-perpetual-futures-returns/
