#!/usr/bin/env python3
"""Recompute frozen MEAFLOW-72 on an isolated copy with matched 1h and 5m mark DD.
No strategy parameters are changed. Funding rank/rebalance/regime decisions retain
the protected baseline semantics; only the adverse-mark sampling interval changes.
"""
import csv, io, json, math, time, urllib.request, zipfile
from pathlib import Path
from datetime import datetime, timezone
from collections import defaultdict
import bisect
import funding_carry_liquidation_causal as sim

BASE = "https://data.binance.vision/data/futures/um/monthly"
SYMBOLS = "BTCUSDT,ETHUSDT,BNBUSDT,XRPUSDT,ADAUSDT,DOGEUSDT,SOLUSDT,LINKUSDT,LTCUSDT,BCHUSDT,DOTUSDT,TRXUSDT,AVAXUSDT".split(",")
START = int(datetime(2026, 8, 3, tzinfo=timezone.utc).timestamp()*1000)
END = int(datetime(2026, 11, 1, tzinfo=timezone.utc).timestamp()*1000)
DAY = 86_400_000
WARM_START = START - 7*DAY
HOUR = 3_600_000
FIVE_MIN = 300_000
POLICY = {"bull":"both", "bear":"short_only", "sideways":"hold", "unknown":"flat"}

def months():
    return ["2026-07", "2026-08", "2026-09", "2026-10"]

def fetch_zip(url, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.stat().st_size:
        return
    tmp = Path(str(path)+".part")
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0 MEAFLOW72 research"})
            with urllib.request.urlopen(req, timeout=120) as response, tmp.open("wb") as out:
                while True:
                    chunk = response.read(1 << 20)
                    if not chunk: break
                    out.write(chunk)
            tmp.replace(path)
            return
        except Exception as exc:
            last = exc
            tmp.unlink(missing_ok=True)
            if getattr(exc, "code", None) == 404:
                raise RuntimeError("Required Binance archive missing (404): "+url) from exc
            time.sleep(2**attempt)
    raise RuntimeError(f"Download failed: {url} ({last})")

def read_archive(path, kind):
    out = {}
    with zipfile.ZipFile(path) as zf:
        bad = zf.testzip()
        if bad: raise RuntimeError(f"Corrupt ZIP {path}: {bad}")
        name = next((n for n in zf.namelist() if n.lower().endswith(".csv")), None)
        if not name: raise RuntimeError("CSV missing in "+str(path))
        with io.TextIOWrapper(zf.open(name), encoding="utf-8-sig", newline="") as fh:
            for row in csv.reader(fh):
                try:
                    ts = int(float(row[0]))
                    if kind == "fund":
                        rate = float(row[2])
                        if math.isfinite(rate): out[ts] = rate
                    else:
                        vals = tuple(float(row[i]) for i in (1,2,3,4))
                        if all(math.isfinite(v) and v > 0 for v in vals): out[ts] = vals
                except (ValueError, IndexError):
                    continue
    return out

def aggregate_hourly(m5):
    buckets = defaultdict(list)
    for ts, bar in m5.items():
        buckets[(ts // HOUR) * HOUR].append((ts, bar))
    out = {}
    for hour, rows in buckets.items():
        rows.sort()
        # Only complete, aligned 12-bar hours are accepted.
        expected = [hour + i*FIVE_MIN for i in range(12)]
        if [x[0] for x in rows] != expected: continue
        bars = [x[1] for x in rows]
        out[hour] = (bars[0][0], max(x[1] for x in bars),
                     min(x[2] for x in bars), bars[-1][3])
    return out

def load_data(root):
    data = {}
    for sym in SYMBOLS:
        fund, m5 = {}, {}
        for mo in months():
            ff = root/"cache"/sym/"funding"/f"{sym}-fundingRate-{mo}.zip"
            mf = root/"cache"/sym/"mark5m"/f"{sym}-5m-{mo}.zip"
            fetch_zip(f"{BASE}/fundingRate/{sym}/{ff.name}", ff)
            fetch_zip(f"{BASE}/markPriceKlines/{sym}/5m/{mf.name}", mf)
            fund.update(read_archive(ff, "fund"))
            m5.update(read_archive(mf, "mark"))
        # Load the original official 1h mark archives too, so the hourly control
        # can be run through the exact frozen MEAFLOW72 simulator.
        _, original_fund, h1 = sim.load_symbol(sym, months(), root)
        fund = original_fund
        m5 = dict(sorted(m5.items()))
        h1 = dict(sorted(h1.items()))
        if not h1: raise RuntimeError(f"{sym}: original 1h mark data unavailable")
        # Exact 90-day scoring coverage: every symbol must have all 25,920 bars.
        expected = range(START, END, FIVE_MIN)
        missing = [t for t in expected if t not in m5]
        if missing:
            raise RuntimeError(f"{sym}: {len(missing)} missing 5m bars in scoring window; first={missing[0]}")
        data[sym] = {"fund":fund, "m5":m5, "h1":h1,
                     "m5_count_scoring":sum(START <= t < END for t in m5),
                     "h1_count_scoring":sum(START <= t < END for t in h1)}
        print(f"LOADED {sym}: funding={len(fund)} 5m={len(m5)} 1h={len(h1)}", flush=True)
    return data

def aligned_events(data, mark_times):
    symbols = sorted(data)
    all_events = sorted(set(t for sym in symbols for t in data[sym]["fund"] if WARM_START <= t < END))
    mark_key = "m5" if len(mark_times[symbols[0]]) > 10000 else "h1"
    return [t for t in all_events
            if sum(t in data[sym]["fund"] and t in data[sym][mark_key]
                   for sym in symbols) >= math.ceil(.8*len(symbols))]

def run(data, step):
    symbols = sorted(data)
    mark_key = "m5" if step == FIVE_MIN else "h1"
    mark_times = {s: sorted(data[s][mark_key]) for s in symbols}
    hourly_times = sorted(data["BTCUSDT"]["h1"])
    hourly_btc = data["BTCUSDT"]["h1"]

    def regime_at(ts):
        j = bisect.bisect_right(hourly_times, ts)-1
        k = bisect.bisect_right(hourly_times, ts-30*DAY)-1
        if j < 0 or k < 0: return "unknown"
        ret = hourly_btc[hourly_times[j]][3] / hourly_btc[hourly_times[k]][3] - 1
        return "bull" if ret > .05 else ("bear" if ret < -.05 else "sideways")

    events = aligned_events(data, mark_times)
    if len(events) < 20: raise RuntimeError(f"Too few aligned funding events: {len(events)}")

    equity = peak = 100.0
    maxdd = 0.0
    qty = {s:0.0 for s in symbols}
    prev = {}
    last_rebal = last_regime = None
    fee_total = slip_total = price_pnl = funding_pnl = 0.0
    adverse_checks = 0
    rebalances = 0
    liquidated = False
    liq_time = None
    lookback = 7*DAY
    interval = 7*DAY
    for ix, t in enumerate(events):
        current = prev.copy()
        if ix and current:
            start = events[ix-1]
            for mt in range(start, t, step):
                # The strategy's regime remains based on the last completed 1h BTC candle.
                completed_regime = regime_at(mt-HOUR)
                worst = equity
                notional = 0.0
                for s in symbols:
                    q = qty[s]
                    bar = data[s][mark_key].get(mt)
                    if not q or bar is None or s not in current: continue
                    adverse = bar[2] if q > 0 else bar[1]
                    worst += q*(adverse-current[s])
                    notional += abs(q*adverse)
                adverse_checks += 1
                peak = max(peak, equity)
                maxdd = min(maxdd, (worst/peak-1)*100 if peak else -100)
                if worst <= notional*(.005+.01):
                    equity = max(0.0, worst-notional*.01)
                    liquidated = True
                    liq_time = datetime.fromtimestamp(mt/1000, timezone.utc).isoformat()
                    break
                step_pnl = 0.0
                for s in symbols:
                    bar = data[s][mark_key].get(mt)
                    if s in current and bar is not None:
                        close = bar[3]
                        if qty[s]: step_pnl += qty[s]*(close-current[s])
                        current[s] = close
                equity += step_pnl
                price_pnl += step_pnl
            if liquidated: break

        px = {}
        for s in symbols:
            j = bisect.bisect_left(mark_times[s], t)-1
            if j >= 0: px[s] = data[s][mark_key][mark_times[s][j]][3]
        rates = {s:data[s]["fund"][t] for s in symbols if t in data[s]["fund"]}
        fpnl = 0.0
        rg = regime_at(t-HOUR)
        for s in symbols:
            if qty[s] and s in px and s in rates:
                fpnl += -qty[s]*px[s]*rates[s]
        equity += fpnl
        funding_pnl += fpnl
        if equity <= 0:
            liquidated = True
            liq_time = datetime.fromtimestamp(t/1000, timezone.utc).isoformat()
            equity = 0.0
            break

        if ((last_rebal is None and t >= WARM_START+lookback) or
            (last_rebal is not None and (t-last_rebal >= interval or rg != last_regime))):
            scores = {}
            for s in symbols:
                vals = [r for et,r in data[s]["fund"].items() if t-lookback < et <= t]
                if len(vals) >= 12 and s in px: scores[s] = sum(vals)
            ordered = sorted(scores, key=lambda s:(scores[s],s))
            k = max(1, int(len(ordered)*.20))
            if len(ordered) >= 2*k:
                longs, shorts = ordered[:k], ordered[-k:]
                target = qty.copy() if rg == "sideways" else {s:0.0 for s in symbols}
                mode = POLICY.get(rg, "flat")
                leg = max(0.0,equity)*.5
                if mode in ("both","long_only"):
                    for s in longs: target[s] = leg/k/px[s]
                if mode in ("both","short_only"):
                    for s in shorts: target[s] = -leg/k/px[s]
                if rg == "sideways" and mode == "hold":
                    target = qty.copy()
                turnover = sum(abs((target[s]-qty[s])*px[s]) for s in symbols if s in px)
                fee = turnover*5/10000
                slip = turnover*2/10000
                equity -= fee+slip
                fee_total += fee
                slip_total += slip
                qty = target
                last_rebal = t
                last_regime = rg
                rebalances += 1

        prev = px.copy()
        peak = max(peak,equity)
        maxdd = min(maxdd,(equity/peak-1)*100 if peak else -100)
        if equity <= 0:
            liquidated = True
            equity = 0.0
            break

    return {
        "sampling_interval":"5m" if step==FIVE_MIN else "1h",
        "start_utc":datetime.fromtimestamp(START/1000,timezone.utc).isoformat(),
        "end_exclusive_utc":datetime.fromtimestamp(END/1000,timezone.utc).isoformat(),
        "starting_equity_usdt":100.0,"ending_equity_usdt":round(equity,6),
        "net_return_pct":round((equity/100-1)*100,4),
        "max_adverse_mark_drawdown_pct":round(maxdd,4),
        "adverse_mark_checks":adverse_checks,"aligned_funding_events":len(events),
        "rebalance_count":rebalances,"price_pnl_usdt":round(price_pnl,6),
        "funding_pnl_usdt":round(funding_pnl,6),
        "commission_usdt":round(fee_total,6),"slippage_usdt":round(slip_total,6),
        "liquidated":liquidated,"liquidation_time_utc":liq_time,
    }

def main():
    root = Path("research-output")
    data = load_data(root)
    baseline_data = {s:{"fund":data[s]["fund"],"marks":data[s]["h1"]} for s in SYMBOLS}
    raw_hourly = sim.run(
        baseline_data, (WARM_START, END), lev=1.0, fee_bp=5, slip_bp=2,
        lookback_days=7, rebalance_days=7, tail_fraction=.20,
        regime_threshold_pct=5.0, regime_policy=POLICY, sideways_action="hold")
    hourly = {
        "sampling_interval":"1h", "starting_equity_usdt":100.0,
        "ending_equity_usdt":raw_hourly["end_equity_usdt"],
        "net_return_pct":raw_hourly["net_return_pct"],
        "max_adverse_mark_drawdown_pct":raw_hourly["max_drawdown_pct"],
        "adverse_mark_checks":raw_hourly["hourly_adverse_checks"],
        "aligned_funding_events":raw_hourly.get("aligned_funding_events"),
        "rebalance_count":raw_hourly["rebalance_count"],
        "price_pnl_usdt":raw_hourly["price_pnl_usdt"],
        "funding_pnl_usdt":raw_hourly["funding_pnl_usdt"],
        "commission_usdt":raw_hourly["trading_fees_usdt"],
        "slippage_usdt":raw_hourly["slippage_usdt"],
        "liquidated":raw_hourly["liquidated"],
        "liquidation_time_utc":raw_hourly["liquidation_time_utc"]}
    five = run(data, FIVE_MIN)
    coverage = {s:{"5m_bars_in_scoring_window":data[s]["m5_count_scoring"],
                   "hourly_bars_in_scoring_window":data[s]["h1_count_scoring"]}
                for s in sorted(data)}
    report = {
        "experiment":"EXP-077 — frozen MEAFLOW72 copied replay with matched hourly vs 5m adverse-mark drawdown",
        "protected_parent_sha":"a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1",
        "period":"2026-08-03 through 2026-10-31 UTC (90 days)",
        "universe":SYMBOLS,"capital_usdt":100,"leverage":1,
        "frozen_rules":"7d funding lookback; 7d rebalance or regime change; bottom 20% funding-score longs and top 20% shorts; BTC trailing 30d hourly mark return; bull both, bear short-only, sideways hold existing positions, unknown flat.",
        "costs":"5 bp commission + 2 bp slippage per side",
        "only_change":"The copied strategy is unchanged. Hourly control uses the original frozen MEAFLOW72 simulator and original 1h marks; 5m replay uses the same strategy accounting and 5m marks for adverse DD/close-to-close equity.",
        "data_source":"Official Binance Vision USD-M fundingRate, original 1h markPriceKlines for exact baseline control, and 5m markPriceKlines for the matched DD replay.",
        "coverage":coverage,
        "hourly_control":hourly,"five_minute_measurement":five,
        "warmup":"7 days flat warm-up before scoring starts; 30d BTC hourly regime history loaded from July",
        "comparison_note":"Compare hourly_control to prior frozen MEAFLOW72 90d comparator (119.845984 USDT, +19.845984%, -8.8677% hourly DD). The 5m result is the fair same-method comparator for EXP-076 5m DD. If hourly control does not reproduce the frozen baseline closely, investigate before interpreting the 5m result.",
        "limitations":["This is a research replay on an isolated copy, not live trading.","5m OHLC adverse extremes are conservative sampled marks, not tick-by-tick liquidation prices.","Hourly regime decisions are retained; no parameter or portfolio-rule change.","Static cross-margin maintenance/liquidation assumptions are unchanged and are not Binance's exact liquidation engine."]
    }
    Path("research-results").mkdir(exist_ok=True)
    Path("research-results/exp077_meaflow72_5m_drawdown.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("HOURLY_CONTROL",json.dumps(hourly,separators=(",",":")),flush=True)
    print("FIVE_MINUTE",json.dumps(five,separators=(",",":")),flush=True)
    print("REPORT research-results/exp077_meaflow72_5m_drawdown.json",flush=True)

if __name__ == "__main__":
    main()
