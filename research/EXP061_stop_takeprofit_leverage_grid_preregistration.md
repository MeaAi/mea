# EXP-061 — Matched stop-loss, take-profit and leverage grid

## Protected baseline
- Protected MEAFLOW-72 parent SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`
- Isolated branch: `research/exp061-stop-takeprofit-leverage-grid`
- Built on the isolated EXP-060 research branch; main and MEAFLOW-52 remain untouched.

## Design
- Initial equity: 100 USDT.
- Leverage: 1x and 3x.
- Universe: same 13-symbol MEAFLOW-72 universe.
- Period: Binance Vision USD-M monthly fundingRate + 1h markPriceKlines, Jan 2023–Oct 2026.
- Costs: 5 bp one-way commission + 2 bp one-way slippage.
- Policy: bull both legs; bear short-only; sideways hold; unknown flat.
- Controls: no SL/no TP baseline at each leverage.
- SL-only: 5%, 10%, 15% ROE.
- TP-only: 10%, 30% ROE.
- Combined: every SL x TP pair (5/10/15% SL x 10/30% TP).
- All candidates use one frozen data load and the same event timestamps.

## Execution model
- ROE thresholds are percentages of position initial margin.
- SL uses adverse hourly mark extreme (long low / short high).
- TP uses favorable hourly mark extreme (long high / short low).
- If SL and TP are both touched in one hourly OHLC candle, SL executes first.
- Liquidation stress check takes priority over either exit.
- Exit fills include adverse one-way slippage and commission.

## Acceptance
Compare each candidate to its no-exit baseline at the same leverage. A candidate passes only if both net return increases and hourly adverse-mark maximum drawdown improves. 3x must not be compared to the 1x baseline for the dual gate. No in-sample candidate is promoted without chronological OOS validation and accounting audit.

## Limitations
Hourly OHLC cannot resolve intrabar path or gap fills. Static MMR/liquidation-fee assumptions and cross-portfolio margin model are approximations, not Binance's exact liquidation engine. Fixed universe can contain survivorship/listing bias. Full-history comparison is in-sample.
