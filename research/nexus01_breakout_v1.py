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

def backtest(data):
    # Deterministic merged event stream. At most one position is open portfolio-wide.
    all_times=sorted(set().union(*(set(d.index) for d in data.values())))
    lookup={s:d for s,d in data.items()}
    equity=100.0; peak=100.0; maxdd=0.0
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
                    qty=min(equity*MAX_GROSS/entry,(equity*RISK_FRACTION)/stop_dist)
                    if qty>0:
                        fee=qty*entry*FEE
                        equity-=fee
                        pos={"symbol":sym,"side":side,"entry":entry,"qty":qty,"stop":entry-side*stop_dist,"best":entry,"entry_time":ts,"entry_fee":fee}
                pending=None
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
    c["month"]=c.index.to_period("M").astype(str)
    monthly=c.groupby("month").equity.agg(["first","last"])
    monthly["return_pct"]=(monthly["last"]/monthly["first"]-1)*100
    returns=[float(x) for x in monthly.return_pct]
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
        "max_gross_leverage":MAX_GROSS,"atr_stop":ATR_STOP,"trailing_atr":TRAIL_ATR,
        "monthly_returns_pct":{str(k):round(float(v),4) for k,v in monthly.return_pct.items()},
        "months_10x":int(sum(x>=900 for x in returns)),
        "best_month_pct":round(max(returns),4) if returns else None,
        "worst_month_pct":round(min(returns),4) if returns else None,
        "cagr_pct":round(cagr*100,4) if cagr is not None else None,
        "trades":trades,
        "limitations":["5m OHLC cannot resolve intrabar order; stop fills at stop price plus adverse slippage approximation","single-position portfolio; no exchange liquidation engine simulation","Binance Vision archive coverage must be checked in run logs","in-sample and OOS periods are reported separately; no parameter optimization performed"]
    }
    # Chronological split: 2024-2025 development, 2026 untouched validation.
    split=pd.Timestamp("2026-01-01",tz="UTC")
    result["development_trades"]=sum(pd.Timestamp(t["exit_time"])<split for t in trades)
    result["oos_2026_trades"]=sum(pd.Timestamp(t["exit_time"])>=split for t in trades)
    result["equity_curve_points"]=len(c)
    return result

def main():
    data={}
    for sym in SYMBOLS:
        data[sym]=indicators(download_symbol(sym))
    result=backtest(data)
    os.makedirs("research-results",exist_ok=True)
    with open("research-results/nexus01_breakout_v1.json","w") as f: json.dump(result,f,indent=2)
    print(json.dumps({k:v for k,v in result.items() if k!="trades"},indent=2))
    print("RESULT_JSON=research-results/nexus01_breakout_v1.json")
if __name__=="__main__": main()
