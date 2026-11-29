# EXP-060 — MEAFLOW-72 stop-loss ROE grid

## Protected baseline
- Parent SHA: a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1
- Isolated branch: research/exp060-stop-loss-roe-grid
- Main and MEAFLOW-52 remain untouched.

## Design
- Initial equity: 100 USDT; leverage: 1x.
- Universe: 13-symbol MEAFLOW-72 universe.
- Period: Binance Vision USD-M monthly fundingRate and 1h markPriceKlines, Jan 2023–Oct 2026.
- Costs: 5 bp one-way commission + 2 bp one-way slippage.
- Policy: bull both legs; bear short-only; sideways hold existing/no additions; unknown flat.
- Matched variants: no stop vs 5%, 10%, 15%, 20%, 30% position ROE loss thresholds.
- Stop is checked on hourly mark-price OHLC: long uses candle low, short uses candle high. Fill at stop threshold plus adverse slippage and exit commission. Liquidation stress takes priority.
- All variants use the same loaded data and cache.

## Acceptance
A candidate passes only if net return increases and hourly adverse-mark maximum drawdown improves versus the no-stop baseline. No in-sample pass is promoted without independent chronological OOS validation.

## Limitations
Hourly OHLC cannot reconstruct intrabar ordering or guarantee threshold fills through gaps. Static MMR/liquidation-fee proxy and cross-portfolio margin approximation are not exact Binance liquidation calculations. Full-history data is in-sample and fixed-universe survivorship bias may remain.
