#!/usr/bin/env python3
"""PUMP-01 event study: point-in-time post-drawdown pump precursors.
Binance Vision monthly USD-M 1h klines; no API key. Event study only, not a trading backtest.
"""
import csv, io, json, math, os, time, zipfile
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import numpy as np
import pandas as pd

SYMBOLS = [
 "BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT",
 "LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT","NEARUSDT","FILUSDT","APTUSDT",
 "ARBUSDT","OPUSDT","SUIUSDT","SEIUSDT","TIAUSDT","WIFUSDT","1000PEPEUSDT","JUPUSDT",
 "ONDOUSDT","INJUSDT","AAVEUSDT","UNIUSDT","RENDERUSDT","FETUSDT","1000BONKUSDT",
 "1000SATSUSDT","TURBOUSDT"
]
START, END = "2024-01", "2026-11"  # END exclusive month
THRESHOLDS = [0.20, 0.50, 1.00, 2.00]
HORIZONS = {"24h":24, "7d":168}
FEE_ONE_WAY = 0.0005
SLIPPAGE_ONE_WAY = 0.0010
COOLDOWN_BARS = 48
MIN_DRAWDOWN = -0.30

def month_range():
    return [str(p) for p in pd.period_range(START, (pd.Period(END, freq="M")-1), freq="M")]

def fetch_month(symbol, month):
    y,m=month.split("-")
    url=f"https://data.binance.vision/data/futures/um/monthly/klines/{symbol}/1h/{symbol}-1h-{y}-{m}.zip"
    req=Request(url,headers={"User-Agent":"PUMP01-event-study/1.0"})
    try:
        with urlopen(req,timeout=60) as r: raw=r.read()
    except HTTPError as e:
        if e.code==404: return None
        raise
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        name=next(n for n in z.namelist() if n.endswith(".csv"))
        rows=list(csv.reader(io.TextIOWrapper(z.open(name),encoding="utf-8")))
    if rows and rows[0][0].lower() in ("open_time","opentime"): rows=rows[1:]
    if not rows: return None
    df=pd.DataFrame(rows)
    # Binance kline columns 0..10: open time, OHLCV, close time, quote volume,
    # trades, taker buy base, taker buy quote.
    df=df.iloc[:,:11]
    df.columns=["open_time","open","high","low","close","volume","close_time","quote_volume","trades","taker_buy_base","taker_buy_quote"]
    for c in ["open","high","low","close","volume","quote_volume","trades","taker_buy_base"]:
        df[c]=pd.to_numeric(df[c],errors="coerce")
    df["time"]=pd.to_datetime(pd.to_numeric(df.open_time,errors="coerce"),unit="ms",utc=True)
    return df.dropna(subset=["time","open","high","low","close","volume"]).set_index("time")[["open","high","low","close","volume","quote_volume","trades","taker_buy_base"]]

def load_symbol(symbol):
    frames=[]; missing=[]
    for m in month_range():
        x=fetch_month(symbol,m)
        if x is None: missing.append(m)
        else:
            frames.append(x)
            print(f"{symbol} {m} {len(x)}",flush=True)
        time.sleep(0.03)
    if not frames: return None, missing
    d=pd.concat(frames).sort_index()
    d=d[~d.index.duplicated(keep="last")]
    d["symbol"]=symbol
    return d,missing

def features(d):
    x=d.copy()
    # All indicators are backward-looking; the current hourly candle is closed.
    x["dd30"]=x.close/x.close.rolling(30*24,min_periods=24*20).max()-1
    x["dd60"]=x.close/x.close.rolling(60*24,min_periods=24*40).max()-1
    logret=np.log(x.close/x.close.shift(1))
    x["rv7"]=logret.rolling(7*24).std()*np.sqrt(24*365)
    x["rv30"]=logret.rolling(30*24).std()*np.sqrt(24*365)
    x["rv7_pct"]=x.rv7.rolling(180*24,min_periods=30*24).rank(pct=True)
    x["vol_ratio"]=x.quote_volume/(x.quote_volume.rolling(7*24).median())
    x["taker_buy_ratio"]=x.taker_buy_base/x.volume.replace(0,np.nan)
    x["ret24"]=x.close/x.close.shift(24)-1
    x["ret7d"]=x.close/x.close.shift(168)-1
    x["range7_pos"]=(x.close-x.low.rolling(168).min())/(x.high.rolling(168).max()-x.low.rolling(168).min()).replace(0,np.nan)
    # A pre-breakout watch signal: post-drawdown + volatility compression +
    # unusual volume + buyer imbalance, while avoiding a large completed 24h pump.
    x["watch"]=(x[["dd30","dd60","rv7_pct","vol_ratio","taker_buy_ratio","ret24"]].notna().all(axis=1)
       &(x[["dd30","dd60"]].min(axis=1)<=MIN_DRAWDOWN)
       &(x.rv7_pct<=0.25)
       &(x.vol_ratio>=1.25)
       &(x.taker_buy_ratio>=0.53)
       &(x.ret24<0.15))
    return x

def main():
    os.makedirs("research-results",exist_ok=True)
    all_data={}; coverage={}
    for s in SYMBOLS:
        try:
            d,missing=load_symbol(s)
            if d is not None and len(d)>30*24:
                all_data[s]=features(d)
                coverage[s]={"rows":len(d),"first":d.index.min().isoformat(),"last":d.index.max().isoformat(),"missing_months":missing}
            else: coverage[s]={"rows":0,"missing_months":missing,"status":"no_or_insufficient_archive"}
        except Exception as e:
            coverage[s]={"error":repr(e)}
            print(f"ERROR {s}: {e}",flush=True)
    if len(all_data)<10: raise RuntimeError(f"Only {len(all_data)} symbols loaded; require >=10")
    # BTC-relative strength is causal and joined only on timestamps available in BTC.
    btc=all_data.get("BTCUSDT")
    if btc is not None:
        btc_ret=btc.close.pct_change(24).rename("btc_ret24")
        for s,d in list(all_data.items()):
            d["btc_ret24"]=btc_ret.reindex(d.index)
            d["relative_strength24"]=d.ret24-d.btc_ret24
            all_data[s]=d
    rows=[]
    for s,d in all_data.items():
        # Sample at 6h intervals to reduce autocorrelation and signal spam.
        sampled=d.iloc[::6].copy()
        for horizon_name,h in HORIZONS.items():
            future_high=d.high.shift(-1).iloc[::-1].rolling(h,min_periods=h).max().iloc[::-1]
            future_low=d.low.shift(-1).iloc[::-1].rolling(h,min_periods=h).min().iloc[::-1]
            future_ret=future_high/d.close-1
            future_mae=future_low/d.close-1
            sampled[f"fwd_{horizon_name}"]=future_ret.reindex(sampled.index)
            sampled[f"mae_{horizon_name}"]=future_mae.reindex(sampled.index)
        for ts,r in sampled.iterrows():
            if pd.isna(r.get("fwd_24h")) or pd.isna(r.get("fwd_7d")): continue
            rows.append({
             "symbol":s,"time":ts.isoformat(),"watch":bool(r.watch),
             "dd30":float(r.dd30) if pd.notna(r.dd30) else None,
             "dd60":float(r.dd60) if pd.notna(r.dd60) else None,
             "rv7_pct":float(r.rv7_pct) if pd.notna(r.rv7_pct) else None,
             "vol_ratio":float(r.vol_ratio) if pd.notna(r.vol_ratio) else None,
             "taker_buy_ratio":float(r.taker_buy_ratio) if pd.notna(r.taker_buy_ratio) else None,
             "relative_strength24":float(r.relative_strength24) if pd.notna(r.get("relative_strength24")) else None,
             "fwd_24h":float(r.fwd_24h),"mae_24h":float(r.mae_24h),
             "fwd_7d":float(r.fwd_7d),"mae_7d":float(r.mae_7d)
            })
    frame=pd.DataFrame(rows)
    summary={}
    for hname in HORIZONS:
        for thr in THRESHOLDS:
            col=f"fwd_{hname}"
            valid=frame[frame[col].notna()]
            positives=valid[valid[col]>=thr]
            signals=valid[valid.watch]
            captured=signals[signals[col]>=thr]
            # Event recall: fraction of positive sampled opportunities where watch was already on.
            # Precision: fraction of watch timestamps reaching the threshold within horizon.
            summary[f"{hname}_plus_{int(thr*100)}pct"]={
             "sampled_opportunities":int(len(valid)),
             "positive_opportunities":int(len(positives)),
             "base_rate_pct":round(100*len(positives)/len(valid),4) if len(valid) else None,
             "watch_signals":int(len(signals)),
             "watch_precision_pct":round(100*len(captured)/len(signals),4) if len(signals) else None,
             "watch_recall_pct":round(100*len(captured)/len(positives),4) if len(positives) else None,
             "lift_vs_base_rate":round((len(captured)/len(signals))/(len(positives)/len(valid)),4) if len(signals) and len(positives) and len(valid) else None,
             "median_forward_high_return_watch_pct":round(100*signals[col].median(),4) if len(signals) else None,
             "median_adverse_excursion_watch_pct":round(100*signals[f"mae_{hname}"].median(),4) if len(signals) else None,
             "median_adverse_excursion_positive_pct":round(100*positives[f"mae_{hname}"].median(),4) if len(positives) else None
            }
    # Signal-level outcome and estimated round-trip friction; not an executable PnL simulation.
    watch=frame[frame.watch].copy()
    if len(watch):
        watch["net_24h_if_threshold20"] = np.where(watch.fwd_24h>=0.20,0.20,watch.fwd_24h)-2*(FEE_ONE_WAY+SLIPPAGE_ONE_WAY)
        signal_summary={
          "watch_count":int(len(watch)),
          "watch_symbols":int(watch.symbol.nunique()),
          "median_24h_forward_high_pct":round(100*watch.fwd_24h.median(),4),
          "median_7d_forward_high_pct":round(100*watch.fwd_7d.median(),4),
          "median_7d_adverse_excursion_pct":round(100*watch.mae_7d.median(),4),
          "median_volume_ratio":round(watch.vol_ratio.median(),4),
          "median_taker_buy_ratio":round(watch.taker_buy_ratio.median(),4),
          "illustrative_net_if_exit_at_20pct_cap_median_pct":round(100*watch.net_24h_if_threshold20.median(),4)
        }
    else: signal_summary={"watch_count":0}
    result={
      "experiment":"PUMP-01 post-drawdown pump precursor event study",
      "status":"event_study_complete_not_trade_backtest",
      "period_start":START,"period_end_exclusive":END,
      "universe_requested":SYMBOLS,"symbols_loaded":list(all_data),
      "symbol_count_loaded":len(all_data),"coverage":coverage,
      "sampling":"one observation per symbol every 6 hours; forward high and low use next 24h/168h bars",
      "watch_definition":"30d or 60d drawdown <= -30%; 7d realized-volatility percentile <=25%; quote-volume >=1.25x trailing 7d median; taker-buy base-volume ratio >=0.53; completed 24h return <15%",
      "threshold_summary":summary,"watch_signal_summary":signal_summary,
      "cost_assumption":{"one_way_fee":FEE_ONE_WAY,"one_way_slippage":SLIPPAGE_ONE_WAY},
      "limitations":[
       "Universe is a predeclared 33-symbol research basket, not a complete point-in-time Binance listing universe; survivorship and selection bias remain.",
       "6-hour sampled observations overlap in forward horizons; counts are opportunities, not independent pump events.",
       "Forward high/low labels are event-study outcomes, not realizable fills; no actual entry/exit or position-sizing backtest is performed.",
       "The watch rule is a transparent initial heuristic, not trained or optimized; results require chronological out-of-sample validation.",
       "Historical taker-buy volume is available from klines; historical open interest, order-book depth and spread are not yet included.",
       "A watch signal can occur after an event has already started; signal lead-time must be separately verified in event-episode analysis.",
       "Fee and slippage assumptions are illustrative and may understate costs in thin altcoins."
      ]
    }
    with open("research-results/pump01_event_study.json","w") as f: json.dump(result,f,indent=2)
    print(json.dumps({k:v for k,v in result.items() if k!="coverage"},indent=2),flush=True)
    print("RESULT_JSON=research-results/pump01_event_study.json",flush=True)

if __name__=="__main__": main()
