#!/usr/bin/env python3
"""EXP-111: Compare high- vs low-liquidity cohorts within MEAFLOW72's fixed 13 coins."""
from __future__ import annotations
import concurrent.futures as cf
import csv, datetime as dt, io, json, math, statistics, time, zipfile
from pathlib import Path
import funding_carry_liquidation_exp103_104 as sim

BASE = "https://data.binance.vision"
START = dt.datetime(2024, 11, 1, tzinfo=dt.timezone.utc)
END = dt.datetime(2026, 11, 1, tzinfo=dt.timezone.utc)
LOOKBACK_START = dt.date(2024, 10, 2)
MONTHS = list(sim.months_between("2024-10", "2026-10"))
INITIAL = 100.0
LEVERAGE = 3.0
SL = 60.0
TP = 10.0
FEE_BP = 5
SLIP_BP = 2
POSITIONS_PER_SIDE = 2
POLICY = {"bull": "both", "bear": "short_only", "sideways": "hold", "unknown": "flat"}
FIXED_13 = ["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
ROOT = Path("research-output/exp111-cache")
OUT = Path("research-results/exp111_liquidity_high_vs_low.json")

def fetch_daily(symbol):
    rows = {}
    for month in MONTHS:
        path = ROOT / "daily" / symbol / f"{month}.zip"
        url = f"{BASE}/data/futures/um/monthly/klines/{symbol}/1d/{symbol}-1d-{month}.zip"
        try:
            if not path.exists():
                path.parent.mkdir(parents=True, exist_ok=True)
                import urllib.request
                req = urllib.request.Request(url, headers={"User-Agent":"MEAFLOW-EXP111/1.0"})
                with urllib.request.urlopen(req, timeout=90) as response:
                    path.write_bytes(response.read())
            with zipfile.ZipFile(path) as archive:
                name = next(n for n in sorted(archive.namelist()) if n.endswith(".csv"))
                payload = archive.read(name).decode("utf-8-sig")
            for row in csv.reader(io.StringIO(payload)):
                try:
                    ts = int(float(row[0]))
                    day = dt.datetime.fromtimestamp(ts/1000, dt.timezone.utc).date()
                    quote_volume = float(row[7])
                    if LOOKBACK_START <= day < END.date() and math.isfinite(quote_volume) and quote_volume > 0:
                        rows[day] = quote_volume
                except (ValueError, IndexError, OverflowError):
                    continue
        except Exception as exc:
            return symbol, rows, f"{month}: {exc!r}"
    return symbol, rows, None

def main():
    started = time.time()
    print("EXP-111: load fixed-13 Binance Vision funding and mark-price data", flush=True)
    loaded, errors, coverage = {}, {}, {}
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(sim.load_symbol,s,MONTHS,ROOT/"market"):s for s in FIXED_13}
        for i, future in enumerate(cf.as_completed(futures),1):
            symbol = futures[future]
            try:
                _, funding, marks = future.result()
                loaded[symbol] = {"fund":funding,"marks":marks}
            except Exception as exc:
                errors[symbol] = repr(exc)
            print(f"MARK_FUNDING_PROGRESS {i}/{len(FIXED_13)}", flush=True)
    loaded = {s:loaded[s] for s in FIXED_13 if s in loaded}
    if len(loaded) != 13:
        raise RuntimeError("Could not load all fixed-13 symbols: " + json.dumps(errors))
    start_ms, end_ms = int(START.timestamp()*1000), int(END.timestamp()*1000)
    expected_hours = (end_ms-start_ms)//3_600_000
    for s, data in loaded.items():
        count = sum(start_ms <= t < end_ms for t in data["marks"])
        coverage[s] = round(count/expected_hours*100,4)
        if coverage[s] < 99:
            raise RuntimeError(f"{s} mark coverage below 99%: {coverage[s]}%")

    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(fetch_daily,s):s for s in FIXED_13}
        daily, daily_errors = {}, {}
        for i, future in enumerate(cf.as_completed(futures),1):
            symbol, rows, err = future.result()
            if err: daily_errors[symbol] = err
            daily[symbol] = rows
            print(f"DAILY_PROGRESS {i}/{len(FIXED_13)}", flush=True)

    # Causal starting liquidity: median daily quote volume across the 30 completed UTC days
    # immediately before the fixed portfolio test starts (no test-period data leakage).
    lookback_days = [START.date()-dt.timedelta(days=i) for i in range(30,0,-1)]
    scores = {}
    for s in FIXED_13:
        if not all(d in daily[s] for d in lookback_days):
            raise RuntimeError(f"{s} missing one or more pre-test daily quote-volume observations")
        scores[s] = statistics.median(daily[s][d] for d in lookback_days)
    ranked = sorted(FIXED_13,key=lambda s:(-scores[s],s))
    high = ranked[:7]
    low = ranked[7:]
    if len(high) != 7 or len(low) != 6 or set(high)&set(low) or set(high+low)!=set(FIXED_13):
        raise RuntimeError("Liquidity cohort partition invalid")

    data = loaded
    period = (start_ms,end_ms-1)
    common = dict(lev=LEVERAGE,fee_bp=FEE_BP,slip_bp=SLIP_BP,
                  regime_policy=POLICY,sideways_action="hold",
                  stop_loss_roe=SL,take_profit_roe=TP,positions_per_side=POSITIONS_PER_SIDE)
    print("RUN MEAFLOW72 fixed-13 control",flush=True)
    control = sim.run(data,period,trade_universe=FIXED_13,**common)
    print("RUN high-liquidity 7-coin cohort",flush=True)
    high_result = sim.run(data,period,trade_universe=high,**common)
    print("RUN low-liquidity 6-coin cohort",flush=True)
    low_result = sim.run(data,period,trade_universe=low,**common)

    results = {"MEAFLOW72_fixed_13_control":control,
               "high_liquidity_top7":high_result,
               "low_liquidity_bottom6":low_result}
    comparisons = {}
    for name, candidate in (("high_liquidity_top7",high_result),("low_liquidity_bottom6",low_result)):
        comparisons[name+"_vs_MEAFLOW72"] = {
            "delta_final_equity_usdt":round(candidate["end_equity_usdt"]-control["end_equity_usdt"],6),
            "delta_net_return_pp":round(candidate["net_return_pct"]-control["net_return_pct"],4),
            "max_drawdown_improvement_pp":round(candidate["max_drawdown_pct"]-control["max_drawdown_pct"],4),
            "passes_dual_gate":candidate["net_return_pct"]>control["net_return_pct"] and candidate["max_drawdown_pct"]>control["max_drawdown_pct"]
        }
    report = {
      "experiment":"EXP-111 high- vs low-liquidity cohort comparison within MEAFLOW72 fixed 13",
      "branch":"research/exp111-liquidity-high-vs-low",
      "period_utc":{"start":START.isoformat(),"end_exclusive":END.isoformat(),"calendar_days":(END-START).days},
      "initial_equity_usdt":INITIAL,"leverage":LEVERAGE,
      "costs":{"commission_bp_one_way":FEE_BP,"slippage_bp_one_way":SLIP_BP},
      "stop_take_profit":{"stop_loss_roe_pct":SL,"take_profit_roe_pct":TP,"basis":"ROE percent of initial position margin"},
      "positions_per_side":POSITIONS_PER_SIDE,"regime_policy":POLICY,
      "regime_definition":"Trailing 30-day BTC mark-price return > +5% bull, < -5% bear, otherwise sideways; insufficient history unknown.",
      "sideways_policy":"Hold existing positions; do not add new positions while sideways.",
      "liquidity_metric":"Median daily quote asset volume (USDT) over the 30 completed UTC daily candles immediately before 2024-11-01; fixed once for the entire test.",
      "ranking_descending":ranked,
      "liquidity_scores_usdt":scores,
      "high_liquidity_cohort":high,
      "low_liquidity_cohort":low,
      "cohort_sizes":{"high":len(high),"low":len(low)},
      "coverage_mark_pct":coverage,"daily_archive_errors":daily_errors,"data_errors":errors,
      "results":{k:{q:v.get(q) for q in ("end_equity_usdt","net_return_pct","max_drawdown_pct","stop_loss_exits","take_profit_exits","liquidated","price_pnl_usdt","funding_pnl_usdt","trading_fees_usdt","slippage_usdt","rebalance_count","hourly_adverse_checks","market_regime_attribution","final_trade_universe")} for k,v in results.items()},
      "comparisons":comparisons,"full_results":results,
      "acceptance_rule":"High- and low-liquidity cohorts are compared separately with MEAFLOW72 fixed-13 control. A cohort only passes if both net return is higher and hourly adverse-mark max drawdown is less negative.",
      "limitations":[
        "The 13-symbol universe is fixed to MEAFLOW72's declared universe; cohorts are partitioned using only the 30 completed daily candles before the test start.",
        "The high cohort has 7 coins and the low cohort has 6 because the universe contains 13; cohort size and diversification are therefore not identical.",
        "This isolates liquidity rank but does not equalize coin-specific volatility or beta.",
        "Hourly OHLC and static maintenance-margin/liquidation assumptions approximate rather than reproduce Binance's liquidation engine.",
        "No live orders are placed; no simulated liquidation does not prove live safety."
      ],
      "runtime_seconds":round(time.time()-started,2)
    }
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("REPORT",OUT,flush=True)

if __name__ == "__main__":
    main()
