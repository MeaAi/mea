# EXP-075 — Historical USD-M contract classification and hourly data validation

## Purpose
Determine whether EXP-065 / a wider cross-sectional research universe can be reconstructed without survivorship bias or non-crypto contamination. This is a data gate only; no strategy PnL simulation is permitted in EXP-075.

## Protected strategy
- MEAFLOW72 protected SHA: `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`.
- MEAFLOW72 and archived MEAFLOW-52 must remain unchanged.
- Isolated branch: `research/exp075-contract-classification-hourly-validation`, based on EXP-074 result lineage.

## Inputs and protocol
1. Re-enumerate all USDT-suffixed USD-M archive symbol prefixes from the public Binance Vision S3 index.
2. Fetch the official current USD-M `/fapi/v1/exchangeInfo` response. Preserve contractType, status, onboardDate, deliveryDate, baseAsset, underlyingType, and underlyingSubType.
3. Classify each symbol as:
   - current eligible crypto perpetual (metadata supports crypto, quote USDT, PERPETUAL, TRADING, not stablecoin/stablecoin);
   - current non-crypto / stablecoin / non-perpetual;
   - unresolved classification;
   - archived but absent from current exchangeInfo (historical delisted/removed status unresolved).
   Do not treat absence from current exchangeInfo as proof of when a contract was delisted.
4. Compare official onboardDate (for currently listed contracts) with archive-first-observed month. The archive month is only a corroborating lower-resolution observation, never a substitute for onboardDate.
5. For current eligible crypto perpetuals, inspect actual 1h kline rows from Binance Vision monthly archives for August, September, and October 2026 where available. Validate ZIP/CSV integrity, timestamp ordering, duplicate timestamps, hourly cadence, UTC month boundaries, OHLCV numeric validity, and missing expected hours. Missing files/rows are reported; no interpolation.
6. Record the precise limitations: current exchangeInfo is not a historical exchangeInfo snapshot; delisted contract history remains unresolved unless separately documented; recent 90-day data validation does not prove 2023–2026 completeness.

## Acceptance / stop rules
- No strategy performance simulation in EXP-075.
- No symbol is admitted to a historical Top-10 backtest solely because it has an archive prefix.
- A historical universe is not declared point-in-time complete while delisted status timelines are unresolved.
- Any unknown asset classification is excluded from the crypto-only set pending manual evidence.
- No candidate promoted; no changes to protected strategies.

## Output
- JSON artifact: `research-results/exp075_contract_classification_hourly_validation.json`
- Final report and updated `research/EXPERIMENT_LEDGER.md` after artifact inspection.
