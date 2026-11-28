# EXP-059 — complete regime x ROE target grid

## Protected baseline
- MEAFLOW-72 parent SHA: a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1
- Isolated branch: research/exp059-all-regimes-roe10-30-40
- No changes to main or MEAFLOW-72.

## Preregistered candidates
- 1x: +10% ROE and +40% ROE
- 3x: +30% ROE and +40% ROE

## Regime variants for every candidate
- Bull-only TP
- Bear-only TP
- Sideways-only TP
- All-regimes TP (no regime restriction)

## Matched design
- Each candidate/variant is compared with its own no-target baseline at the same leverage, data, dates, strategy policy and costs.
- All candidates and variants run in one process against one loaded data set and one shared cache.
- 100 USDT initial equity; 5 bp one-way commission; 2 bp one-way slippage.
- Binance Vision USD-M fundingRate and 1h markPriceKlines; 13-symbol MEAFLOW-72 universe; Jan 2023–Oct 2026.
- Regime: trailing 30-day BTC mark-price return > +5% bull, < -5% bear, otherwise sideways; insufficient history unknown.
- Strategy policy: bull both legs; bear short-only; sideways hold existing/no additions; unknown flat.

## Acceptance
A variant passes the numerical gate only when both net return and hourly adverse-mark maximum drawdown improve versus its matched baseline. A pass is not promotion; audit and chronological OOS validation are required.

## Caveats
Hourly OHLC touch approximation, static MMR/liquidation fee proxy, cross-portfolio approximation, fixed-universe survivorship risk, full-history in-sample testing.
