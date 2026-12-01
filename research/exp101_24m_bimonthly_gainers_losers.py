#!/usr/bin/env python3
"""EXP-101: 24-month replay of every-60-day single-best gainer and loser replacement rules."""
from __future__ import annotations
import concurrent.futures as cf
import csv, datetime as dt, io, json, math, statistics, time, zipfile
from pathlib import Path
import funding_carry_liquidation_exp100 as sim

BASE = "https://data.binance.vision"
START = dt.datetime(2024, 11, 1, tzinfo=dt.timezone.utc)
END = dt.datetime(2026, 11, 1, tzinfo=dt.timezone.utc)
LOOKBACK_START = dt.date(2024, 10, 2)
DAILY_MONTHS = list(sim.months_between("2024-10", "2026-10"))
DATA_MONTHS = list(sim.months_between("2024-10", "2026-10"))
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
# and plausibly listed before the 24-month window. Full-window coverage is revalidated below.
CANDIDATE_SCREEN = [
 "BTCUSDT","SOLUSDT","ZECUSDT","DOGEUSDT","BNBUSDT","ADAUSDT","1000PEPEUSDT",
 "WLDUSDT","AAVEUSDT","UNIUSDT","AVAXUSDT","TAOUSDT","XLMUSDT","DOTUSDT",
 "FILUSDT","INJUSDT","1000SHIBUSDT","1000BONKUSDT","TLMUSDT","XMRUSDT",
 "TIAUSDT","LDOUSDT","HBARUSDT","OPUSDT","ETCUSDT","WIFUSDT",
 "ETHUSDT","XRPUSDT","LINKUSDT","LTCUSDT","BCHUSDT","TRXUSDT"
]
ROOT = Path("research-output/exp100-cache")
OUT = Path("research-results/exp101_24m_bimonthly_gainers_losers.json")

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
    print("EXP100: load 24 months of Binance Vision funding and mark-price data", flush=True)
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
        raise RuntimeError("Protected MEAFLOW72 fixed-13 control lacks >=99% 24-month coverage: "+json.dumps({s:errors.get(s) for s in missing_fixed}))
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

    gainer_schedule = []
    loser_schedule = []
    scan_dates = []
    scan_day = start_day + dt.timedelta(days=60)
    while scan_day < END.date():
        scores = {s:median_score(daily[s],scan_day) for s in candidate_pool}
        scores = {s:v for s,v in scores.items() if v is not None}
        if len(scores) < 14:
            raise RuntimeError(f"Only {len(scores)} complete candidate scores at {scan_day}; need at least 14.")
        returns = {s:momentum_score(daily[s],scan_day) for s in candidate_pool}
        returns = {s:v for s,v in returns.items() if v is not None}
        if len(returns) < 14:
            raise RuntimeError(f"Only {len(returns)} complete momentum scores at {scan_day}; need at least 14.")
        gainer_ranked = sorted(returns,key=lambda s:(-returns[s],s))
        loser_scores = {s:-v for s,v in returns.items()}  # higher score means a more extreme loser
        loser_ranked = sorted(loser_scores,key=lambda s:(-loser_scores[s],s))
        timestamp = int(dt.datetime.combine(scan_day,dt.time(),tzinfo=dt.timezone.utc).timestamp()*1000)
        gainer_schedule.append({"timestamp":timestamp,"scores":returns,"ranked":gainer_ranked})
        loser_schedule.append({"timestamp":timestamp,"scores":loser_scores,"ranked":loser_ranked})
        scan_dates.append({"date_utc":scan_day.isoformat(),"lookback_start":(scan_day-dt.timedelta(days=30)).isoformat(),"lookback_end_exclusive":scan_day.isoformat(),"scored_symbols":len(returns),"top_gainer":gainer_ranked[0],"top_gainer_return_pct":round(returns[gainer_ranked[0]]*100,4),"top_loser":loser_ranked[0],"top_loser_return_pct":round(-loser_scores[loser_ranked[0]]*100,4)})
        scan_day += dt.timedelta(days=60)

    data = loaded
    period = (int(START.timestamp()*1000),int(END.timestamp()*1000)-1)
    common = dict(lev=LEVERAGE,fee_bp=FEE_BP,slip_bp=SLIP_BP,
                  regime_policy=POLICY,sideways_action="hold",
                  stop_loss_roe=SL,take_profit_roe=TP,positions_per_side=POSITIONS_PER_SIDE)
    print("RUN MEAFLOW72 fixed-13 control",flush=True)
    fixed_control = sim.run(data,period,trade_universe=FIXED_13,**common)
    print("RUN static initial liquidity top-13 control",flush=True)
    static_control = sim.run(data,period,trade_universe=top13,**common)
    print("RUN EXP-101 60-day single-best gainer refresh",flush=True)
    gainers = sim.run(data,period,trade_universe=top13,liquidity_schedule=gainer_schedule,**common)
    print("RUN EXP-101 60-day single-best loser refresh",flush=True)
    losers = sim.run(data,period,trade_universe=top13,liquidity_schedule=loser_schedule,**common)
    results = {"MEAFLOW72_fixed_13_control":fixed_control,
               "static_initial_liquidity_top13_control":static_control,
               "EXP101_24m_bimonthly_single_best_gainer_exit_wait":gainers,
               "EXP101_24m_bimonthly_single_best_loser_exit_wait":losers}
    comparisons = {}
    for candidate_name,candidate in (("gainers",gainers),("losers",losers)):
      comparisons[candidate_name] = {}
      for label,base in (("vs_MEAFLOW72_fixed13",fixed_control),("vs_static_initial_top13",static_control)):
        comparisons[candidate_name][label] = {
            "delta_final_equity_usdt":round(candidate["end_equity_usdt"]-base["end_equity_usdt"],6),
            "delta_net_return_pp":round(candidate["net_return_pct"]-base["net_return_pct"],4),
            "max_drawdown_improvement_pp":round(candidate["max_drawdown_pct"]-base["max_drawdown_pct"],4),
            "passes_dual_gate":candidate["net_return_pct"]>base["net_return_pct"] and candidate["max_drawdown_pct"]>base["max_drawdown_pct"]
        }
    report = {
      "experiment":"EXP-101 — 24-month every-60-day single-best gainer and loser refresh with exit-wait",
      "branch":"research/exp101-60d-gainers-losers",
      "period_utc":{"start":START.isoformat(),"end_exclusive":END.isoformat(),"calendar_days":(END-START).days},
      "initial_equity_usdt":INITIAL,"leverage":LEVERAGE,
      "costs":{"commission_bp_one_way":FEE_BP,"slippage_bp_one_way":SLIP_BP},
      "stop_take_profit":{"stop_loss_roe_pct":SL,"take_profit_roe_pct":TP,"basis":"ROE percent of initial position margin"},
      "positions_per_side":POSITIONS_PER_SIDE,"regime_policy":POLICY,
      "regime_definition":"Trailing 30-day BTC mark-price return > +5% bull, < -5% bear, otherwise sideways; insufficient history unknown.",
      "sideways_policy":"Hold existing positions; do not add new positions while sideways.",
      "selection_method":"Initial 13 remain the EXP-100 30-day median quote-volume top-13, so the dynamic selection method is the only changed factor. Every 60 days calculate each validated candidate’s trailing 30-calendar-day close-to-close return from completed UTC daily candles. Run two separate variants: (A) highest-return outsider (gainer) versus lowest-return incumbent; (B) lowest-return outsider (loser) versus highest-return incumbent. Only one outsider is evaluated per scan in each variant; swap only when the outsider ranks strictly more extreme. If outgoing position is open, freeze its quantity and block new entries/add-ons until natural exit. No future candle data is used.",
      "candidate_screen":CANDIDATE_SCREEN,
      "validated_candidate_pool":candidate_pool,
      "initial_universe":top13,
      "initial_scores":initial_scores,
      "bi_monthly_scan_dates":scan_dates,
      "momentum_method":{"lookback_calendar_days":30,"price_field":"daily close","gainers_variant":"highest trailing 30-day return outsider replaces weakest-return incumbent","losers_variant":"lowest trailing 30-day return outsider replaces strongest-return incumbent","max_candidates_per_scan_per_variant":1},
      "coverage_validation":cov_report,
      "data_errors":errors,
      "daily_archive_errors":daily_errors,
      "results":{k:{q:v.get(q) for q in ("end_equity_usdt","net_return_pct","max_drawdown_pct","stop_loss_exits","take_profit_exits","liquidated","price_pnl_usdt","funding_pnl_usdt","trading_fees_usdt","slippage_usdt","rebalance_count","hourly_adverse_checks","market_regime_attribution","liquidity_scans","completed_liquidity_swaps","pending_liquidity_swaps_at_end","final_trade_universe")} for k,v in results.items()},
      "comparisons":comparisons,
      "full_results":results,
      "acceptance_rule":"Each variant must exceed matched MEAFLOW72 net return AND have less-negative hourly adverse-mark max drawdown. Both conditions are mandatory.",
      "limitations":[
        "Candidate screen is inherited from the EXP-099 2026 validated top-50; this creates survivorship and hindsight-universe bias despite all trading decisions and liquidity scores being timestamp-causal.",
        "Symbols are retained only if mark and funding coverage each meet >=99% across the full 24-month window; this is a strict historical data-availability screen.",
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
