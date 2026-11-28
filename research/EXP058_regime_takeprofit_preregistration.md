# EXP-058 — regime-specific and unrestricted ROE take-profit tests

## Objective
Extend the EXP-057 candidates beyond bear-only activation. Test each candidate with take-profit enabled only in bull, only in sideways, and unrestricted across all regimes.

## Protected baseline
- MEAFLOW-72 parent SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- Isolated branch: `research/exp058-regime-takeprofit`.
- Do not modify or promote the main strategy.

## Candidates and variants
- 1x leverage, +10% episode ROE target.
- 3x leverage, +30% episode ROE target.
- For each candidate, independently simulate: bull-only TP, sideways-only TP, and unrestricted TP (no regime filter; TP active in bull, bear, sideways and any observed regime).
- Each variant is matched against a no-target baseline at the same leverage, dates, data, strategy policy and costs. No target levels or regimes are stacked.

## Data and policy
- Binance Vision USD-M fundingRate and 1h markPriceKlines.
- 13-symbol universe: BTC, ETH, BNB, XRP, ADA, DOGE, SOL, LINK, LTC, BCH, DOT, TRX, AVAX.
- 2023-01 through 2026-10, common aligned event window.
- Initial equity 100 USDT; 5 bp commission and 2 bp slippage per side.
- MEAFLOW-72 regime policy: bull both legs, bear short-only, sideways hold existing/no new entries or additions, unknown flat.
- Regime: trailing 30-day BTC mark-price return > +5% bull, < -5% bear, otherwise sideways; insufficient history is unknown.
- Hourly mark OHLC high/low touch inference, adverse slippage and one exit commission; adverse liquidation stress checked first.

## Decision gate
A candidate passes the numerical gate only if final equity/net return improve AND hourly adverse-mark maximum drawdown improves versus its matched baseline. Numerical passage is not promotion: simulator audit and chronological OOS remain required.

## Known caveats
Hourly OHLC cannot establish intrabar ordering; static maintenance-margin/liquidation-fee proxy is not Binance's exact engine; cross-portfolio approximation; fixed-universe survivorship/listing-history risk; full-history sample is in-sample.
