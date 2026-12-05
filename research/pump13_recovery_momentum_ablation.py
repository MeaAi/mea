#!/usr/bin/env python3
"""Reproduce the PUMP-13 recovery-momentum ablation from a PUMP-10 hourly CSV."""
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd

H, COOLDOWN, TP, SL = 48, 24, 0.20, 0.10

def add_forward(g):
    g = g.sort_values(["symbol", "time"]).copy()
    g["fwd_max"] = g.groupby("symbol").high.transform(lambda s: s.shift(-1).iloc[::-1].rolling(H, min_periods=H).max().iloc[::-1])
    g["fwd_min"] = g.groupby("symbol").low.transform(lambda s: s.shift(-1).iloc[::-1].rolling(H, min_periods=H).min().iloc[::-1])
    g["fwd_close"] = g.groupby("symbol").close.shift(-H)
    g["fwd_max_pct"] = g.fwd_max / g.close - 1
    g["fwd_min_pct"] = g.fwd_min / g.close - 1
    g["fwd_close_pct"] = g.fwd_close / g.close - 1
    good = pd.Series(np.nan, index=g.index)
    for _, c in g.groupby("symbol", sort=False):
        ix = c.index.to_numpy(); hi=c.high.to_numpy(); lo=c.low.to_numpy(); cl=c.close.to_numpy(); n=len(c)
        up=np.full(n,999); dn=np.full(n,999)
        for h in range(1,H+1):
            starts=np.arange(n-h)
            a=starts[(hi[starts+h] >= cl[starts]*(1+TP)) & (up[starts]==999)]
            b=starts[(lo[starts+h] <= cl[starts]*(1-SL)) & (dn[starts]==999)]
            up[a]=h; dn[b]=h
        valid=np.arange(n) <= n-H-1
        good.loc[ix[valid]]=((up[valid] < dn[valid]) & (up[valid] < 999)).astype(float)
    g["good_tp_before_sl"]=good
    return g

def cooldown(c, raw):
    out=pd.Series(False,index=c.index); last=None
    for i,r in c.sort_values("time").iterrows():
        if bool(raw.loc[i]) and (last is None or r.time-last >= pd.Timedelta(hours=COOLDOWN)):
            out.loc[i]=True; last=r.time
    return out

def event_starts(c):
    c=c.sort_values("time"); lab=c.label_pump_48h_20pct
    valid=lab.notna(); pos=lab.eq(1)&valid
    starts=[]; active=None; prev=None
    for t,p,v in zip(c.time,pos,valid):
        contiguous=prev is not None and t-prev==pd.Timedelta(hours=1)
        if p and (active is None or not contiguous):
            if active is not None: starts.append(active)
            active=t
        elif not p and active is not None:
            starts.append(active); active=None
        prev=t if v else None
    if active is not None: starts.append(active)
    return starts

def event_stats(g,sig):
    alerts=episodes=hits=0; leads=[]
    for _,c in g.groupby("symbol"):
        c=c.sort_values("time"); a=list(c.loc[sig.loc[c.index].to_numpy(),"time"])
        eps=event_starts(c); used=set()
        for onset in eps:
            elig=[(i,t) for i,t in enumerate(a) if i not in used and pd.Timedelta(0)<onset-t<=pd.Timedelta(hours=H)]
            if elig:
                i,t=max(elig,key=lambda x:x[1]); used.add(i); leads.append((onset-t).total_seconds()/3600)
        alerts+=len(a); episodes+=len(eps); hits+=len(used)
    return {"alerts":alerts,"episodes":episodes,"episodes_hit":hits,
            "episode_recall":hits/episodes if episodes else None,
            "matched_alert_precision":hits/alerts if alerts else None,
            "median_lead_hours":float(np.median(leads)) if leads else None}

def trade_replay(g,raw):
    trades=[]
    for sym,c0 in g.groupby("symbol"):
        c0=c0.sort_values("time"); rv=raw.loc[c0.index].to_numpy(); c=c0.reset_index(drop=True)
        last=None; i=0
        while i<len(c)-H:
            t=c.time.iloc[i]
            if rv[i] and (last is None or t-last>=pd.Timedelta(hours=COOLDOWN)):
                last=t; entry=float(c.close.iloc[i]); ex=None; reason=None; ret=None
                for h in range(1,H+1):
                    up=float(c.high.iloc[i+h]/entry-1); dn=float(c.low.iloc[i+h]/entry-1)
                    if dn<=-SL and up>=TP: ex=i+h; reason="same_bar_SL_conservative"; ret=-SL; break
                    if dn<=-SL: ex=i+h; reason="SL"; ret=-SL; break
                    if up>=TP: ex=i+h; reason="TP"; ret=TP; break
                if ex is None: ex=i+H; reason="TIME"; ret=float(c.close.iloc[ex]/entry-1)
                trades.append({"symbol":sym,"reason":reason,"return":ret})
                i=ex+1
            else: i+=1
    return pd.DataFrame(trades)

def summarize(g,sig,raw):
    d=g.loc[sig].dropna(subset=["fwd_max_pct","fwd_min_pct","fwd_close_pct","good_tp_before_sl"])
    tr=trade_replay(g,raw)
    tm={}
    if len(tr):
        tm={"trades":len(tr),"exits":tr.reason.value_counts().to_dict()}
        for cost in (0,.001,.002,.004):
            net=tr["return"]-cost; wins=float(net[net>0].sum()); loss=float(abs(net[net<0].sum()))
            tm[f"round_trip_cost_{cost:.3f}"]={"mean_net_return":float(net.mean()),
              "median_net_return":float(net.median()),"win_rate":float(net.gt(0).mean()),
              "profit_factor":wins/loss if loss else None}
        tm["per_symbol_mean_return"]={k:float(v) for k,v in tr.groupby("symbol")["return"].mean().items()}
    return {"alerts":{"signals":len(d),"future_high_ge_20pct":int(d.fwd_max_pct.ge(TP).sum()),
            "good_tp20_before_sl10":int(d.good_tp_before_sl.sum()),
            "good_rate":float(d.good_tp_before_sl.mean()) if len(d) else None,
            "median_max_adverse_48h":float(d.fwd_min_pct.median()) if len(d) else None,
            "median_close_return_48h":float(d.fwd_close_pct.median()) if len(d) else None},
            "events":event_stats(g,sig),"trades":tm}

def main():
    p=argparse.ArgumentParser(); p.add_argument("--features",required=True,type=Path); p.add_argument("--output",required=True,type=Path); a=p.parse_args()
    f=pd.read_csv(a.features,parse_dates=["time"]); f=add_forward(f)
    f["buy_ratio"]=f.taker_buy_quote/f.quote_volume.replace(0,np.nan)
    f["buy6"]=f.groupby("symbol").taker_buy_quote.transform(lambda s:s.rolling(6,min_periods=6).sum())
    f["qv6"]=f.groupby("symbol").quote_volume.transform(lambda s:s.rolling(6,min_periods=6).sum())
    f["imbalance6"]=2*f.buy6/f.qv6-1
    f["rule1"]=f.drawdown_7d.le(-.15)&f.qv_6h.ge(f.qv_6h_baseline_p95)
    f["rule2"]=f.rule1&f.ret_6h.between(-.02,.05)
    feat=["ret_1h","ret_6h","ret_24h","ret_7d","drawdown_7d","drawdown_30d","rv_24h","qv_6h_ratio","qv_6h_p95_ratio","buy_ratio","imbalance6","quote_volume","trades","good_tp_before_sl"]
    train=f[(f.year==2025)&(f.time<"2025-10-01")].dropna(subset=feat)
    threshold=float(train.ret_7d.quantile(.90))
    f["candidate_q90"]=f.rule1&f.ret_7d.ge(threshold)
    result={"candidate":"Rule1 AND ret_7d >= 2025 train q90","threshold_ret_7d":threshold,
      "training":"2025-01-01..2025-09-30","validation":"2025-10-03..2025-12-31","holdout":"2026-01-01..2026-12-04",
      "label":"TP +20% before SL -10% within 48 future hourly bars; same-hour double hit = SL",
      "execution":"close entry, 24h cooldown, one open trade per symbol, TP/SL or 48h close; costs excluded from gross",
      "periods":{}}
    for label,g in {"2025_validation":f[(f.year==2025)&(f.time>="2025-10-03")],
                    "2026_holdout":f[f.year==2026]}.items():
        result["periods"][label]={}
        for name in ("rule1","rule2","candidate_q90"):
            raw=g[name].fillna(False); sig=pd.Series(False,index=g.index)
            for _,c in g.groupby("symbol"): sig.loc[c.index]=cooldown(c,raw.loc[c.index]).to_numpy()
            result["periods"][label][name]=summarize(g,sig,raw)
    a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__": main()
