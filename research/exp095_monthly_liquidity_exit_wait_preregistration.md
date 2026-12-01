# EXP-095 — 30-day liquidity refresh with exit-wait replacement

## Registration
- Branch: `research/exp095-monthly-liquidity-exit-wait`
- Base: completed EXP-091 branch; no changes to MEAFLOW72 main or archived MEAFLOW-52.
- Status: specification registered; implementation and run pending.
- Question: does monthly liquidity refresh improve the static liquidity-ranked top-13 portfolio while avoiding forced exits caused solely by universe replacement?

## Frozen starting point and comparison
- Start universe: the exact EXP-091 liquidity-ranked top-13 list, frozen from its completed artifact:
  BTCUSDT, SOLUSDT, ZECUSDT, HYPEUSDT, BANKUSDT, DOGEUSDT, BNBUSDT, AKEUSDT, ADAUSDT, 1000PEPEUSDT, WLDUSDT, DEXEUSDT, AAVEUSDT.
- Candidate pool: the EXP-091 validated top-50 crypto-only liquidity universe. This bounds the replacement search to symbols with validated hourly mark/funding coverage in the same test window; it is not claimed to be every Binance contract.
- Main matched comparator: static EXP-091 liquidity top-13 (final equity 298.211054 USDT, +198.2111%, hourly adverse-mark DD -35.8643%).
- Additional protected-strategy comparator: MEAFLOW72 fixed-13 control (134.413841 USDT, +34.4138%, DD -20.1694%).
- Test period: 2026-08-03 00:00 UTC through 2026-11-01 00:00 UTC exclusive; 90 days.
- Initial equity 100 USDT; 3x; SL60 + TP10 ROE; 5 bp one-way commission + 2 bp one-way slippage; two positions per permitted side; bull both / bear short-only / sideways hold / unknown flat. Preserve EXP-091's exact data, regime, funding ranking and execution conventions.

## Liquidity ranking and refresh
- Every 30 calendar days from the initial test date, rescan the candidate pool.
- Rank each symbol by median daily quote-asset volume over the previous 30 fully completed UTC daily candles. Do not use the incomplete current day.
- At each scan, compare the least-liquid member of the current 13-symbol universe with the most-liquid eligible outsider in the validated candidate pool.
- Replace at most one symbol per scan, and only if the outsider's median quote volume is strictly higher than the outgoing member's.
- Do not remove BTCUSDT from the required regime-benchmark data, even if it is ever not a tradable universe member.

## Exit-wait state machine
- If the outgoing symbol has no open position at scan time, swap it immediately.
- If it has an open position, mark it pending-removal. Do not force-close or resize that position merely because of the universe change; preserve its existing quantity until its ordinary strategy exit (SL/TP or other pre-existing natural exit).
- While pending-removal, prohibit any new position or add-on in the outgoing symbol. Existing exposure remains until its ordinary exit.
- When its open position reaches zero through the ordinary exit logic, activate the pending incoming symbol at that hourly close. The incoming symbol becomes eligible for the next scheduled portfolio rebalance; do not fabricate an intrabar fill.
- Permit only one unresolved pending replacement at a time. If a later 30-day scan occurs while a replacement is still pending, record that scan but do not queue or overwrite another replacement. Resume new replacement decisions at the next scheduled scan after the pending swap completes.
- If the pending position never closes before the test ends, leave both the position and the pending replacement unresolved; do not force a final swap or close.

## Required reporting
- Final equity, net return, hourly adverse-mark maximum drawdown, liquidation flag, fees, slippage, price PnL, funding PnL.
- Every scan timestamp, 13-symbol list before/after, outgoing/incoming symbol, both liquidity scores, whether swap was immediate or pending, pending duration, and reason for no-swap.
- Number of immediate swaps, pending swaps completed, pending swaps unresolved at test end, and hours spent in pending state.
- Matched results against both EXP-091 static liquidity top-13 and MEAFLOW72 fixed-13 controls.

## Acceptance and disposition
- Strict project gate remains: net return must be higher AND hourly adverse-mark maximum drawdown must be less negative than MEAFLOW72 fixed-13 control.
- Also report whether the experiment improves both metrics against the EXP-091 static liquidity top-13 comparator.
- A result that increases return but worsens drawdown is rejected. A result that reduces drawdown but lowers return is also rejected.
- This is an in-sample 90-day screening replay. No promotion without accounting audit and chronological out-of-sample validation.
- No live orders. Hourly OHLC, static margin and liquidation assumptions remain approximations, not Binance's exact liquidation engine.
