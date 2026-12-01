#!/usr/bin/env python3
"""EXP-109 four-year replay; 60-day cadence is primary, 90-day is diagnostic."""
from __future__ import annotations
import concurrent.futures as cf
import csv, datetime as dt, io, json, math, statistics, time, zipfile
from pathlib import Path
import exp109_peak_simulator as sim

BASE = "https://data.binance.vision"
START = dt.datetime(2022, 11, 1, tzinfo=dt.timezone.utc)
END = dt.datetime(2026, 11, 1, tzinfo=dt.timezone.utc)
LOOKBACK_START = dt.date(2022, 10, 2)
DAILY_MONTHS = list(sim.months_between("2022-10", "2026-10"))
DATA_MONTHS = list(sim.months_between("2022-10", "2026-10"))
INITIAL = 100.0
LEVERAGE = 3.0
SL = 60.0
TP = 10.0
FEE_BP = 5
SLIP_BP = 2
POSITIONS_PER_SIDE = 2
POLICY = {"bull": "both", "bear": "short_only", "sideways": "hold", "unknown": "flat"}
FIXED_13 = ["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
# Frozen historical candidate screen: symbols previously present in EXP-099's validated top-50
# and plausibly listed before the 48-month window. Full-window coverage is revalidated below.
CANDIDATE_SCREEN = [
 "BTCUSDT","SOLUSDT","ZECUSDT","DOGEUSDT","BNBUSDT","ADAUSDT","1000PEPEUSDT",
 "WLDUSDT","AAVEUSDT","UNIUSDT","AVAXUSDT","TAOUSDT","XLMUSDT","DOTUSDT",
 "FILUSDT","INJUSDT","1000SHIBUSDT","1000BONKUSDT","TLMUSDT","XMRUSDT",
 "TIAUSDT","LDOUSDT","HBARUSDT","OPUSDT","ETCUSDT","WIFUSDT",
 "ETHUSDT","XRPUSDT","LINKUSDT","LTCUSDT","BCHUSDT","TRXUSDT"
]
ROOT = Path("research-output/exp100-cache")
OUT = Path("research-results/exp109_4y_one_coin_loser.json")

def fetch_daily(symbol):
    rows = {}
    for month in DAILY_MONTHS:
        path = ROOT / "daily" / symbol / f"{month}.zip"
        url = f"{BASE}/data/futures/um/monthly/klines/{symbol}/1d/{symbol}-1d-{month}.zip"
        try:
            if not path.exists():
                path.parent.mkdir(parents=True, exist_ok=True)
                import urllib.request
                req = urllib.request.Request(url, headers={"User-Agent":"MEAFLOW-EXP100/1.0"})
                with urllib.request.urlopen(req, timeout=90) as response:
                    path.write_bytes(response.read())
            with zipfile.ZipFile(path) as archive:
                name = next(n for n in sorted(archive.namelist()) if n.endswith(".csv"))
                payload = archive.read(name).decode("utf-8-sig")
            for row in csv.reader(io.StringIO(payload)):
                try:
                    ts = int(float(row[0]))
                    day = dt.datetime.fromtimestamp(ts/1000, dt.timezone.utc).date()
                    close = float(row[4])
                    volume = float(row[7])
                    if LOOKBACK_START <= day < END.date() and math.isfinite(volume) and volume > 0 and math.isfinite(close) and close > 0:
                        rows[day] = {"quote_volume": volume, "close": close}
                except (ValueError, IndexError, OverflowError):
                    continue
        except Exception as exc:
            return symbol, rows, f"{month}: {exc!r}"
    return symbol, rows, None

def coverage(symbol, fund, marks):
    start_ms = int(START.timestamp()*1000)
    end_ms = int(END.timestamp()*1000)
    expected_hours = (end_ms-start_ms)//3_600_000
    mark_count = sum(start_ms <= t < end_ms for t in marks)
    mark_ratio = mark_count/expected_hours
    funding_times = sorted(t for t in fund if start_ms <= t < end_ms)
    diffs = [b-a for a,b in zip(funding_times,funding_times[1:]) if b>a]
    if not diffs:
        return {"passed":False,"mark_coverage_pct":round(mark_ratio*100,4),"funding_count":len(funding_times),"reason":"no_funding_events"}
    interval = statistics.median(diffs)
    expected_funding = round((end_ms-start_ms)/interval)
    funding_ratio = len(funding_times)/expected_funding if expected_funding else 0
    max_gap = max(diffs)/interval if interval else math.inf
    passed = mark_ratio >= .99 and funding_ratio >= .99 and max_gap <= 2.01
    return {"passed":passed,"mark_coverage_pct":round(mark_ratio*100,4),
            "funding_count":len(funding_times),"funding_coverage_pct":round(funding_ratio*100,4),
            "inferred_funding_interval_hours":round(interval/3_600_000,4),
            "max_funding_gap_multiple":round(max_gap,4),"reason":"ok" if passed else "coverage_below_99pct_or_gap"}

def median_score(daily, day):
    window = [day-dt.timedelta(days=i) for i in range(30,0,-1)]
    if not all(d in daily for d in window):
        return None
    return statistics.median(daily[d]["quote_volume"] for d in window)

def momentum_score(daily, day):
    # Causal trailing 30-calendar-day close-to-close return; use only completed UTC daily candles.
    end_day = day - dt.timedelta(days=1)
    start_day = day - dt.timedelta(days=31)
    if start_day not in daily or end_day not in daily:
        return None
    start_close = daily[start_day]["close"]
    end_close = daily[end_day]["close"]
    return end_close / start_close - 1.0

def main():
    started = time.time()
    symbols = sorted(set(CANDIDATE_SCREEN + FIXED_13))
    print("EXP109-4Y: load 48 months of Binance Vision funding and mark-price data", flush=True)
    loaded, errors, cov_report = {}, {}, {}
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(sim.load_symbol,s,DATA_MONTHS,ROOT/"market"):s for s in symbols}
        for i, future in enumerate(cf.as_completed(futures),1):
            symbol = futures[future]
            try:
                _, funding, marks = future.result()
                cov = coverage(symbol,funding,marks)
                cov_report[symbol] = cov
                if cov["passed"]:
                    loaded[symbol] = {"fund":funding,"marks":marks}
                else:
                    errors[symbol] = cov["reason"]
            except Exception as exc:
                errors[symbol] = repr(exc)
            print(f"MARK_FUNDING_PROGRESS {i}/{len(symbols)}", flush=True)

    # Deterministic insertion order: never let asynchronous download completion order affect simulator tie-breaks.
    loaded = {s: loaded[s] for s in sorted(loaded)}
    missing_fixed = [s for s in FIXED_13 if s not in loaded]
    if missing_fixed:
        raise RuntimeError("Protected MEAFLOW72 fixed-13 control lacks >=99% 48-month coverage: "+json.dumps({s:errors.get(s) for s in missing_fixed}))
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(fetch_daily,s):s for s in loaded}
        daily, daily_errors = {}, {}
        for i, future in enumerate(cf.as_completed(futures),1):
            symbol, rows, err = future.result()
            if err:
                daily_errors[symbol] = err
            else:
                daily[symbol] = rows
            print(f"DAILY_PROGRESS {i}/{len(futures)}", flush=True)

    daily = {s: daily[s] for s in sorted(daily)}

    start_day = START.date()
    initial_scores = {s:median_score(daily[s],start_day) for s in daily if s in daily}
    initial_scores = {s:v for s,v in initial_scores.items() if v is not None}
    if len(initial_scores) < 14:
        raise RuntimeError(f"Only {len(initial_scores)} symbols have full-window coverage and complete initial 30-day volume; need at least 14.")
    ranked_initial = sorted(initial_scores,key=lambda s:(-initial_scores[s],s))
    top13 = ranked_initial[:13]
    candidate_pool = sorted(initial_scores)
    if "BTCUSDT" not in top13:
        raise RuntimeError("BTCUSDT is not in the initial top-13; refuse to silently change the regime benchmark portfolio.")

    schedules = {}
    scan_reports = {}
    for cadence_days, label in ((60, "60d"), (90, "90d")):
        schedule = []
        scan_dates = []
        scan_day = start_day + dt.timedelta(days=cadence_days)
        while scan_day < END.date():
            returns = {s:momentum_score(daily[s],scan_day) for s in candidate_pool}
            returns = {s:v for s,v in returns.items() if v is not None}
            if len(returns) < 14:
                raise RuntimeError(f"Only {len(returns)} complete 30-day return scores at {scan_day}; need at least 14.")
            # Negated return: worst performers rank first as incoming losers;
            # best-performing incumbents rank last and are the replacement targets.
            scores = {s:-v for s,v in returns.items()}
            ranked = sorted(scores,key=lambda s:(-scores[s],s))
            timestamp = int(dt.datetime.combine(scan_day,dt.time(),tzinfo=dt.timezone.utc).timestamp()*1000)
            schedule.append({"timestamp":timestamp,"scores":scores,"ranked":ranked})
            scan_dates.append({"date_utc":scan_day.isoformat(),"lookback_start":(scan_day-dt.timedelta(days=30)).isoformat(),"lookback_end_exclusive":scan_day.isoformat(),"scored_symbols":len(scores),"bottom_one_loser":[{"symbol":s,"return_pct":round(returns[s]*100,6)} for s in ranked[:1]]})
            scan_day += dt.timedelta(days=cadence_days)
        schedules[label] = schedule
        scan_reports[label] = scan_dates

    data = loaded
    period = (int(START.timestamp()*1000),int(END.timestamp()*1000)-1)
    common = dict(lev=LEVERAGE,fee_bp=FEE_BP,slip_bp=SLIP_BP,
                  regime_policy=POLICY,sideways_action="hold",
                  stop_loss_roe=SL,take_profit_roe=TP,positions_per_side=POSITIONS_PER_SIDE)
    print("RUN MEAFLOW72 fixed-13 control",flush=True)
    fixed_control = sim.run(data,period,trade_universe=FIXED_13,**common)
    print("RUN static initial liquidity top-13 control",flush=True)
    static_control = sim.run(data,period,trade_universe=top13,**common)
    print("RUN EXP-109 4-year 60-day single-loser rotation",flush=True)
    quarterly = sim.run(data,period,trade_universe=top13,liquidity_schedule=schedules["60d"],liquidity_candidates_per_scan=1,**common)
    print("RUN EXP-110 4-year 90-day diagnostic rotation",flush=True)
    semiannual = sim.run(data,period,trade_universe=top13,liquidity_schedule=schedules["90d"],liquidity_candidates_per_scan=1,**common)
    results = {"MEAFLOW72_fixed_13_control":fixed_control,
               "static_initial_liquidity_top13_control":static_control,
               "EXP109_60d_one_loser":quarterly,
               "EXP110_90d_one_loser":semiannual}
    comparisons = {}
    for candidate_name,candidate in (("EXP109_60d_one_loser",quarterly),("EXP110_90d_one_loser",semiannual)):
        for label,base in (("vs_MEAFLOW72_fixed13",fixed_control),("vs_static_initial_top13",static_control)):
            comparisons[candidate_name+"_"+label] = {
                "delta_final_equity_usdt":round(candidate["end_equity_usdt"]-base["end_equity_usdt"],6),
                "delta_net_return_pp":round(candidate["net_return_pct"]-base["net_return_pct"],4),
                "max_drawdown_improvement_pp":round(candidate["max_drawdown_pct"]-base["max_drawdown_pct"],4),
                "passes_dual_gate":candidate["net_return_pct"]>base["net_return_pct"] and candidate["max_drawdown_pct"]>base["max_drawdown_pct"]
            }

    report = {
      "experiment":"EXP-109 four-year peak-equity timestamp diagnostic (measurement-only replay): 60-day single-candidate trailing-return loser rotation; 90-day cadence retained as secondary diagnostic",
      "branch":"research/exp109-4y-peak-date",\n      "measurement_definition":"Peak equity is the highest portfolio equity recorded at hourly mark-price closes, funding settlements, realized exits and rebalance-cost timestamps. Adverse intrabar OHLC extremes are used for drawdown stress, not treated as realizable peak equity.",
      "period_utc":{"start":START.isoformat(),"end_exclusive":END.isoformat(),"calendar_days":(END-START).days},
      "initial_equity_usdt":INITIAL,"leverage":LEVERAGE,
      "costs":{"commission_bp_one_way":FEE_BP,"slippage_bp_one_way":SLIP_BP},
      "stop_take_profit":{"stop_loss_roe_pct":SL,"take_profit_roe_pct":TP,"basis":"ROE percent of initial position margin"},
      "positions_per_side":POSITIONS_PER_SIDE,"regime_policy":POLICY,
      "regime_definition":"Trailing 30-day BTC mark-price return > +5% bull, < -5% bear, otherwise sideways; insufficient history unknown.",
      "sideways_policy":"Hold existing positions; do not add new positions while sideways.",
      "selection_method":"Initial active universe is the 30-day median quote-volume top-13. At each scan, rank the validated candidate pool by close-to-close return over the prior 30 completed UTC daily candles. Consider exactly one outsider: the single lowest-return candidate. Compare it with the single highest-return incumbent; replace that incumbent only when the incoming candidate has strictly lower trailing return. The active trading universe always remains exactly 13. If the outgoing coin has an open position, freeze its existing quantity, block new entries/add-ons, and keep the incoming coin outside the active universe until natural TP/SL closure; then remove outgoing and activate incoming, eligible at the next rebalance. Scoring is causal; no future daily candle is used.",
      "candidate_screen":CANDIDATE_SCREEN,
      "validated_candidate_pool":candidate_pool,
      "initial_universe":top13,
      "initial_scores":initial_scores,
      "scan_dates_by_cadence":scan_reports,
      "loser_selection_method":{"lookback_calendar_days":30,"metric":"30-day close-to-close price return","variant":"one lowest-return outsider replaces one highest-return incumbent only if its return is strictly lower","max_candidates_per_scan":1,"active_universe_size":13},
      "coverage_validation":cov_report,
      "data_errors":errors,
      "daily_archive_errors":daily_errors,
      "results":{k:{q:v.get(q) for q in ("end_equity_usdt","peak_equity_usdt","peak_timestamp_utc","peak_day_from_start","net_return_pct","max_drawdown_pct","stop_loss_exits","take_profit_exits","liquidated","price_pnl_usdt","funding_pnl_usdt","trading_fees_usdt","slippage_usdt","rebalance_count","hourly_adverse_checks","market_regime_attribution","liquidity_scans","completed_liquidity_swaps","pending_liquidity_swaps_at_end","final_trade_universe")} for k,v in results.items()},
      "comparisons":comparisons,
      "exit_wait_audit":{"EXP109_60d":{"completed_swap_count":len(quarterly["completed_liquidity_swaps"]),"pending_swap_count_at_end":len(quarterly["pending_liquidity_swaps_at_end"]),"completed_swaps":quarterly["completed_liquidity_swaps"],"pending_swaps":quarterly["pending_liquidity_swaps_at_end"]},"EXP110_90d":{"completed_swap_count":len(semiannual["completed_liquidity_swaps"]),"pending_swap_count_at_end":len(semiannual["pending_liquidity_swaps_at_end"]),"completed_swaps":semiannual["completed_liquidity_swaps"],"pending_swaps":semiannual["pending_liquidity_swaps_at_end"]}},
      "full_results":results,
      "acceptance_rule":"Each cadence must exceed matched MEAFLOW72 net return AND have less-negative hourly adverse-mark max drawdown. Both conditions are mandatory.",
      "limitations":[
        "Candidate screen is inherited from the EXP-099 2026 validated top-50; this creates survivorship and hindsight-universe bias despite all trading decisions and trailing 30-day return scores being timestamp-causal.",
        "Symbols are retained only if mark and funding coverage each meet >=99% across the full 48-month window; this is a strict historical data-availability screen.",
        "Binance Vision public archives establish data availability but not exact historical contract eligibility.",
        "Hourly OHLC and static 0.5% maintenance-margin / 1% liquidation-fee assumptions approximate, not reproduce, Binance's liquidation engine.",
        "No live orders are placed; no simulated liquidation does not prove live safety."
      ],
      "runtime_seconds":round(time.time()-started,2)
    }
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("REPORT",OUT,flush=True)

if __name__ == "__main__":
    main()
