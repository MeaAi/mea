#!/usr/bin/env python3
"""NEXUS-01 v1: volatility-compression breakout research backtest.
Downloads public Binance Vision USD-M 5m klines; no credentials required.
Single-position portfolio, 3x notional cap, 1% equity risk budget, ATR trailing stop.
"""
import csv, io, json, math, os, time, zipfile
from datetime import datetime, timezone
from urllib.request import urlopen, Request
from urllib.error import HTTPError, URLError
import pandas as pd
import numpy as np

SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
START = "2024-01-01"
END = "2026-11-01"  # exclusive
FEE = 0.0005
SLIPPAGE = 0.0002
RISK_FRACTION = 0.01
MAX_GROSS = 3.0
ATR_STOP = 2.0
TRAIL_ATR = 2.5
FAPI = "https://fapi.binance.com"

VOL_MULT = 1.5
LOOKBACK_BREAK = 20
COMPRESSION_LOOKBACK = 288
COMPRESSION_Q = 0.20

def months(start, end):
    a = pd.Timestamp(start).to_period("M")
    b = (pd.Timestamp(end) - pd.Timedelta(days=1)).to_period("M")
    return [str(p) for p in pd.period_range(a, b, freq="M")]

def download_symbol(symbol):
    frames=[]
    for month in months(START, END):
        y,m=month.split("-")
        url=f"https://data.binance.vision/data/futures/um/monthly/klines/{symbol}/5m/{symbol}-5m-{y}-{m}.zip"
        try:
            req=Request(url,headers={"User-Agent":"NEXUS01-research/1.0"})
            with urlopen(req,timeout=45) as response:
                raw=response.read()
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                name=next(n for n in z.namelist() if n.endswith(".csv"))
                rows=list(csv.reader(io.TextIOWrapper(z.open(name),encoding="utf-8")))
            if rows and rows[0] and rows[0][0].lower() in ("open_time","opentime"):
                rows=rows[1:]
            if not rows: continue
            df=pd.DataFrame(rows)
            df=df.iloc[:,:11]
            df.columns=["open_time","open","high","low","close","volume","close_time","quote_volume","trades","taker_buy_base","taker_buy_quote"]
            for c in ["open","high","low","close","volume"]:
                df[c]=pd.to_numeric(df[c],errors="coerce")
            df["time"]=pd.to_datetime(pd.to_numeric(df["open_time"],errors="coerce"),unit="ms",utc=True)
            df=df.dropna(subset=["time","open","high","low","close","volume"])
            frames.append(df[["time","open","high","low","close","volume"]])
            print(f"{symbol} {month}: {len(df)} rows")
        except HTTPError as e:
            if e.code == 404:
                print(f"{symbol} {month}: archive missing; skip")
            else: raise
    if not frames: raise RuntimeError(f"No Binance Vision data for {symbol}")
    out=pd.concat(frames).drop_duplicates("time").sort_values("time").set_index("time")
    out=out.loc[(out.index>=pd.Timestamp(START,tz="UTC"))&(out.index<pd.Timestamp(END,tz="UTC"))]
    if len(out)<10000: raise RuntimeError(f"Insufficient data for {symbol}: {len(out)} rows")
    out["symbol"]=symbol
    return out

def api_json(path, params=None):
    from urllib.parse import urlencode
    url=FAPI+path
    if params: url += "?" + urlencode(params)
    req=Request(url,headers={"User-Agent":"NEXUS01-research/1.0"})
    with urlopen(req,timeout=45) as response:
        return json.loads(response.read())

def fetch_exchange_rules():
    # Binance USD-M public trading-parameter snapshot (2026-12-02).
    # Binance changes minimum notionals over time; BTC's documented 2026-04-14
    # change is modelled explicitly below. Lot steps are recorded as the current
    # published market-order increments and are disclosed as a limitation.
    return {
        "BTCUSDT": {"status":"TRADING","min_qty":0.001,"step_size":0.001,"min_notional":50.0},
        "ETHUSDT": {"status":"TRADING","min_qty":0.001,"step_size":0.001,"min_notional":20.0},
        "SOLUSDT": {"status":"TRADING","min_qty":0.1,"step_size":0.1,"min_notional":5.0},
        "_metadata": {"source":"Binance USD-M Trading Parameters public page","snapshot_date":"2026-12-02","historical_min_notional":"BTCUSDT=100 USDT before 2026-04-14 06:30 UTC, then 50; ETHUSDT=20; SOLUSDT=5"}
    }

def min_notional_at(symbol, ts, rules):
    base=float(rules[symbol]["min_notional"])
    if symbol=="BTCUSDT" and ts < pd.Timestamp("2026-04-14T06:30:00Z"):
        return 100.0
    return base

def fetch_funding(symbol):
    # Official Binance Vision monthly archive avoids geo-restricted fapi REST.
    rows=[]
    for month in months(START, END):
        y,m=month.split("-")
        url=f"https://data.binance.vision/data/futures/um/monthly/fundingRate/{symbol}/{symbol}-fundingRate-{y}-{m}.zip"
        try:
            req=Request(url,headers={"User-Agent":"NEXUS01-research/1.0"})
            with urlopen(req,timeout=45) as response:
                raw=response.read()
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                name=next(n for n in z.namelist() if n.endswith(".csv"))
                reader=csv.DictReader(io.TextIOWrapper(z.open(name),encoding="utf-8"))
                for row in reader:
                    calc_time=int(float(row["calc_time"]))
                    rate=float(row["last_funding_rate"])
                    ts=pd.to_datetime(calc_time,unit="ms",utc=True)
                    if pd.Timestamp(START,tz="UTC") <= ts < pd.Timestamp(END,tz="UTC"):
                        rows.append((ts,rate))
            print(f"{symbol} funding {month}: {len(rows)} cumulative events")
        except HTTPError as e:
            if e.code==404:
                print(f"{symbol} funding {month}: archive missing; skip")
            else:
                raise
    if not rows:
        raise RuntimeError(f"No Binance Vision funding archive data for {symbol}")
    out={}
    for ts,rate in rows:
        out[ts]=rate
    return out

def indicators(df):
    x=df.copy()
    prev=x.close.shift(1)
    tr=pd.concat([x.high-x.low,(x.high-prev).abs(),(x.low-prev).abs()],axis=1).max(axis=1)
    x["atr"]=tr.rolling(14,min_periods=14).mean()
    mid=x.close.rolling(20,min_periods=20).mean()
    sd=x.close.rolling(20,min_periods=20).std(ddof=0)
    x["bb_width"]=(4*sd/mid).replace([np.inf,-np.inf],np.nan)
    x["compression_cut"]=x.bb_width.rolling(COMPRESSION_LOOKBACK,min_periods=COMPRESSION_LOOKBACK).quantile(COMPRESSION_Q)
    x["compressed"]=x.bb_width<=x.compression_cut
    x["prior_high"]=x.high.shift(1).rolling(LOOKBACK_BREAK).max()
    x["prior_low"]=x.low.shift(1).rolling(LOOKBACK_BREAK).min()
    x["vol_mean"]=x.volume.shift(1).rolling(20).mean()
    # Use only completed 1h bars; right-labelled buckets become available at their close.
    hourly=x.close.resample("1h",label="right",closed="right").last().dropna()
    ema=hourly.ewm(span=50,adjust=False,min_periods=50).mean().rename("ema1h")
    x=x.join(ema.reindex(x.index,method="ffill"))
    x["long_signal"]=x.compressed.shift(1).fillna(False)&(x.close>x.prior_high)&(x.volume>x.vol_mean*VOL_MULT)&(x.close>x.ema1h)
    x["short_signal"]=x.compressed.shift(1).fillna(False)&(x.close<x.prior_low)&(x.volume>x.vol_mean*VOL_MULT)&(x.close<x.ema1h)
    return x

def backtest(data, funding, rules):
    # Deterministic merged event stream. At most one position is open portfolio-wide.
    all_times=sorted(set().union(*(set(d.index) for d in data.values())))
    lookup={s:d for s,d in data.items()}
    equity=100.0; peak=100.0; maxdd=0.0; skipped_minimum=0; funding_cashflow=0.0
    pos=None; pending=None; trades=[]; curve=[]
    last_close={}; prev_atr={}
    for ts in all_times:
        # Entry is executed at the next available 5m open after signal close.
        if pos is None and pending is not None:
            sym,side,signal_ts=pending
            bar=lookup[sym].loc[ts] if ts in lookup[sym].index else None
            if bar is not None:
                entry=float(bar.open)*(1+SLIPPAGE*side)
                atr=float(prev_atr.get(sym,np.nan))
                if np.isfinite(atr) and atr>0:
                    stop_dist=ATR_STOP*atr
                    rule=rules[sym]
                    risk_qty=(equity*RISK_FRACTION)/(stop_dist + entry*(FEE+SLIPPAGE)*2)
                    raw_qty=min(risk_qty,equity*MAX_GROSS/entry)
                    step=rule["step_size"]
                    qty=math.floor((raw_qty+1e-12)/step)*step
                    min_notional=max(min_notional_at(sym,ts,rules),rule["min_qty"]*entry)
                    if rule["status"]=="TRADING" and qty>=rule["min_qty"] and qty*entry+1e-9>=min_notional:
                        fee=qty*entry*FEE
                        equity-=fee
                        pos={"symbol":sym,"side":side,"entry":entry,"qty":qty,"stop":entry-side*stop_dist,"best":entry,"entry_time":ts,"entry_fee":fee}
                    else:
                        skipped_minimum+=1
                pending=None
        # Apply funding cash flow at each exchange funding timestamp.
        if pos is not None:
            sym=pos["symbol"]
            rate=funding.get(sym,{}).get(ts)
            if rate is not None:
                mark_px=float(lookup[sym].loc[ts].open) if ts in lookup[sym].index else float(last_close.get(sym,pos["entry"]))
                cashflow=-pos["side"]*pos["qty"]*mark_px*rate
                equity+=cashflow
                funding_cashflow+=cashflow
        # Process open position using intrabar adverse extreme; stop checked before updating trail.
        if pos is not None:
            sym=pos["symbol"]
            if ts in lookup[sym].index:
                b=lookup[sym].loc[ts]
                stop_hit=(float(b.low)<=pos["stop"]) if pos["side"]==1 else (float(b.high)>=pos["stop"])
                if stop_hit:
                    raw=pos["stop"]
                    exit_px=raw*(1-SLIPPAGE*pos["side"])
                    gross=(exit_px-pos["entry"])*pos["qty"]*pos["side"]
                    fee=exit_px*pos["qty"]*FEE
                    equity+=gross-fee
                    trades.append({"symbol":sym,"side":"long" if pos["side"]==1 else "short","entry_time":pos["entry_time"].isoformat(),"exit_time":ts.isoformat(),"entry":pos["entry"],"exit":exit_px,"pnl":gross-fee-pos["entry_fee"],"reason":"ATR_trailing_stop"})
                    pos=None
                else:
                    atr=float(b.atr) if np.isfinite(b.atr) else np.nan
                    px=float(b.close)
                    if pos["side"]==1:
                        pos["best"]=max(pos["best"],float(b.high))
                        if np.isfinite(atr): pos["stop"]=max(pos["stop"],pos["best"]-TRAIL_ATR*atr)
                        mark=(px-pos["entry"])*pos["qty"]
                    else:
                        pos["best"]=min(pos["best"],float(b.low))
                        if np.isfinite(atr): pos["stop"]=min(pos["stop"],pos["best"]+TRAIL_ATR*atr)
                        mark=(pos["entry"]-px)*pos["qty"]
                    last_close[sym]=px
        # Mark equity with unrealized PnL for drawdown.
        marked=equity
        if pos is not None and pos["symbol"] in last_close:
            p=pos; px=last_close[p["symbol"]]
            marked+=((px-p["entry"])*p["qty"]*p["side"])
        peak=max(peak,marked); maxdd=min(maxdd,marked/peak-1)
        curve.append((ts,marked))
        # Queue signals only after current bar closes; deterministic symbol priority.
        if pos is None and pending is None:
            for sym in SYMBOLS:
                d=lookup[sym]
                if ts not in d.index: continue
                b=d.loc[ts]
                if np.isfinite(b.atr): prev_atr[sym]=float(b.atr)
                if bool(b.long_signal): pending=(sym,1,ts); break
                if bool(b.short_signal): pending=(sym,-1,ts); break
    # Force close at final available close.
    if pos is not None:
        sym=pos["symbol"]; px=float(lookup[sym].close.iloc[-1])*(1-SLIPPAGE*pos["side"])
        gross=(px-pos["entry"])*pos["qty"]*pos["side"]; fee=px*pos["qty"]*FEE
        equity+=gross-fee
        trades.append({"symbol":sym,"side":"long" if pos["side"]==1 else "short","entry_time":pos["entry_time"].isoformat(),"exit_time":lookup[sym].index[-1].isoformat(),"entry":pos["entry"],"exit":px,"pnl":gross-fee-pos["entry_fee"],"reason":"end_of_test"})
    c=pd.DataFrame(curve,columns=["time","equity"]).set_index("time")
    month_ends=c["equity"].resample("ME").last().dropna()
    monthly_returns=month_ends.pct_change()
    if len(month_ends): monthly_returns.iloc[0]=month_ends.iloc[0]/100.0-1
    monthly={str(k.to_period("M")):round(float(v)*100,4) for k,v in monthly_returns.items()}
    returns=list(monthly.values())
    split=pd.Timestamp("2026-01-01",tz="UTC")
    oos=c.loc[c.index>=split]
    oos_start=float(c.loc[c.index<split,"equity"].iloc[-1]) if (c.index<split).any() else 100.0
    oos_end=float(oos.equity.iloc[-1]) if len(oos) else oos_start
    oos_peak=oos.equity.cummax() if len(oos) else pd.Series(dtype=float)
    oos_dd=float((oos.equity/oos_peak-1).min()*100) if len(oos) else None
    years=(c.index[-1]-c.index[0]).total_seconds()/(365.25*86400)
    cagr=(equity/100)**(1/years)-1 if years>0 and equity>0 else None
    result={
        "strategy":"NEXUS-01 volatility compression breakout v1",
        "period_start":c.index[0].isoformat(),"period_end":c.index[-1].isoformat(),
        "symbols":SYMBOLS,"initial_equity":100.0,"final_equity":round(equity,8),
        "net_return_pct":round((equity/100-1)*100,6),
        "max_drawdown_pct":round(maxdd*100,6),
        "trade_count":len(trades),
        "win_rate_pct":round(100*sum(t["pnl"]>0 for t in trades)/len(trades),4) if trades else 0,
        "profit_factor":round(sum(t["pnl"] for t in trades if t["pnl"]>0)/abs(sum(t["pnl"] for t in trades if t["pnl"]<0)),4) if any(t["pnl"]<0 for t in trades) else None,
        "fees_one_way":FEE,"slippage_one_way":SLIPPAGE,"risk_fraction":RISK_FRACTION,
        "funding_cashflow_usdt":round(funding_cashflow,8),"minimum_order_skips":skipped_minimum,"exchange_filters":rules,
        "max_gross_leverage":MAX_GROSS,"atr_stop":ATR_STOP,"trailing_atr":TRAIL_ATR,
        "monthly_returns_pct":monthly,
        "months_10x":int(sum(x>=900 for x in returns)),
        "best_month_pct":round(max(returns),4) if returns else None,
        "worst_month_pct":round(min(returns),4) if returns else None,
        "cagr_pct":round(cagr*100,4) if cagr is not None else None,
        "trades":trades,
        "limitations":["5m OHLC cannot resolve intrabar order; stop fills at stop price plus adverse slippage approximation","single-position portfolio; no exchange liquidation engine simulation","Funding rates are downloaded from official Binance Vision monthly archives; missing months are logged","Current market lot-size increments are used as a proxy across history; historical quantity-step changes are not archived","BTC minimum notional is modelled as 100 USDT before 2026-04-14 06:30 UTC and 50 thereafter; ETH=20 and SOL=5 based on available Binance trading-parameter snapshots","in-sample and OOS periods are reported separately; no parameter optimization performed"]
    }
    # Chronological split: 2024-2025 development, 2026 untouched validation.
    split=pd.Timestamp("2026-01-01",tz="UTC")
    result["development_trades"]=sum(pd.Timestamp(t["exit_time"])<split for t in trades)
    result["oos_2026_trades"]=sum(pd.Timestamp(t["exit_time"])>=split for t in trades)
    result["oos_2026_start_equity"]=round(oos_start,8)
    result["oos_2026_end_equity"]=round(oos_end,8)
    result["oos_2026_net_return_pct"]=round((oos_end/oos_start-1)*100,6) if oos_start else None
    result["oos_2026_max_drawdown_pct"]=round(oos_dd,6) if oos_dd is not None else None
    result["equity_curve_points"]=len(c)
    return result

def main():
    data={}
    for sym in SYMBOLS:
        data[sym]=indicators(download_symbol(sym))
    rules=fetch_exchange_rules()
    funding={sym:fetch_funding(sym) for sym in SYMBOLS}
    result=backtest(data,funding,rules)
    os.makedirs("research-results",exist_ok=True)
    with open("research-results/nexus01_breakout_v1.json","w") as f: json.dump(result,f,indent=2)
    print(json.dumps({k:v for k,v in result.items() if k!="trades"},indent=2))
    print("RESULT_JSON=research-results/nexus01_breakout_v1.json")
if __name__=="__main__": main()
