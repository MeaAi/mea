# EXP-074 final result — point-in-time USD-M archive universe audit

- Workflow: https://github.com/MeaAi/mea/actions/runs/46433893888
- Source commit: `90f714f74b31fc974d8b4f4723552092d6b3e34b`
- Artifact: `exp074-point-in-time-universe-audit` (ID `15386117255`, SHA256 `7ce403174e12c09aa7ffd4ca1aa1ccfc525a768090735f40ec4fc2155033f01b`)
- Run interval: 2026-11-30 13:58:47–14:00:18 UTC; workflow conclusion: success.

## Headline
- Enumerated USDT-suffixed USD-M archive directories: 918.
- Inspected: 918/918 (100%); errors: 0.
- All 918 have at least one daily-kline, hourly-kline, and fundingRate monthly archive.
- 914/918 have no missing month between first and last archive within each of the three datasets.
- Four symbols have at least one internal monthly gap, all in fundingRate: BNTUSDT, BTCSTUSDT, LITUSDT, MDTUSDT.
- Every symbol has at least one common calendar month across daily, hourly, and funding archives, but common coverage ranges from only 1 month to 82 months. Therefore mere three-way overlap is not enough to admit a symbol to a long historical test.

## Archive volume and latest-month coverage
- Daily kline archives: 23,108.
- Hourly kline archives: 23,108.
- FundingRate archives: 21,818.
- October 2026 coverage: daily 887 symbols; hourly 887; funding 761.

## Funding monthly gaps
- BNTUSDT: 2021-05 through 2023-07 (27 consecutive missing months).
- BTCSTUSDT: 2022-01.
- LITUSDT: 2025-07 through 2025-11.
- MDTUSDT: 2025-07 through 2026-09.

## Important limitations / interpretation
1. The scan is a directory-prefix inventory based on Binance Vision public S3 monthly archive keys. A prefix or archive does not prove historical exchangeInfo status, exact listing/delisting times, or continuous tradability.
2. Archive-first-observed month is only a proxy, not an official listing date.
3. Monthly presence does not prove intramonth hourly candle continuity, valid OHLCV, or complete funding observations.
4. The universe filter is USDT suffix only. It can include non-crypto or tokenized-equity style USD-M instruments and is not a crypto-only classification. A subsequent asset-type and historical contract-status filter is required.
5. Although all 918 have at least one common month across daily/hourly/funding, common overlap may be only one month (several newly observed symbols only share 2026-10). This must not be mistaken for usable multi-year coverage.
6. The audit did not download/validate individual candle rows or timestamps and did not run any strategy simulation.

## Decision
EXP-074 passed the technical scan completeness threshold (100% inspected, 0 errors), but it is a data inventory, not proof of a valid point-in-time universe. No strategy candidate is promoted and no performance result is claimed. Next step is a separate data-validation stage: classify crypto vs non-crypto instruments, retrieve defensible historical contract-status/listing metadata, then inspect actual hourly candle timestamps and funding intervals for the exact intended backtest period. Only symbols passing those checks may enter a wider-universe replay.

MEAFLOW72 protected main SHA remains `a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1`; MEAFLOW-52 remains archived and untouched.
