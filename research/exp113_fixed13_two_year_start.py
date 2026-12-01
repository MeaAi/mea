#!/usr/bin/env python3
"""EXP-113: replay the fixed 13-coin control from exactly two years before the run date."""
from __future__ import annotations
import concurrent.futures as cf
import datetime as dt
import json, math, statistics, time
from pathlib import Path
import exp109_peak_simulator as sim

START = dt.datetime(2024, 12, 1, tzinfo=dt.timezone.utc)
END = dt.datetime(2026, 12, 1, tzinfo=dt.timezone.utc)
SYMBOLS = [
    "BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "ADAUSDT",
    "DOGEUSDT", "SOLUSDT", "LINKUSDT", "LTCUSDT", "BCHUSDT",
    "DOTUSDT", "TRXUSDT", "AVAXUSDT",
]
INITIAL = 100.0
LEVERAGE = 3.0
SL = 60.0
TP = 10.0
FEE_BP = 5
SLIP_BP = 2
POSITIONS_PER_SIDE = 2
POLICY = {"bull": "both", "bear": "short_only", "sideways": "hold", "unknown": "flat"}
ROOT = Path("research-output/exp113-fixed13-cache")
OUT = Path("research-results/exp113_fixed13_two_year_start.json")

def coverage(funding, marks):
    first, last = int(START.timestamp()*1000), int(END.timestamp()*1000)
    expected_hours = (last-first)//3_600_000
    mark_count = sum(first <= t < last for t in marks)
    mark_ratio = mark_count / expected_hours
    ft = sorted(t for t in funding if first <= t < last)
    diffs = [b-a for a,b in zip(ft,ft[1:]) if b>a]
    if not diffs:
        return {"passed": False, "mark_coverage_pct": round(mark_ratio*100,4),
                "funding_count": len(ft), "reason": "no_funding_events"}
    interval = statistics.median(diffs)
    expected_funding = round((last-first)/interval)
    funding_ratio = len(ft)/expected_funding if expected_funding else 0
    max_gap = max(diffs)/interval if interval else math.inf
    passed = mark_ratio >= .99 and funding_ratio >= .99 and max_gap <= 2.01
    return {"passed": passed, "mark_coverage_pct": round(mark_ratio*100,4),
            "funding_count": len(ft), "funding_coverage_pct": round(funding_ratio*100,4),
            "inferred_funding_interval_hours": round(interval/3_600_000,4),
            "max_funding_gap_multiple": round(max_gap,4),
            "reason": "ok" if passed else "coverage_below_99pct_or_gap"}

def main():
    started = time.time()
    months = list(sim.months_between("2024-11", "2026-11"))
    data, errors, cov_report = {}, {}, {}
    print("EXP-113: loading only the frozen 13-symbol control from Binance Vision", flush=True)
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(sim.load_symbol, s, months, ROOT/"market"): s for s in SYMBOLS}
        for i, future in enumerate(cf.as_completed(futures), 1):
            symbol = futures[future]
            try:
                _, funding, marks = future.result()
                cov = coverage(funding, marks)
                cov_report[symbol] = cov
                if not cov["passed"]:
                    raise RuntimeError("coverage gate failed: " + json.dumps(cov))
                data[symbol] = {"fund": funding, "marks": marks}
                print("LOADED", symbol, "funding", len(funding), "hourly_mark_bars", len(marks), flush=True)
            except Exception as exc:
                errors[symbol] = repr(exc)
            print(f"PROGRESS {i}/{len(SYMBOLS)}", flush=True)
    if errors or set(data) != set(SYMBOLS):
        raise RuntimeError("Incomplete fixed-13 dataset; refusing to run: " + json.dumps(errors))
    # Preserve the declared symbol order to make equal-score tie-breaking deterministic.
    data = {s: data[s] for s in SYMBOLS}
    period = (int(START.timestamp()*1000), int(END.timestamp()*1000)-1)
    result = sim.run(
        data, period, lev=LEVERAGE, fee_bp=FEE_BP, slip_bp=SLIP_BP,
        regime_policy=POLICY, sideways_action="hold",
        stop_loss_roe=SL, take_profit_roe=TP,
        positions_per_side=POSITIONS_PER_SIDE, trade_universe=SYMBOLS
    )
    report = {
        "experiment": "EXP-113 fixed 13-coin control, exact two-year start-date replay",
        "branch": "research/exp113-fixed13-two-year-start",
        "universe": SYMBOLS,
        "period_utc": {"start": START.isoformat(), "end_exclusive": END.isoformat(),
                       "calendar_days": (END-START).days},
        "initial_equity_usdt": INITIAL, "leverage": LEVERAGE,
        "costs": {"commission_bp_one_way": FEE_BP, "slippage_bp_one_way": SLIP_BP},
        "stop_take_profit": {"stop_loss_roe_pct": SL, "take_profit_roe_pct": TP,
                             "basis": "ROE percent of initial position margin"},
        "positions_per_side": POSITIONS_PER_SIDE, "regime_policy": POLICY,
        "regime_definition": "Trailing 30-day BTC mark-price return > +5% bull, < -5% bear, otherwise sideways; insufficient history unknown.",
        "sideways_policy": "Hold existing positions; do not add new positions while sideways.",
        "coverage_validation": cov_report,
        "measurement_definition": "Peak equity is highest portfolio equity recorded at hourly mark-price closes, funding settlements, realized exits and rebalance-cost timestamps. Intrabar adverse OHLC extremes are drawdown stress, not realizable peak equity.",
        "result": result,
        "limitations": [
            "This is an in-sample historical replay, not a future out-of-sample test.",
            "Hourly OHLC and static maintenance-margin/liquidation assumptions approximate rather than reproduce Binance's liquidation engine.",
            "No live orders are placed; no simulated liquidation does not establish live safety."
        ],
        "runtime_seconds": round(time.time()-started, 2)
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    summary = {k: result.get(k) for k in (
        "peak_equity_usdt", "peak_timestamp_utc", "peak_day_from_start",
        "end_equity_usdt", "net_return_pct", "max_drawdown_pct",
        "liquidated", "stop_loss_exits", "take_profit_exits",
        "price_pnl_usdt", "funding_pnl_usdt", "trading_fees_usdt",
        "slippage_usdt", "rebalance_count", "market_regime_attribution"
    )}
    print("REPORT", OUT, flush=True)
    print("SUMMARY", json.dumps(summary), flush=True)

if __name__ == "__main__":
    main()
