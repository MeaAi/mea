#!/usr/bin/env python3
"""EXP-091: 90-day Binance USD-M crypto-only 13/30/50 universe test.

CoinGecko's public coin list is used only as a conservative crypto-asset
classification cross-check. Binance Vision archive prefixes establish that
USD-M funding and mark-price series existed in the test window. This does not
claim an authoritative point-in-time Binance listing history.
"""
from __future__ import annotations
import concurrent.futures as cf
import csv, datetime as dt, io, json, math, statistics, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET, zipfile
from pathlib import Path
import funding_carry_liquidation_exp094 as sim

BASE = "https://data.binance.vision"
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
START = dt.datetime(2026, 8, 3, tzinfo=dt.timezone.utc)
END = dt.datetime(2026, 11, 1, tzinfo=dt.timezone.utc)  # exclusive
LOOKBACK_START = dt.date(2026, 7, 4)
LOOKBACK_END = dt.date(2026, 8, 3)  # exclusive
DAILY_MONTHS = ("2026-07", "2026-08")
DATA_MONTHS = list(sim.months_between("2026-07", "2026-10"))
INITIAL = 100.0
LEVERAGE = 3.0
SL = 60.0
TP = 10.0
FEE_BP = 5
SLIP_BP = 2
POSITIONS_PER_SIDE = 2
POLICY = {"bull": "both", "bear": "short_only", "sideways": "hold", "unknown": "flat"}
FIXED_13 = ["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
STABLES = {"USDT","USDC","BUSD","TUSD","FDUSD","USDP","DAI","USDE","UST","USTC","EUR","USDS","USDE"}
EXCLUDED_BASES = {
    "AAPL","TSLA","NVDA","MSFT","AMZN","GOOGL","GOOG","META","MSTR","COIN","HOOD","PLTR","AMD","INTC","NFLX","QQQ","SPY","SOXL","SQQQ","TQQQ",
    "XAU","XAG","GOLD","SILVER","OIL","WTI","BRENT","COPPER","PAXG","XAUT","USO","UNG","GLD","SLV"
}
BAD_NAME_TERMS = ("tokenized stock","tokenized equity","xstock","stock token","equity token","etf token","commodity token","gold token","silver token","oil token")
BENCHMARK_CRYPTO_BASES = {"BTC"}  # canonical benchmark assets override ticker-collision exclusion
EQUITY_DIRECTORY_URLS = (
    "https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt",
    "https://www.nasdaqtrader.com/dynamic/SymDir/otherlisted.txt",
)
CACHE = Path("research-output/exp091-cache")
OUT = Path("research-results/exp094_dynamic_top13_immediate_refill.json")
HISTORY_MONTHS = ("2026-07","2026-08","2026-09","2026-10")

def http(url, attempts=4):
    err = None
    for i in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "MEAFLOW-EXP091/1.0"})
            with urllib.request.urlopen(req, timeout=90) as r:
                return r.read()
        except Exception as exc:
            err = exc
            time.sleep(1 + 2*i)
    raise err

def archive_symbols():
    ns = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
    token, out = None, []
    while True:
        q = {"list-type":"2","prefix":"data/futures/um/monthly/klines/","delimiter":"/","max-keys":"1000"}
        if token: q["continuation-token"] = token
        root = ET.fromstring(http(S3 + "?" + urllib.parse.urlencode(q)))
        out.extend(x.text.rstrip("/").split("/")[-1] for x in root.findall("s3:CommonPrefixes/s3:Prefix", ns) if x.text)
        if root.findtext("s3:IsTruncated", default="false", namespaces=ns) != "true": break
        token = root.findtext("s3:NextContinuationToken", namespaces=ns)
    return sorted({s for s in out if s.endswith("USDT") and s[:-4].isalnum()})

def coingecko_crypto_symbols():
    raw = http("https://api.coingecko.com/api/v3/coins/list?include_platform=false")
    rows = json.loads(raw)
    by_symbol = {}
    for row in rows:
        sym = str(row.get("symbol","")).upper()
        name = str(row.get("name","")).lower()
        if sym:
            by_symbol.setdefault(sym, []).append(name)
    return by_symbol, len(rows)

def listed_equity_tickers():
    """Load Nasdaq + other US-exchange symbol directories; fail closed if unavailable."""
    tickers = set()
    source_counts = {}
    for url in EQUITY_DIRECTORY_URLS:
        raw = http(url).decode("utf-8-sig", errors="replace")
        lines = [line for line in raw.splitlines() if line and not line.startswith("File Creation Time")]
        if len(lines) < 2 or "|" not in lines[0]:
            raise RuntimeError(f"Unexpected equity directory format: {url}")
        count = 0
        for line in lines[1:]:
            fields = line.split("|")
            if not fields:
                continue
            symbol = fields[0].strip().upper()
            if not symbol or symbol in {"SYMBOL", "ACT SYMBOL"} or symbol.startswith("FILE CREATION"):
                continue
            normalized = symbol.replace(".", "").replace("-", "")
            if normalized.isalnum():
                tickers.add(normalized)
                count += 1
        source_counts[url.rsplit("/",1)[-1]] = count
    if not tickers:
        raise RuntimeError("US equity symbol directories returned no usable tickers; fail closed.")
    return tickers, source_counts


def normalized_base(symbol):
    base = symbol[:-4]
    # Binance multiplier contracts (e.g. 1000PEPE) represent the underlying crypto.
    for prefix in ("1000000", "100000", "10000", "1000"):
        if base.startswith(prefix) and len(base) > len(prefix):
            return base[len(prefix):]
    return base

def is_crypto_candidate(symbol, cg, equity_tickers):
    base = normalized_base(symbol)
    if not base or base in STABLES or base in EXCLUDED_BASES:
        return False, "stable_or_explicit_noncrypto_exclusion"
    if base in equity_tickers and base not in BENCHMARK_CRYPTO_BASES:
        return False, "ticker_collides_with_listed_us_equity_or_etf"
    names = cg.get(base)
    if not names:
        return False, "not_in_current_coingecko_active_list"
    if all(any(term in name for term in BAD_NAME_TERMS) for name in names):
        return False, "coingecko_name_indicates_tokenized_or_noncrypto"
    return True, "coingecko_symbol_match"

def read_daily(symbol):
    rows_by_day = {}
    for month in DAILY_MONTHS:
        key = f"data/futures/um/monthly/klines/{symbol}/1d/{symbol}-1d-{month}.zip"
        path = CACHE / "daily" / symbol / f"{month}.zip"
        try:
            if path.exists():
                payload = path.read_bytes()
            else:
                payload = http(BASE + "/" + key)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(payload)
            with zipfile.ZipFile(io.BytesIO(payload)) as zf:
                name = next(n for n in sorted(zf.namelist()) if n.endswith(".csv"))
                text = zf.read(name).decode("utf-8-sig")
            for row in csv.reader(io.StringIO(text)):
                try:
                    ts = int(float(row[0]))
                    day = dt.datetime.fromtimestamp(ts/1000, dt.timezone.utc).date()
                    quote_volume = float(row[7])
                    if LOOKBACK_START <= day < LOOKBACK_END and math.isfinite(quote_volume) and quote_volume > 0:
                        rows_by_day[day] = quote_volume
                except (ValueError, IndexError, OverflowError):
                    continue
        except Exception as exc:
            # A missing monthly archive is a data failure for this symbol, not zero volume.
            return symbol, None, f"{month}: {exc!r}"
    expected = [LOOKBACK_START + dt.timedelta(days=i) for i in range(30)]
    if any(day not in rows_by_day for day in expected):
        return symbol, rows_by_day, "incomplete_30d_quote_volume_lookback"
    median_volume = statistics.median(rows_by_day[d] for d in expected)
    return symbol, {"median_quote_volume_30d": median_volume, "daily_rows": len(rows_by_day)}, None

def read_daily_history(symbol):
    rows = {}
    for month in HISTORY_MONTHS:
        key = f"data/futures/um/monthly/klines/{symbol}/1d/{symbol}-1d-{month}.zip"
        path = CACHE / "history" / symbol / f"{month}.zip"
        if path.exists():
            payload = path.read_bytes()
        else:
            payload = http(BASE + "/" + key)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
        with zipfile.ZipFile(io.BytesIO(payload)) as zf:
            name = next(n for n in sorted(zf.namelist()) if n.endswith(".csv"))
            raw = zf.read(name).decode("utf-8-sig")
        for row in csv.reader(io.StringIO(raw)):
            try:
                ts = int(float(row[0]))
                day = dt.datetime.fromtimestamp(ts/1000, dt.timezone.utc).date()
                volume = float(row[7])
                if LOOKBACK_START <= day < END.date() and math.isfinite(volume) and volume > 0:
                    rows[day] = volume
            except (ValueError, IndexError, OverflowError):
                continue
    return symbol, rows

def make_dynamic_top13(history, eligible_symbols):
    selections = {}
    day = START.date()
    while day < END.date():
        window = [day-dt.timedelta(days=i) for i in range(30,0,-1)]
        ranked = []
        for symbol in eligible_symbols:
            rows = history.get(symbol,{})
            if all(d in rows for d in window):
                ranked.append((symbol,statistics.median(rows[d] for d in window)))
        ranked.sort(key=lambda x:(-x[1],x[0]))
        if len(ranked) < 13:
            raise RuntimeError(f"Only {len(ranked)} symbols have full trailing 30d volume on {day}; need 13.")
        selections[day.isoformat()] = [s for s,_ in ranked[:13]]
        day += dt.timedelta(days=1)
    return selections

def coverage(symbol, fund, marks):
    start_ms = int(START.timestamp()*1000)
    end_ms = int(END.timestamp()*1000)
    expected_hours = int((end_ms-start_ms)//3_600_000)
    mark_count = sum(start_ms <= t < end_ms for t in marks)
    mark_ratio = mark_count / expected_hours
    ft = sorted(t for t in fund if start_ms <= t < end_ms)
    diffs = [b-a for a,b in zip(ft,ft[1:]) if b>a]
    if not diffs:
        return {"passed":False,"mark_count":mark_count,"mark_coverage":mark_ratio,"funding_count":len(ft),"reason":"no_funding_events"}
    interval_ms = statistics.median(diffs)
    expected_funding = int(round((end_ms-start_ms)/interval_ms))
    funding_ratio = len(ft)/expected_funding if expected_funding else 0.0
    max_gap_ratio = max(diffs)/interval_ms if interval_ms else math.inf
    passed = mark_ratio >= 0.99 and funding_ratio >= 0.99 and max_gap_ratio <= 2.01
    return {
        "passed":passed,"mark_count":mark_count,"expected_mark_hours":expected_hours,
        "mark_coverage_pct":round(mark_ratio*100,4),"funding_count":len(ft),
        "inferred_funding_interval_hours":round(interval_ms/3_600_000,4),
        "expected_funding_events":expected_funding,"funding_coverage_pct":round(funding_ratio*100,4),
        "max_funding_gap_multiple":round(max_gap_ratio,4),
        "reason":"ok" if passed else "coverage_below_99pct_or_funding_gap"
    }

def compact(v):
    keys = ("end_equity_usdt","net_return_pct","max_drawdown_pct","stop_loss_exits",
            "take_profit_exits","liquidated","liquidation_time_utc","price_pnl_usdt",
            "funding_pnl_usdt","trading_fees_usdt","slippage_usdt","rebalance_count",
            "hourly_adverse_checks","immediate_refill_events","immediate_refill_entries","market_regime_attribution")
    return {k:v.get(k) for k in keys}

def main():
    t0 = time.time()
    print("FETCH CoinGecko active coin list", flush=True)
    cg, cg_count = coingecko_crypto_symbols()
    equity_tickers, equity_source_counts = listed_equity_tickers()
    symbols = archive_symbols()
    eligible, exclusions = [], {}
    for s in symbols:
        ok, reason = is_crypto_candidate(s, cg, equity_tickers)
        if ok: eligible.append(s)
        else: exclusions[s] = reason
    print(json.dumps({"archive_symbols":len(symbols),"coingecko_list_rows":cg_count,"us_equity_tickers":len(equity_tickers),"equity_directory_counts":equity_source_counts,"crypto_candidates":len(eligible)}), flush=True)

    daily_rank = []
    daily_errors = {}
    with cf.ThreadPoolExecutor(max_workers=24) as pool:
        futures = {pool.submit(read_daily,s):s for s in eligible}
        for i, f in enumerate(cf.as_completed(futures),1):
            s = futures[f]
            try:
                sym, info, err = f.result()
                if err: daily_errors[sym] = err
                elif info: daily_rank.append((sym,info["median_quote_volume_30d"]))
            except Exception as exc:
                daily_errors[s] = repr(exc)
            if i % 100 == 0: print("DAILY_PROGRESS",i,"/",len(eligible),flush=True)
    daily_rank.sort(key=lambda x:(-x[1],x[0]))
    if len(daily_rank) < 50:
        raise RuntimeError(f"Only {len(daily_rank)} symbols have complete 30d pre-period quote volume; need at least 50.")

    # Validate the top-liquidity candidate pool plus the protected 13-symbol control.
    pool_symbols = [s for s,_ in daily_rank[:100]]
    load_symbols = sorted(set(pool_symbols + FIXED_13))
    loaded, load_errors, coverage_report = {}, {}, {}
    root = Path("research-output/exp091-market-cache")
    with cf.ThreadPoolExecutor(max_workers=12) as pool:
        futures = {pool.submit(sim.load_symbol,s,DATA_MONTHS,root):s for s in load_symbols}
        for i, f in enumerate(cf.as_completed(futures),1):
            s = futures[f]
            try:
                _, fund, marks = f.result()
                cov = coverage(s,fund,marks)
                coverage_report[s] = cov
                if cov["passed"]:
                    loaded[s] = {"fund":fund,"marks":marks}
                else:
                    load_errors[s] = cov["reason"]
            except Exception as exc:
                load_errors[s] = repr(exc)
            if i % 25 == 0: print("MARK_FUNDING_PROGRESS",i,"/",len(load_symbols),flush=True)

    valid_rank = [(s,v) for s,v in daily_rank if s in loaded]
    if len(valid_rank) < 50:
        raise RuntimeError(f"Only {len(valid_rank)} top-ranked symbols passed >=99% mark/funding coverage; need 50. Top-pool failures: {json.dumps(load_errors)[:5000]}")
    missing_fixed = [s for s in FIXED_13 if s not in loaded]
    if missing_fixed:
        raise RuntimeError("Fixed 13-symbol control failed data coverage: "+json.dumps({s:load_errors.get(s,coverage_report.get(s)) for s in missing_fixed}))

    top50 = [s for s,_ in valid_rank[:50]]
    top30 = top50[:30]
    top13 = top50[:13]
    if "BTCUSDT" not in top50:
        raise RuntimeError("BTCUSDT missing from top-50 crypto liquidity universe; abort rather than alter regime benchmark.")
    # Load full daily quote-volume history only for the coverage-validated top-100 pool.
    history = {}
    with cf.ThreadPoolExecutor(max_workers=24) as pool:
        futures = {pool.submit(read_daily_history,s):s for s,_ in valid_rank[:100]}
        for i,f in enumerate(cf.as_completed(futures),1):
            sym = futures[f]
            try:
                name, rows = f.result()
                history[name] = rows
            except Exception as exc:
                print("DAILY_HISTORY_ERROR",sym,repr(exc),flush=True)
            if i % 25 == 0: print("DAILY_HISTORY_PROGRESS",i,"/",min(100,len(valid_rank)),flush=True)
    dynamic_symbols = [s for s,_ in valid_rank[:100] if s in history]
    dynamic_top13_by_day = make_dynamic_top13(history,dynamic_symbols)
    common_symbols = sorted(set(FIXED_13 + [s for s,_ in valid_rank[:100]]))
    data = {s:loaded[s] for s in common_symbols}
    start_ms = int(START.timestamp()*1000)
    end_ms = int(END.timestamp()*1000)
    period = (start_ms,end_ms-1)
    common = dict(lev=LEVERAGE,fee_bp=FEE_BP,slip_bp=SLIP_BP,
                  regime_policy=POLICY,sideways_action="hold",
                  stop_loss_roe=SL,take_profit_roe=TP,positions_per_side=POSITIONS_PER_SIDE)
    universes = {
        "MEAFLOW72_fixed_13_control": FIXED_13,
        "liquidity_ranked_top_13": top13,
        "liquidity_ranked_top_30": top30,
        "liquidity_ranked_top_50": top50
    }
    results = {}
    for label, universe in universes.items():
        print("RUN",label,"symbols",len(universe),flush=True)
        results[label] = sim.run(data,period,trade_universe=universe,**common)
        print("RESULT",label,json.dumps(compact(results[label]),separators=(",",":")),flush=True)
    results["dynamic_liquidity_top_13_close_on_removal"] = sim.run(
        data,period,trade_universe=dynamic_symbols,
        dynamic_universe_by_day=dynamic_top13_by_day,**common)
    print("RESULT","dynamic_liquidity_top_13_close_on_removal",json.dumps(compact(results["dynamic_liquidity_top_13_close_on_removal"]),separators=(",",":")),flush=True)
    results["dynamic_liquidity_top_13_sticky_until_exit"] = sim.run(
        data,period,trade_universe=dynamic_symbols,
        dynamic_universe_by_day=dynamic_top13_by_day,retain_removed_positions=True,**common)
    print("RESULT","dynamic_liquidity_top_13_sticky_until_exit",json.dumps(compact(results["dynamic_liquidity_top_13_sticky_until_exit"]),separators=(",",":")),flush=True)
    results["dynamic_liquidity_top_13_immediate_refill"] = sim.run(
        data,period,trade_universe=dynamic_symbols,
        dynamic_universe_by_day=dynamic_top13_by_day,retain_removed_positions=True,
        immediate_refill_after_exit=True,**common)
    print("RESULT","dynamic_liquidity_top_13_immediate_refill",json.dumps(compact(results["dynamic_liquidity_top_13_immediate_refill"]),separators=(",",":")),flush=True)

    baseline = results["MEAFLOW72_fixed_13_control"]
    comparisons = {}
    for label in ("liquidity_ranked_top_13","liquidity_ranked_top_30","liquidity_ranked_top_50"):
        v = results[label]
        comparisons[label] = {
            "delta_final_equity_usdt":round(v["end_equity_usdt"]-baseline["end_equity_usdt"],6),
            "delta_net_return_pp":round(v["net_return_pct"]-baseline["net_return_pct"],4),
            "max_drawdown_improvement_pp":round(v["max_drawdown_pct"]-baseline["max_drawdown_pct"],4),
            "passes_dual_gate":v["net_return_pct"]>baseline["net_return_pct"] and v["max_drawdown_pct"]>baseline["max_drawdown_pct"]
        }
    dynamic_result = results["dynamic_liquidity_top_13_immediate_refill"]
    report = {
        "experiment":"EXP-094 — dynamic liquidity top-13 with immediate vacancy refill after SL/TP",
        "branch":"research/exp094-dynamic-top13-immediate-refill",
        "period_utc":{"start":START.isoformat(),"end_exclusive":END.isoformat(),"calendar_days":90},
        "pre_period_liquidity_window":{"start":LOOKBACK_START.isoformat(),"end_exclusive":LOOKBACK_END.isoformat(),"days":30},
        "initial_equity_usdt":INITIAL,"leverage":LEVERAGE,
        "costs":{"commission_bp_one_way":FEE_BP,"slippage_bp_one_way":SLIP_BP},
        "stop_take_profit":{"stop_loss_roe_pct":SL,"take_profit_roe_pct":TP,"basis":"ROE percent of initial position margin"},
        "positions_per_side":POSITIONS_PER_SIDE,
        "regime_policy":POLICY,
        "regime_definition":"Trailing 30-day BTC mark-price return > +5% bull, < -5% bear, otherwise sideways; insufficient history unknown.",
        "sideways_policy":"Hold existing positions; do not add new positions while sideways.",
        "removed_contract_policy":"Retain open positions in contracts removed from the current top-13 at their existing quantity while the active regime still permits that direction. When SL/TP closes a position, refill its vacant directional slot at that same hourly mark-candle close using the current causal top-13 and trailing funding ranking; apply normal entry commission and slippage. Sideways hold blocks new entries; regime direction rules remain active.",
        "universe_method":"Static EXP-091 candidates use the 30 complete days before the test. Dynamic top-13 is re-ranked on each UTC day using median quote-asset volume over the trailing 30 completed days, with the selection frozen until the next rebalance event. Binance USD-M archive prefix plus CoinGecko active-coin symbol match; require 30/30 daily lookback bars and >=99% hourly mark-price plus inferred funding-event coverage in the test period.",
        "classification_source":{"provider":"CoinGecko public /coins/list plus NasdaqTrader nasdaqlisted.txt and otherlisted.txt","active_coin_rows":cg_count,"us_equity_ticker_count":len(equity_tickers),"equity_directory_counts":equity_source_counts,"use":"CoinGecko crypto cross-check; any symbol colliding with a currently listed US equity/ETF is conservatively excluded","attribution":"CoinGecko public coin list and NasdaqTrader public symbol directories."},
        "archive_inventory_symbols":len(symbols),"coingecko_matched_symbols":len(eligible),
        "symbols_with_complete_30d_volume":len(daily_rank),"daily_archive_errors":len(daily_errors),
        "validated_top_pool_size":len(pool_symbols),"common_loaded_symbols":len(common_symbols),
        "universes":universes,"dynamic_top13_selection_by_day":dynamic_top13_by_day,
        "dynamic_top13_turnover":{"rebalance_count":len(dynamic_result.get("universe_history",[])),
          "average_changed_fraction":dynamic_result.get("average_universe_turnover_fraction"),
          "rebalance_history":dynamic_result.get("universe_history"),
          "turnover_between_rebalances":dynamic_result.get("universe_turnover")},
        "coverage_validation":{s:coverage_report[s] for s in common_symbols},
        "excluded_archive_symbols_count":len(exclusions),
        "results":{k:compact(v) for k,v in results.items()},
        "full_results":results,"comparisons_vs_fixed_13":comparisons,
        "dynamic_sticky_top13_vs_previous_close_on_removal":{
          "delta_final_equity_usdt":round(dynamic_result["end_equity_usdt"]-results["dynamic_liquidity_top_13_close_on_removal"]["end_equity_usdt"],6),
          "delta_net_return_pp":round(dynamic_result["net_return_pct"]-results["dynamic_liquidity_top_13_close_on_removal"]["net_return_pct"],4),
          "max_drawdown_improvement_pp":round(dynamic_result["max_drawdown_pct"]-results["dynamic_liquidity_top_13_close_on_removal"]["max_drawdown_pct"],4)},
        "retained_removed_positions_at_rebalances":[{"time_utc":x["time_utc"],"symbols":x.get("retained_removed_positions",[])} for x in dynamic_result.get("universe_history",[]) if x.get("retained_removed_positions")],
        "dynamic_sticky_top13_vs_fixed_13":{
          "delta_final_equity_usdt":round(dynamic_result["end_equity_usdt"]-baseline["end_equity_usdt"],6),
          "delta_net_return_pp":round(dynamic_result["net_return_pct"]-baseline["net_return_pct"],4),
          "max_drawdown_improvement_pp":round(dynamic_result["max_drawdown_pct"]-baseline["max_drawdown_pct"],4),
          "passes_dual_gate":dynamic_result["net_return_pct"]>baseline["net_return_pct"] and dynamic_result["max_drawdown_pct"]>baseline["max_drawdown_pct"]},
        "daily_equity_curves":{k:v.get("daily_equity_curve",[]) for k,v in results.items()},
        "acceptance_rule":"Immediate-refill candidate passes only if net return is higher AND hourly adverse-mark max drawdown is less negative than fixed 13-symbol MEAFLOW72 control.",
        "limitations":[
            "CoinGecko active-coin list and NasdaqTrader US equity directories are current snapshots, not historical point-in-time metadata; a crypto asset sharing a ticker with a listed US equity/ETF is conservatively excluded, and delisted assets may be omitted.",
            "Binance Vision archive presence plus funding/mark data is evidence of historical USD-M futures data, but does not prove exact historical contract status or eligibility at every instant.",
            "The top-100 liquidity pool is validated for >=99% mark/funding coverage; if fewer than 50 pass, the run aborts instead of lowering the quality threshold.",
            "Hourly OHLC cannot resolve intrahour ordering or exact liquidation fills; 0.5% maintenance margin and 1% liquidation-fee assumptions are simplified proxies, not Binance's exact cross-margin engine.",
            "The dynamic ranking is causal and uses only completed daily bars before each UTC day; however, the 90-day period is an in-sample screening window and no candidate is promoted without later chronological out-of-sample validation.",
            "No live orders are placed; a no-liquidation proxy result is not proof of live trading safety."
        ],
        "runtime_seconds":round(time.time()-t0,2)
    }
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("EXP091_COMPARISONS",json.dumps(comparisons,separators=(",",":")),flush=True)
    print("EXP091_REPORT",str(OUT),flush=True)

if __name__ == "__main__":
    main()
