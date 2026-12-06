#!/usr/bin/env python3
"""PUMP52 Rose-style daily breakout/retest audit on the frozen PUMP10 hourly panel.

Input: pump10-continuous-panel-qa-baseline.zip (GitHub Actions artifact).
No network access and no new market-data download required.
"""
import argparse, json, zipfile
import numpy as np
import pandas as pd

def cooldown(mask, frame, hours=48):
    kept=pd.Series(False,index=frame.index)
    for _,g in frame[mask].groupby("symbol"):
        last=None
        for i,r in g.sort_values("close_time").iterrows():
            if last is None or (r.close_time-last).total_seconds()>=hours*3600:
                kept.loc[i]=True
                last=r.close_time
    return kept

def evaluate(mask, frame, hours=48):
    selected=frame[cooldown(mask,frame,hours)]
    tp=int(selected.target20.sum()); fp=len(selected)-tp
    positives=int(frame.target20.sum()); negatives=len(frame)-positives
    out={"signals":len(selected),"hits_20pct_48h":tp,"false_alerts":fp,
         "precision":tp/len(selected) if len(selected) else None,
         "recall_positive_days":tp/positives if positives else None,
         "control_fpr":fp/negatives if negatives else None,
         "false_alerts_per_coin_day":fp/len(frame) if len(frame) else None,
         "by_year":{},"by_symbol":{}}
    for year,g in selected.groupby(selected.close_time.dt.year):
        out["by_year"][str(year)]={"signals":len(g),"hits":int(g.target20.sum()),
                                   "precision":float(g.target20.mean()) if len(g) else None}
    for sym,g in selected.groupby("symbol"):
        out["by_symbol"][sym]={"signals":len(g),"hits":int(g.target20.sum()),
                               "precision":float(g.target20.mean()) if len(g) else None}
    return out,selected

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("artifact_zip")
    ap.add_argument("--output",default="pump52_results.json")
    args=ap.parse_args()
    with zipfile.ZipFile(args.artifact_zip) as z:
        h=pd.read_csv(z.open("pump10_hourly_features.csv"))
    h["time"]=pd.to_datetime(h.time,utc=True)
    daily=[]
    for sym,g in h.sort_values("time").groupby("symbol"):
        d=g.set_index("time").resample("1D").agg(open=("open","first"),high=("high","max"),
             low=("low","min"),close=("close","last"),n=("close","count"))
        d=d[d.n==24].copy()
        d["symbol"]=sym
        daily.append(d.reset_index())
    D=pd.concat(daily,ignore_index=True).sort_values(["symbol","time"])
    parts=[]
    for sym,g in D.groupby("symbol"):
        g=g.sort_values("time").copy()
        g["ema25"]=g.close.ewm(span=25,adjust=False).mean()
        g["ema200"]=g.close.ewm(span=200,adjust=False).mean()
        g["prior_high20"]=g.high.shift(1).rolling(20,min_periods=20).max()
        for w in [30,60,180,365,500,600]:
            g[f"range{w}"]=g.high.rolling(w,min_periods=w).max()/g.low.rolling(w,min_periods=w).min()-1
        g["future_high48"]=pd.concat([g.high.shift(-1),g.high.shift(-2)],axis=1).max(axis=1)
        g["target20"]=g.future_high48/g.close-1>=.20
        g["close_time"]=g.time+pd.Timedelta(days=1)
        parts.append(g)
    D=pd.concat(parts,ignore_index=True).sort_values(["symbol","close_time"]).reset_index(drop=True)
    breakout=(D.close>D.prior_high20)&(D.close>D.ema25)
    breakout_ema200=breakout&(D.close>D.ema200)
    result={"sample":{"daily_coin_days":len(D),"symbols":int(D.symbol.nunique()),
                      "positive_days":int(D.target20.sum()),"negative_days":int((~D.target20).sum()),
                      "positive_rate":float(D.target20.mean()),
                      "start":str(D.close_time.min()),"end":str(D.close_time.max())},
            "cooldown_hours":48,"variants":{}}
    for name,mask in [
        ("20d_breakout_close_above_EMA25",breakout),
        ("20d_breakout_close_above_EMA25_and_EMA200",breakout_ema200),
        ("breakout_plus_30d_range_le_70pct",breakout&(D.range30<=.70)),
        ("breakout_plus_60d_range_le_70pct",breakout&(D.range60<=.70)),
    ]:
        result["variants"][name],_=evaluate(mask,D,48)
    # Breakout followed by a completed retest within five daily bars.
    retest=pd.Series(False,index=D.index)
    for _,g in D.groupby("symbol"):
        ids=list(g.sort_values("close_time").index)
        for pos,i in enumerate(ids):
            level=D.loc[i,"prior_high20"]
            if pd.isna(level) or not (D.loc[i,"close"]>level and D.loc[i,"close"]>D.loc[i,"ema25"]): continue
            for j in ids[pos+1:pos+6]:
                if (D.loc[j,"low"]<=level*1.01 and D.loc[j,"close"]>=level*.995
                    and D.loc[j,"close"]>D.loc[j,"ema25"]):
                    retest.loc[j]=True
                    break
    result["variants"]["20d_breakout_then_5d_retest_EMA25"],_=evaluate(retest,D,48)
    result["signals_ema200"],selected=evaluate(breakout_ema200,D,48)
    result["ema200_signal_rows"]=selected[["symbol","close_time","close","target20","future_high48"]].assign(
        max_return=lambda x:x.future_high48/x.close-1).to_dict("records")
    with open(args.output,"w") as f: json.dump(result,f,indent=2,default=str)
    print(json.dumps(result,indent=2,default=str))

if __name__=="__main__": main()
