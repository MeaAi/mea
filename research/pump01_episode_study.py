#!/usr/bin/env python3
"""PUMP-01 episode and lead-time validation. Event study only, not a trading backtest."""
import csv, io, json, os, time, zipfile
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import numpy as np
import pandas as pd

SYMBOLS = ["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT","NEARUSDT","FILUSDT","APTUSDT","ARBUSDT","OPUSDT","SUIUSDT","SEIUSDT","TIAUSDT","WIFUSDT","1000PEPEUSDT","JUPUSDT","ONDOUSDT","INJUSDT","AAVEUSDT","UNIUSDT","RENDERUSDT","FETUSDT","1000BONKUSDT","1000SATSUSDT","TURBOUSDT"]
START, END = "2024-01", "2026-11"
THRESHOLDS = [0.20, 0.50, 1.00, 2.00]
HORIZONS = {"24h":24, "7d":168}
LEADS = [48,24,12,6,3,1]
COOLDOWN_HOURS = 168

def months():
    return [str(x) for x in pd.period_range(START, pd.Period(END,freq="M")-1,freq="M")]

def fetch(symbol, month):
    y,m=month.split("-")
    url=f"https://data.binance.vision/data/futures/um/monthly/klines/{symbol}/1h/{symbol}-1h-{y}-{m}.zip"
    try:
        with urlopen(Request(url,headers={"User-Agent":"PUMP01-episodes/1.0"}),timeout=60) as r: raw=r.read()
    except HTTPError as e:
        if e.code==404: return None
        raise
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        name=next(n for n in z.namelist() if n.endswith(".csv"))
        rows=list(csv.reader(io.TextIOWrapper(z.open(name),encoding="utf-8")))
    if rows and rows[0][0].lower() in ("open_time","opentime"): rows=rows[1:]
    if not rows: return None
    x=pd.DataFrame(rows).iloc[:,:11]
    x.columns=["open_time","open","high","low","close","volume","close_time","quote_volume","trades","taker_buy_base","taker_buy_quote"]
    for c in ["open","high","low","close","volume","quote_volume","taker_buy_base"]: x[c]=pd.to_numeric(x[c],errors="coerce")
    x["time"]=pd.to_datetime(pd.to_numeric(x.open_time,errors="coerce"),unit="ms",utc=True)
    return x.dropna(subset=["time","open","high","low","close","volume"]).set_index("time")[["open","high","low","close","volume","quote_volume","taker_buy_base"]]

def features(x):
    x=x.copy()
    x["dd30"]=x.close/x.close.rolling(720,min_periods=480).max()-1
    x["dd60"]=x.close/x.close.rolling(1440,min_periods=960).max()-1
    lr=np.log(x.close/x.close.shift(1))
    x["rv7"]=lr.rolling(168).std()*np.sqrt(8760)
    x["rv7_pct"]=x.rv7.rolling(4320,min_periods=720).rank(pct=True)
    x["vol_ratio"]=x.quote_volume/x.quote_volume.rolling(168).median()
    x["taker_buy_ratio"]=x.taker_buy_base/x.volume.replace(0,np.nan)
    x["ret24"]=x.close/x.close.shift(24)-1
    x["watch"]=(x[["dd30","dd60","rv7_pct","vol_ratio","taker_buy_ratio","ret24"]].notna().all(axis=1)
       &(x[["dd30","dd60"]].min(axis=1)<=-0.30)&(x.rv7_pct<=0.25)
       &(x.vol_ratio>=1.25)&(x.taker_buy_ratio>=0.53)&(x.ret24<0.15))
    return x

def main():
    os.makedirs("research-results",exist_ok=True)
    events=[]; signals=[]; coverage={}
    for symbol in SYMBOLS:
        chunks=[]; missing=[]
        for m in months():
            try: d=fetch(symbol,m)
            except Exception as e:
                print(f"FETCH_ERROR {symbol} {m}: {e}",flush=True); d=None
            if d is None: missing.append(m)
            else: chunks.append(d)
            time.sleep(0.02)
        if not chunks:
            coverage[symbol]={"rows":0,"missing_months":missing}; continue
        x=pd.concat(chunks).sort_index()
        x=x[~x.index.duplicated(keep="last")]
        x=features(x)
        coverage[symbol]={"rows":len(x),"first":x.index.min().isoformat(),"last":x.index.max().isoformat(),"missing_months":missing}
        watch_times=x.index[x.watch.fillna(False)]
        signals.extend([(symbol,t) for t in watch_times])
        for hname,h in HORIZONS.items():
            past=x.close.shift(h)
            # Event is first hourly candle whose high reaches +threshold from close h hours earlier.
            for thr in THRESHOLDS:
                hit=(x.high >= past*(1+thr)) & past.notna()
                hit_times=x.index[hit.fillna(False)]
                last_event=None
                for t in hit_times:
                    if last_event is not None and (t-last_event).total_seconds()<COOLDOWN_HOURS*3600:
                        continue
                    events.append({"symbol":symbol,"horizon":hname,"threshold_pct":int(thr*100),"time":t})
                    last_event=t
        print(f"DONE {symbol} rows={len(x)} watch={int(x.watch.sum())}",flush=True)

    event_frame=pd.DataFrame(events)
    signal_frame=pd.DataFrame(signals,columns=["symbol","time"])
    summary={}
    for hname in HORIZONS:
      for thr in THRESHOLDS:
        ev=event_frame[(event_frame.horizon==hname)&(event_frame.threshold_pct==int(thr*100))] if len(event_frame) else pd.DataFrame()
        key=f"{hname}_plus_{int(thr*100)}pct"
        item={"deduplicated_events":int(len(ev))}
        for lead in LEADS:
            captured=0
            if len(ev) and len(signal_frame):
                for _,e in ev.iterrows():
                    prior=signal_frame[(signal_frame.symbol==e.symbol)&(signal_frame.time<=e.time-pd.Timedelta(hours=lead))&(signal_frame.time>e.time-pd.Timedelta(hours=lead+1))]
                    if len(prior): captured+=1
            item[f"signal_exactly_{lead}h_before_pct"]=round(100*captured/len(ev),3) if len(ev) else None
        # At least one watch signal in preceding lead window.
        for lead in LEADS:
            captured=0
            if len(ev) and len(signal_frame):
                for _,e in ev.iterrows():
                    prior=signal_frame[(signal_frame.symbol==e.symbol)&(signal_frame.time<e.time)&(signal_frame.time>=e.time-pd.Timedelta(hours=lead))]
                    if len(prior): captured+=1
            item[f"signal_within_{lead}h_before_pct"]=round(100*captured/len(ev),3) if len(ev) else None
        summary[key]=item

    # Signal precision: fraction of hourly watch timestamps followed by >=20% high move
    # within the next 24h/7d, then deduplicated by symbol and 168h.
    precision={}
    for hname,h in HORIZONS.items():
      for thr in THRESHOLDS:
        denom=len(signal_frame); hits=0
        if denom:
          for symbol in SYMBOLS:
            # Reconstruct a lookup from event timestamps: event timestamp within forward horizon.
            sigs=signal_frame[signal_frame.symbol==symbol]
            evs=event_frame[(event_frame.symbol==symbol)&(event_frame.horizon==hname)&(event_frame.threshold_pct==int(thr*100))]
            for st in sigs.time:
              if ((evs.time>st)&(evs.time<=st+pd.Timedelta(hours=h))).any(): hits+=1
        precision[f"{hname}_plus_{int(thr*100)}pct"]={"watch_timestamps":denom,"followed_by_dedup_event":hits,"precision_pct":round(100*hits/denom,4) if denom else None}

    out={"experiment":"PUMP-01 deduplicated pump episodes and lead-time study","status":"episode_study_complete_not_trade_backtest",
      "period_start":START,"period_end_exclusive":END,"symbols_loaded":len([x for x in coverage.values() if x.get("rows",0)>0]),
      "coverage":coverage,"event_definition":"first hourly candle whose high is >= close 24h or 7d earlier times (1+threshold); deduplicated per symbol/threshold/horizon with 168h cooldown",
      "watch_definition":"30d or 60d drawdown <= -30%; 7d realized-volatility percentile <=25%; quote-volume >=1.25x trailing 7d median; taker-buy base-volume ratio >=0.53; completed 24h return <15%",
      "lead_time_summary":summary,"watch_precision_summary":precision,
      "lead_time_method":"For each deduplicated event, measure whether any watch timestamp occurred in the preceding 48/24/12/6/3/1 hours; exact-hour fields are also reported.",
      "limitations":["Event definitions are mechanical threshold crossings from a fixed 24h/7d lagged close, not manually curated pump episodes.","168h cooldown can merge separate pumps and may suppress repeated events.","This is a signal-timing study, not a trade simulation; high-touch fills, exits, funding, spreads and capacity are not modeled.","Fixed 33-symbol basket and survivorship/listing bias remain.","Watch rule is unchanged from PUMP-01; no threshold tuning performed.","Signals are hourly and become available only after the candle closes."]}
    with open("research-results/pump01_episode_study.json","w") as f: json.dump(out,f,indent=2,default=str)
    print(json.dumps({"symbols_loaded":out["symbols_loaded"],"lead_time_summary":summary,"watch_precision_summary":precision},indent=2),flush=True)

if __name__=="__main__": main()
