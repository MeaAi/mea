#!/usr/bin/env python3
"""EXP-112: 24-month low-liquidity 13-coin portfolio with semiannual exit-wait replacement."""
from __future__ import annotations
import concurrent.futures as cf
import csv, datetime as dt, io, json, math, statistics, time, urllib.error, urllib.request, zipfile
from pathlib import Path
import funding_carry_liquidation_exp103_104 as sim

BASE = "https://data.binance.vision/data/futures/um/monthly"
START = dt.datetime(2024, 11, 1, tzinfo=dt.timezone.utc)
END = dt.datetime(2026, 11, 1, tzinfo=dt.timezone.utc)
INITIAL = 100.0
LEVERAGE = 3.0
SL = 60.0
TP = 10.0
FEE_BP = 5
SLIP_BP = 2
POSITIONS_PER_SIDE = 2
POLICY = {"bull": "both", "bear": "short_only", "sideways": "hold", "unknown": "flat"}
MEAFLOW72_MAIN_13 = [
    "BTCUSDT","SOLUSDT","ZECUSDT","HYPEUSDT","DOGEUSDT","BNBUSDT","ADAUSDT",
    "1000PEPEUSDT","WLDUSDT","UNIUSDT","ENAUSDT","AVAXUSDT","FILUSDT"
]
# Frozen EXP-109/110 24-month candidate screen (32 raw symbols); unioned with MEAFLOW72's current 13.
EXP109_CANDIDATE_SCREEN = [
 "BTCUSDT","SOLUSDT","ZECUSDT","DOGEUSDT","BNBUSDT","ADAUSDT","1000PEPEUSDT",
 "WLDUSDT","AAVEUSDT","UNIUSDT","AVAXUSDT","TAOUSDT","XLMUSDT","DOTUSDT",
 "FILUSDT","INJUSDT","1000SHIBUSDT","1000BONKUSDT","TLMUSDT","XMRUSDT",
 "TIAUSDT","LDOUSDT","HBARUSDT","OPUSDT","ETCUSDT","WIFUSDT",
 "ETHUSDT","XRPUSDT","LINKUSDT","LTCUSDT","BCHUSDT","TRXUSDT"
]
SYMBOLS = sorted(set(EXP109_CANDIDATE_SCREEN + MEAFLOW72_MAIN_13))
ROOT = Path("research-output/exp112-cache")
OUT = Path("research-results/exp112_semiannual_low_liquidity.json")
PERIOD_START_MS = int(START.timestamp() * 1000)
PERIOD_END_MS = int(END.timestamp() * 1000)

def download_optional(url: str, path: Path) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.stat().st_size:
        return True
    tmp = Path(str(path) + ".part")
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "MEAFLOW-EXP112/1.0"})
            with urllib.request.urlopen(req, timeout=90) as response, tmp.open("wb") as out:
                while True:
                    block = response.read(1 << 20)
                    if not block:
                        break
                    out.write(block)
            tmp.replace(path)
            return True
        except urllib.error.HTTPError as exc:
            tmp.unlink(missing_ok=True)
            if exc.code == 404:
                return False
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)
        except Exception:
            tmp.unlink(missing_ok=True)
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)
    return False

def load_symbol_partial(symbol: str, months: list[str]):
    funding, marks = {}, {}
    missing = []
    for month in months:
        f_name = f"{symbol}-fundingRate-{month}.zip"
        f_path = ROOT / "market" / symbol / "funding" / f_name
        f_url = f"{BASE}/fundingRate/{symbol}/{f_name}"
        if download_optional(f_url, f_path):
            funding.update(sim.readzip(f_path, "fund"))
        else:
            missing.append("funding:" + month)
        m_name = f"{symbol}-1h-{month}.zip"
        m_path = ROOT / "market" / symbol / "mark" / m_name
        m_url = f"{BASE}/markPriceKlines/{symbol}/1h/{m_name}"
        if download_optional(m_url, m_path):
            marks.update(sim.readzip(m_path, "mark"))
        else:
            missing.append("mark:" + month)
    if not funding or not marks:
        raise RuntimeError(f"no usable funding/mark data; missing={missing[:8]}")
    return symbol, funding, marks, missing

def load_daily(symbol: str, months: list[str]):
    rows = {}
    missing = []
    for month in months:
        name = f"{symbol}-1d-{month}.zip"
        path = ROOT / "daily" / symbol / name
        url = f"{BASE}/klines/{symbol}/1d/{name}"
        try:
            if not download_optional(url, path):
                missing.append(month)
                continue
            with zipfile.ZipFile(path) as archive:
                if archive.testzip() is not None:
                    raise RuntimeError("corrupt ZIP")
                csv_name = next(n for n in sorted(archive.namelist()) if n.endswith(".csv"))
                payload = archive.read(csv_name).decode("utf-8-sig")
            for row in csv.reader(io.StringIO(payload)):
                try:
                    ts = int(float(row[0]))
                    day = dt.datetime.fromtimestamp(ts / 1000, dt.timezone.utc).date()
                    quote_volume = float(row[7])
                    if math.isfinite(quote_volume) and quote_volume > 0:
                        rows[day] = quote_volume
                except (ValueError, IndexError, OverflowError):
                    continue
        except Exception as exc:
            missing.append(f"{month}:{exc!r}")
    return symbol, rows, missing

def coverage(symbol, funding, marks):
    expected_hours = (PERIOD_END_MS - PERIOD_START_MS) // 3_600_000
    mark_count = sum(PERIOD_START_MS <= t < PERIOD_END_MS for t in marks)
    mark_pct = mark_count / expected_hours * 100
    fund_times = sorted(t for t in funding if PERIOD_START_MS <= t < PERIOD_END_MS)
    diffs = [b-a for a,b in zip(fund_times, fund_times[1:]) if b > a]
    if not diffs:
        return {"passed": False, "mark_coverage_pct": round(mark_pct,4), "funding_coverage_pct": 0.0, "reason":"no_funding_events"}
    interval = statistics.median(diffs)
    expected_funding = round((PERIOD_END_MS - PERIOD_START_MS) / interval)
    fund_pct = len(fund_times) / expected_funding * 100 if expected_funding else 0.0
    max_gap = max(diffs) / interval if interval else math.inf
    passed = mark_pct >= 99 and fund_pct >= 99 and max_gap <= 2.01
    return {"passed": passed, "mark_coverage_pct": round(mark_pct,4),
            "funding_coverage_pct": round(fund_pct,4),
            "max_funding_gap_multiple": round(max_gap,4),
            "reason": "ok" if passed else "coverage_below_99pct_or_gap"}

def median_volume(daily, day):
    days = [day - dt.timedelta(days=i) for i in range(30,0,-1)]
    if not all(d in daily for d in days):
        return None
    return statistics.median(daily[d] for d in days)

def add_months(day: dt.date, months: int) -> dt.date:
    month_index = day.year * 12 + (day.month - 1) + months
    year, month0 = divmod(month_index, 12)
    month = month0 + 1
    return dt.date(year, month, min(day.day, 28))

def main():
    started = time.time()
    months = list(sim.months_between("2024-10", "2026-10"))
    print(f"EXP-112 load union universe: {len(SYMBOLS)} symbols", flush=True)
    loaded, errors, coverage_report, missing_archives = {}, {}, {}, {}
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(load_symbol_partial, s, months): s for s in SYMBOLS}
        for i, future in enumerate(cf.as_completed(futures), 1):
            symbol = futures[future]
            try:
                _, funding, marks, missing = future.result()
                loaded[symbol] = {"fund": funding, "marks": marks}
                coverage_report[symbol] = coverage(symbol, funding, marks)
                if missing:
                    missing_archives[symbol] = missing
            except Exception as exc:
                errors[symbol] = repr(exc)
            print(f"MARK_FUNDING_PROGRESS {i}/{len(SYMBOLS)}", flush=True)

    missing_main = [s for s in MEAFLOW72_MAIN_13 if s not in loaded]
    if missing_main:
        raise RuntimeError("Cannot construct MEAFLOW72 main-13 control; missing usable data: " + json.dumps(missing_main))
    # Keep partial-history MEAFLOW72 assets in the fixed control, but only admit candidates
    # with >=99% 24-month mark/funding coverage to the low-liquidity selection pool.
    eligible = sorted(s for s in loaded if coverage_report[s]["passed"])
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(load_daily, s, months): s for s in loaded}
        daily, daily_errors = {}, {}
        for i, future in enumerate(cf.as_completed(futures), 1):
            symbol, rows, missing = future.result()
            daily[symbol] = rows
            if missing:
                daily_errors[symbol] = missing
            print(f"DAILY_PROGRESS {i}/{len(futures)}", flush=True)

    initial_day = START.date()
    initial_scores = {s: median_volume(daily[s], initial_day) for s in eligible}
    initial_scores = {s:v for s,v in initial_scores.items() if v is not None}
    candidate_pool = sorted(initial_scores)
    if len(candidate_pool) < 13:
        raise RuntimeError(f"Only {len(candidate_pool)} symbols have >=99% market coverage and a complete pre-test 30-day volume window; need 13.")
    initial_rank = sorted(candidate_pool, key=lambda s: (initial_scores[s], s))
    initial_low13 = initial_rank[:13]

    # Re-evaluate every six calendar months, using only the previous 30 completed UTC daily candles.
    scan_dates = []
    scan_day = add_months(initial_day, 6)
    while scan_day < END.date():
        scan_dates.append(scan_day)
        scan_day = add_months(scan_day, 6)
    schedule = []
    scan_audit = []
    for day in scan_dates:
        scores_raw = {s: median_volume(daily[s], day) for s in candidate_pool}
        scores_raw = {s:v for s,v in scores_raw.items() if v is not None}
        if len(scores_raw) < 13:
            raise RuntimeError(f"Only {len(scores_raw)} valid 30-day liquidity scores at {day}; need at least 13.")
        # The simulator ranks larger scores first. Negating volume makes the least-liquid coin rank first.
        scores = {s: -v for s,v in scores_raw.items()}
        ranked = sorted(scores, key=lambda s: (-scores[s], s))
        timestamp = int(dt.datetime.combine(day, dt.time(), tzinfo=dt.timezone.utc).timestamp() * 1000)
        schedule.append({"timestamp": timestamp, "scores": scores, "ranked": ranked})
        scan_audit.append({
            "date_utc": day.isoformat(),
            "lookback_start": (day-dt.timedelta(days=30)).isoformat(),
            "lookback_end_exclusive": day.isoformat(),
            "scored_symbols": len(scores_raw),
            "lowest_liquidity_outsider": ranked[0],
            "median_daily_quote_volume_usdt": round(scores_raw[ranked[0]], 2)
        })

    data = {s: loaded[s] for s in sorted(loaded)}
    period = (PERIOD_START_MS, PERIOD_END_MS - 1)
    common = dict(
        lev=LEVERAGE, fee_bp=FEE_BP, slip_bp=SLIP_BP,
        regime_policy=POLICY, sideways_action="hold",
        stop_loss_roe=SL, take_profit_roe=TP,
        positions_per_side=POSITIONS_PER_SIDE
    )
    print("RUN MEAFLOW72 current fixed-13 control", flush=True)
    main_control = sim.run(data, period, trade_universe=MEAFLOW72_MAIN_13, **common)
    print("RUN static initial low-liquidity 13 control", flush=True)
    static_low13 = sim.run(data, period, trade_universe=initial_low13, **common)
    print("RUN semiannual low-liquidity rotation with close-then-activate", flush=True)
    dynamic_low13 = sim.run(
        data, period, trade_universe=initial_low13,
        liquidity_schedule=schedule, liquidity_candidates_per_scan=1, **common
    )
    results = {
        "MEAFLOW72_current_fixed_13_control": main_control,
        "static_initial_low_liquidity_13": static_low13,
        "EXP112_semiannual_low_liquidity_exit_wait": dynamic_low13
    }
    comparisons = {}
    for label, base in (("vs_MEAFLOW72_current_fixed13", main_control),
                        ("vs_static_initial_low13", static_low13)):
        comparisons[label] = {
            "delta_final_equity_usdt": round(dynamic_low13["end_equity_usdt"]-base["end_equity_usdt"],6),
            "delta_net_return_pp": round(dynamic_low13["net_return_pct"]-base["net_return_pct"],4),
            "max_drawdown_improvement_pp": round(dynamic_low13["max_drawdown_pct"]-base["max_drawdown_pct"],4),
            "passes_dual_gate": dynamic_low13["net_return_pct"] > base["net_return_pct"] and dynamic_low13["max_drawdown_pct"] > base["max_drawdown_pct"]
        }

    report = {
        "experiment": "EXP-112 24-month lowest-liquidity 13-coin portfolio with semiannual exit-wait replacement",
        "branch": "research/exp112-semiannual-low-liquidity",
        "period_utc": {"start": START.isoformat(), "end_exclusive": END.isoformat(), "calendar_days": (END-START).days},
        "initial_equity_usdt": INITIAL, "leverage": LEVERAGE,
        "costs": {"commission_bp_one_way": FEE_BP, "slippage_bp_one_way": SLIP_BP},
        "stop_take_profit": {"stop_loss_roe_pct": SL, "take_profit_roe_pct": TP, "basis": "ROE percent of initial position margin"},
        "positions_per_side": POSITIONS_PER_SIDE, "regime_policy": POLICY,
        "regime_definition": "Trailing 30-day BTC mark-price return > +5% bull, < -5% bear, otherwise sideways; insufficient history unknown.",
        "sideways_policy": "Hold existing positions; do not add new positions while sideways.",
        "candidate_union": {
            "EXP109_raw_candidate_screen": EXP109_CANDIDATE_SCREEN,
            "MEAFLOW72_current_main_13": MEAFLOW72_MAIN_13,
            "union_symbol_count": len(SYMBOLS),
            "loaded_symbol_count": len(loaded),
            "full_24m_eligible_candidate_count": len(candidate_pool),
            "full_24m_eligible_candidate_pool": candidate_pool,
            "symbols_without_full_24m_coverage": {s:coverage_report.get(s, errors.get(s)) for s in SYMBOLS if s not in candidate_pool}
        },
        "liquidity_method": "Median daily USDT quote volume over the 30 completed UTC daily candles immediately before each selection timestamp. Lower volume ranks as lower liquidity. No future test-period candles are used.",
        "initial_selection": {"date_utc": initial_day.isoformat(), "lowest_liquidity_13": initial_low13,
                              "scores_usdt": {s: round(initial_scores[s],2) for s in initial_low13}},
        "semiannual_scans": scan_audit,
        "replacement_rule": "At each six-calendar-month scan, consider exactly one outsider: the currently least-liquid eligible coin. Compare it with the most-liquid active coin. Replace only if the outsider is less liquid. If outgoing coin has an open position, freeze its existing quantity, prohibit new entries/add-ons, and activate incoming only after the outgoing position naturally closes by SL/TP. Active universe remains exactly 13.",
        "coverage_report": coverage_report, "data_errors": errors,
        "missing_monthly_archives": missing_archives, "daily_archive_errors": daily_errors,
        "results": {k:{q:v.get(q) for q in (
            "end_equity_usdt","net_return_pct","max_drawdown_pct","stop_loss_exits","take_profit_exits",
            "liquidated","price_pnl_usdt","funding_pnl_usdt","trading_fees_usdt","slippage_usdt",
            "rebalance_count","hourly_adverse_checks","market_regime_attribution","liquidity_scans",
            "completed_liquidity_swaps","pending_liquidity_swaps_at_end","final_trade_universe"
        )} for k,v in results.items()},
        "comparisons": comparisons,
        "exit_wait_audit": {
            "completed_swap_count": len(dynamic_low13["completed_liquidity_swaps"]),
            "pending_swap_count_at_end": len(dynamic_low13["pending_liquidity_swaps_at_end"]),
            "completed_swaps": dynamic_low13["completed_liquidity_swaps"],
            "pending_swaps": dynamic_low13["pending_liquidity_swaps_at_end"]
        },
        "full_results": results,
        "acceptance_rule": "Primary pass requires both higher net return and less-negative hourly adverse-mark max DD than the matched MEAFLOW72 current fixed-13 control. Static initial low-13 is a secondary diagnostic.",
        "limitations": [
            "The 24-month candidate pool includes only symbols with >=99% mark and funding coverage and a complete pre-test 30-day liquidity window. Partial-history assets remain in the MEAFLOW72 fixed control if usable, but are excluded from low-liquidity candidate ranking.",
            "The candidate screen inherits the historical EXP-099 validated universe and may contain survivorship/listing-history bias.",
            "Binance Vision archive availability does not prove exact historical contract eligibility.",
            "Hourly OHLC and static maintenance-margin/liquidation assumptions approximate rather than reproduce Binance's liquidation engine.",
            "No live orders are placed; no simulated liquidation does not prove live safety."
        ],
        "runtime_seconds": round(time.time()-started,2)
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("REPORT", OUT, flush=True)

if __name__ == "__main__":
    main()
