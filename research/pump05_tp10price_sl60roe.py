# PUMP-06 frozen experiment: TP +10% price, SL -20% ROE (3x), hourly close signal then next hourly open entry.
import csv, io, json, os, time, urllib.parse, zipfile, xml.etree.ElementTree as ET
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import numpy as np
import pandas as pd

BASE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/"
PREFIX = "data/futures/um/monthly/klines/"
MONTHS = pd.period_range("2024-01", "2026-10", freq="M").astype(str).tolist()
START_EQUITY = 100.0
MARGIN_FRACTION = 0.70
LEVERAGE = 3.0
TP_PCT = 0.10
SL_PCT = 0.20 / LEVERAGE
FEE_RATE = 0.0005
SLIPPAGE = 0.0010

def get(url, timeout=90):
    err = None
    for attempt in range(7):
        try:
            with urlopen(Request(url, headers={"User-Agent":"MEAFLOW-PUMP06/1.0","Connection":"close"}), timeout=timeout) as r:
                return r.read()
        except HTTPError as e:
            if e.code == 404:
                return None
            err = e
        except (OSError, URLError, TimeoutError) as e:
            err = e
        time.sleep(min(30, 2 ** attempt))
    raise RuntimeError(f"GET failed: {url}: {err}")

def inventory():
    token = None
    found = defaultdict(dict)
    ns = {"s":"http://s3.amazonaws.com/doc/2006-03-01/"}
    while True:
        q = {"list-type":"2","prefix":PREFIX,"max-keys":"1000"}
        if token:
            q["continuation-token"] = token
        root = ET.fromstring(get(BASE + "?" + urllib.parse.urlencode(q), 90))
        for obj in root.findall("s:Contents", ns):
            key = obj.findtext("s:Key", default="", namespaces=ns)
            p = key.split("/")
            if len(p) != 8 or p[6] != "1h" or not key.endswith(".zip"):
                continue
            st = p[7][:-4]
            if "-1h-" not in st:
                continue
            sym, month = st.rsplit("-1h-", 1)
            if sym.endswith("USDT") and month in MONTHS:
                found[sym][month] = key
        if root.findtext("s:IsTruncated", default="false", namespaces=ns).lower() != "true":
            break
        token = root.findtext("s:NextContinuationToken", default="", namespaces=ns)
        if not token:
            raise RuntimeError("Truncated S3 listing without continuation token")
    return found

def fetch(task):
    sym, month, key = task
    raw = get(BASE + urllib.parse.quote(key, safe="/-_."))
    if raw is None:
        return sym, month, None
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        name = next((x for x in z.namelist() if x.endswith(".csv")), None)
        if not name:
            return sym, month, None
        rows = list(csv.reader(io.TextIOWrapper(z.open(name), encoding="utf-8")))
    if rows and rows[0][0].lower() in ("open_time", "opentime"):
        rows = rows[1:]
    out = []
    for r in rows:
        try:
            # Binance UM kline: open time, open, high, low, close, volume, ..., quote volume, ..., taker-buy base volume
            out.append((int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]),
                        float(r[5]), float(r[7]), float(r[9])))
        except (ValueError, IndexError):
            pass
    return sym, month, out

def build_frame(months):
    rows = [r for m in MONTHS if m in months for r in months[m]]
    if not rows:
        return None
    a = np.asarray(rows, dtype=float)
    a = a[np.argsort(a[:, 0])]
    a = a[np.r_[True, np.diff(a[:, 0]) > 0]]
    ix = pd.to_datetime(a[:, 0].astype("int64"), unit="ms", utc=True)
    d = pd.DataFrame({"open":a[:,1], "high":a[:,2], "low":a[:,3], "close":a[:,4],
                      "vol":a[:,5], "qv":a[:,6], "taker":a[:,7]}, index=ix)
    d["dd30"] = d.close / d.close.rolling(720, min_periods=480).max() - 1
    d["dd60"] = d.close / d.close.rolling(1440, min_periods=960).max() - 1
    lr = np.log(d.close / d.close.shift())
    d["rv7pct"] = (lr.rolling(168).std() * np.sqrt(8760)).rolling(4320, min_periods=720).rank(pct=True)
    d["vr"] = d.qv / d.qv.rolling(168).median()
    d["tb"] = d.taker / d.vol.replace(0, np.nan)
    d["r24"] = d.close / d.close.shift(24) - 1
    cols = ["dd30","dd60","rv7pct","vr","tb","r24"]
    d["watch"] = (d[cols].notna().all(axis=1)
                  & (d[["dd30","dd60"]].min(axis=1) <= -0.30)
                  & (d.rv7pct <= 0.25) & (d.vr >= 1.25)
                  & (d.tb >= 0.53) & (d.r24 < 0.15))
    return d

def summarize(trades):
    if not trades:
        return {"trades":0, "wins":0, "win_rate_pct":None, "gross_pnl_usdt":0,
                "net_pnl_usdt":0, "profit_factor":None, "tp":0, "sl":0, "time_exit":0}
    pnl = np.array([t["net_pnl"] for t in trades], dtype=float)
    gross = np.array([t["gross_pnl"] for t in trades], dtype=float)
    wins = pnl > 0
    gp = float(pnl[pnl > 0].sum())
    gl = float(-pnl[pnl < 0].sum())
    return {"trades":len(trades), "wins":int(wins.sum()), "win_rate_pct":round(float(wins.mean()*100),2),
            "gross_pnl_usdt":round(float(gross.sum()),4), "net_pnl_usdt":round(float(pnl.sum()),4),
            "profit_factor":round(gp/gl,4) if gl else None,
            "tp":sum(t["exit_reason"]=="TP" for t in trades),
            "sl":sum(t["exit_reason"]=="SL" for t in trades),
            "time_exit":sum(t["exit_reason"]=="TIME_OR_DATA_END" for t in trades)}

def main():
    os.makedirs("research-results", exist_ok=True)
    uni = inventory()
    symbols = sorted(uni)
    tasks = [(s,m,uni[s][m]) for s in symbols for m in MONTHS if m in uni[s]]
    signals, failures, coverage = [], [], {}
    for start in range(0, len(symbols), 16):
        batch = symbols[start:start+16]
        batchset = set(batch)
        data = defaultdict(dict)
        with ThreadPoolExecutor(max_workers=12) as pool:
            futures = [pool.submit(fetch,t) for t in tasks if t[0] in batchset]
            for f in as_completed(futures):
                try:
                    s,m,rows = f.result()
                    if rows:
                        data[s][m] = rows
                    else:
                        failures.append([s,m,"empty/404"])
                except Exception as e:
                    failures.append([repr(e)])
        for s in batch:
            if s not in data:
                continue
            d = build_frame(data[s])
            if d is None:
                continue
            w = d.watch.to_numpy(dtype=bool)
            starts = np.flatnonzero(w & ~np.r_[False,w[:-1]])
            ix = d.index
            for i in starts:
                if i >= len(d):
                    continue
                signal_close_ts = ix[i] + pd.Timedelta(hours=1)
                entry_i = int(i + 1)
                if entry_i >= len(d):
                    continue
                entry_ts = ix[entry_i]
                signals.append({"symbol":s, "signal_i":int(i), "entry_i":entry_i,
                                "signal_ts":signal_close_ts.isoformat(), "entry_ts":entry_ts.isoformat(),
                                "frame":d})
            coverage[s] = {"monthly_files_loaded":len(data[s]),"rows":len(d)}
        print(f"processed {min(start+16,len(symbols))}/{len(symbols)} symbols; signals={len(signals)}; failures={len(failures)}", flush=True)

    signals.sort(key=lambda x:(x["entry_ts"],x["symbol"]))
    equity = START_EQUITY
    peak = START_EQUITY
    max_dd = 0.0
    trades, skipped = [], 0
    next_free_ts = None
    equity_curve = []
    for sig in signals:
        entry_ts = pd.Timestamp(sig["entry_ts"])
        if next_free_ts is not None and entry_ts <= next_free_ts:
            skipped += 1
            continue
        d = sig["frame"]
        i = sig["entry_i"]
        raw_entry = float(d.open.iloc[i])
        entry = raw_entry * (1 + SLIPPAGE)
        margin = equity * MARGIN_FRACTION
        notional = margin * LEVERAGE
        qty = notional / entry
        entry_fee = notional * FEE_RATE
        tp = entry * (1 + TP_PCT)
        sl = entry * (1 - SL_PCT)
        start_equity = equity
        # Charge entry fee immediately.
        marked_equity = equity - entry_fee
        local_peak = max(peak, marked_equity)
        exit_reason = None
        exit_i = None
        exit_px = None
        ambiguous = 0
        last_i = len(d)-1
        for j in range(i, last_i+1):
            o,h,l,c = [float(d[k].iloc[j]) for k in ("open","high","low","close")]
            # Hourly adverse-mark equity; use conservative low for long position.
            mark_price = min(o, l, c)
            unrealized = qty * (mark_price - entry)
            mtm = equity - entry_fee + unrealized
            peak = max(peak, mtm)
            dd = mtm / peak - 1 if peak > 0 else -1
            max_dd = min(max_dd, dd)
            equity_curve.append({"ts":d.index[j].isoformat(),"equity":mtm})
            hit_sl = l <= sl
            hit_tp = h >= tp
            if hit_sl and hit_tp:
                ambiguous += 1
                exit_reason, exit_i = "SL", j
                raw_exit = min(o, sl) if o <= sl else sl
                exit_px = raw_exit * (1 - SLIPPAGE)
                break
            if o <= sl or hit_sl:
                exit_reason, exit_i = "SL", j
                raw_exit = o if o <= sl else sl
                exit_px = raw_exit * (1 - SLIPPAGE)
                break
            if o >= tp or hit_tp:
                exit_reason, exit_i = "TP", j
                raw_exit = o if o >= tp else tp
                exit_px = raw_exit * (1 - SLIPPAGE)
                break
        if exit_reason is None:
            exit_i = last_i
            raw_exit = float(d.close.iloc[last_i])
            exit_px = raw_exit * (1 - SLIPPAGE)
            exit_reason = "TIME_OR_DATA_END"
        gross_pnl = qty * (exit_px - entry)
        exit_notional = qty * exit_px
        exit_fee = exit_notional * FEE_RATE
        net_pnl = gross_pnl - entry_fee - exit_fee
        equity = start_equity + net_pnl
        exit_ts = d.index[exit_i] + pd.Timedelta(hours=1)
        next_free_ts = exit_ts
        trade = {"symbol":sig["symbol"],"signal_ts":sig["signal_ts"],"entry_ts":sig["entry_ts"],
                 "exit_ts":exit_ts.isoformat(),"entry_price":round(entry,10),"exit_price":round(exit_px,10),
                 "margin_usdt":round(margin,6),"notional_usdt":round(notional,6),
                 "gross_pnl":round(gross_pnl,6),"fees_usdt":round(entry_fee+exit_fee,6),
                 "net_pnl":round(net_pnl,6),"equity_after":round(equity,6),
                 "price_return_pct":round((exit_px/entry-1)*100,4),
                 "account_return_on_start_equity_pct":round(net_pnl/start_equity*100,4),
                 "exit_reason":exit_reason,"ambiguous_sl_tp_bar":ambiguous,
                 "hold_hours":int(exit_i-i+1)}
        trades.append(trade)
        peak = max(peak, equity)
        max_dd = min(max_dd, equity/peak-1 if peak>0 else -1)
        if equity <= 0:
            break

    dev = [t for t in trades if t["entry_ts"][:4] in ("2024","2025")]
    oos = [t for t in trades if t["entry_ts"][:7] >= "2026-01" and t["entry_ts"][:7] <= "2026-10"]
    result = {"study":"PUMP-01 PUMP-06 TP10 price SL20 ROE 3x hourly-close signal next-hour-open backtest","status":"historical_simulation_not_live",
      "universe_symbols":len(symbols),"symbols_with_data":len(coverage),"monthly_objects":len(tasks),
      "failed_files":len(failures),"signals":len(signals),"executed_trades":len(trades),
      "skipped_while_global_position_open":skipped,"ending_equity_usdt":round(equity,6),
      "net_return_pct":round((equity/START_EQUITY-1)*100,4),"max_adverse_mark_drawdown_pct":round(max_dd*100,4),
      "overall":summarize(trades),"development_2024_2025":summarize(dev),"oos_2026_01_to_10":summarize(oos),
      "assumptions":{"starting_equity":START_EQUITY,"margin_fraction_per_trade":MARGIN_FRACTION,
        "leverage":LEVERAGE,"tp_price_move_pct":TP_PCT*100,"sl_price_move_pct":SL_PCT*100,"sl_nominal_roe_pct":-20.0,"sl_equivalent_price_move_pct":-(SL_PCT*100),
        "one_global_position_at_a_time":True,"entry":"next hourly candle open after completed hourly signal candle; adverse slippage applied",
        "taker_fee_bps_per_side":FEE_RATE*10000,"slippage_bps_per_side":SLIPPAGE*10000,
        "funding":"omitted; results net of assumed fees/slippage only, not funding",
        "time_stop":"none; hold until TP/SL or end of that symbol data",
        "same_bar_tp_and_sl":"SL first","accounting":"isolated margin; PnL = qty * (exit_fill - entry_fill) - entry/exit fees"},
      "limitations":["Funding payments are omitted.","Hourly OHLC cannot establish intrabar ordering; ambiguous TP/SL bars resolve SL first.",
        "Positions without TP/SL are force-closed only at the end of that symbol available archive.",
        "Historical archive presence is not proof of historical liquidity or fill capacity.",
        "No liquidation engine, maintenance margin tiers, market impact curve, or partial fills.",
        "The global one-position rule skips signals arriving during an open trade."],
      "trades":trades,"failures":failures}
    with open("research-results/pump06_tp10price_sl20roe.json","w") as f:
        json.dump(result,f)
    print(json.dumps({k:v for k,v in result.items() if k not in ("trades","failures")},indent=2),flush=True)

if __name__ == "__main__":
    main()
