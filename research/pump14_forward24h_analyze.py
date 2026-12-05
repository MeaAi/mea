#!/usr/bin/env python3
"""Frozen PUMP14 forward-24h event/control validation on four new symbols."""
from __future__ import annotations
import argparse, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

def load_minutes(archives: Path) -> pd.DataFrame:
    frames=[]
    for zp in sorted(archives.glob("*.zip")):
        symbol=zp.name.split("-")[0]
        with zipfile.ZipFile(zp) as z:
            member=next(n for n in z.namelist() if n.lower().endswith(".csv"))
            with z.open(member) as f: x=pd.read_csv(f,header=0)
        x=x.iloc[:,:7].copy()
        x.columns=["agg_id","price","qty","first_id","last_id","timestamp","buyer_is_maker"]
        ts=pd.to_numeric(x.timestamp,errors="raise")
        if ts.max()<10**11: ts=ts*1000
        x["time"]=pd.to_datetime(ts,unit="ms",utc=True).dt.floor("min")
        x["ms_time"]=pd.to_datetime(ts,unit="ms",utc=True).dt.floor("ms")
        x["price"]=pd.to_numeric(x.price,errors="raise")
        x["qty"]=pd.to_numeric(x.qty,errors="raise")
        x["quote"]=x.price*x.qty
        maker=x.buyer_is_maker.astype(str).str.lower().isin(["true","1"])
        x["side"]=np.where(~maker,"buy","sell")
        x["buy_quote"]=np.where(x.side=="buy",x.quote,0.0)
        x["sell_quote"]=np.where(x.side=="sell",x.quote,0.0)
        # Same-millisecond/same-aggressor cluster proxy; aggTrades has no original order ID.
        rush=x.groupby(["ms_time","side"],sort=False).agg(n=("quote","size"),q=("quote","sum")).reset_index()
        rush=rush[rush.n>=2].copy()
        rush["minute"]=rush.ms_time.dt.floor("min")
        rp=rush.groupby(["minute","side"]).q.sum().unstack(fill_value=0)
        for side in ("buy","sell"):
            if side not in rp.columns: rp[side]=0.0
        rp=rp.rename(columns={"buy":"rush_buy_quote","sell":"rush_sell_quote"})
        rp=rp.join(rush.groupby("minute").size().rename("rush_clusters"))
        m=x.groupby("time").agg(high=("price","max"),close=("price","last"),
            quote_volume=("quote","sum"),buy_quote=("buy_quote","sum"),
            sell_quote=("sell_quote","sum"),trades=("agg_id","size"))
        m=m.join(rp.rename_axis("time"),how="left")
        for c in ("rush_buy_quote","rush_sell_quote","rush_clusters"):
            if c not in m: m[c]=0
            m[c]=m[c].fillna(0)
        m["symbol"]=symbol
        frames.append(m.reset_index())
    if not frames: raise RuntimeError("No aggTrades ZIP archives found")
    return pd.concat(frames,ignore_index=True).sort_values(["symbol","time"])

def last_close(x,t):
    q=x.loc[x.index<t,"close"].dropna()
    return float(q.iloc[-1]) if len(q) else np.nan

def first_cross(x,start,end,threshold):
    w=x.loc[(x.index>=start)&(x.index<=end)]
    h=w[w.high>=threshold]
    return h.index[0] if len(h) else pd.NaT

def snapshot(x,decision,hours):
    w=x.loc[(x.index>=decision-pd.Timedelta(hours=hours))&(x.index<decision)]
    q=float(w.quote_volume.sum())
    rb=float(w.rush_buy_quote.sum()); rs=float(w.rush_sell_quote.sum())
    b=float(w.buy_quote.sum()); s=float(w.sell_quote.sum())
    return dict(observed_trade_minutes=len(w),quote_volume=q,
        rush_quote_share=(rb+rs)/q if q else np.nan,
        rush_imbalance=(rb-rs)/(rb+rs) if rb+rs else np.nan,
        buy_imbalance=(b-s)/q if q else np.nan,trades=int(w.trades.sum()))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--pairs",type=Path,required=True)
    ap.add_argument("--archives",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args(); a.output.mkdir(parents=True,exist_ok=True)
    data=load_minutes(a.archives)
    pairs=pd.read_csv(a.pairs)
    pairs["event_anchor_utc"]=pd.to_datetime(pairs.event_anchor_utc,utc=True)
    pairs["control_anchor_utc"]=pd.to_datetime(pairs.control_anchor_utc,utc=True)
    by={s:g.set_index("time").sort_index() for s,g in data.groupby("symbol")}
    validations=[]; snapshots=[]
    for pid,p in pairs.iterrows():
        sym=p.symbol; e=p.event_anchor_utc; c=p.control_anchor_utc; x=by.get(sym)
        if x is None:
            validations.append(dict(pair_id=pid,symbol=sym,valid=False,reason="symbol_missing")); continue
        eb=last_close(x,e); cb=last_close(x,c)
        if not np.isfinite(eb) or not np.isfinite(cb):
            validations.append(dict(pair_id=pid,symbol=sym,valid=False,reason="reference_close_missing")); continue
        eth=eb*1.20; cth=cb*1.20
        epre=first_cross(x,e-pd.Timedelta(minutes=60),e-pd.Timedelta(minutes=1),eth)
        efut=first_cross(x,e,e+pd.Timedelta(hours=24)-pd.Timedelta(minutes=1),eth)
        cpre=first_cross(x,c-pd.Timedelta(minutes=60),c-pd.Timedelta(minutes=1),cth)
        cfut=first_cross(x,c,c+pd.Timedelta(hours=24)-pd.Timedelta(minutes=1),cth)
        evok=pd.notna(efut) and pd.isna(epre)
        cok=pd.isna(cpre) and pd.isna(cfut)
        valid=bool(evok and cok)
        reason="valid" if valid else ";".join(z for z,b in [
            ("event_missing_forward24h_cross",pd.notna(efut)),
            ("event_crossed_before_anchor",pd.isna(epre)),
            ("control_not_negative",cok)] if not b)
        validations.append(dict(pair_id=pid,symbol=sym,event_reference_close=eb,
            event_threshold=eth,event_prior_cross_utc=epre,event_onset_utc=efut,
            event_onset_lead_minutes=((efut-e).total_seconds()/60 if pd.notna(efut) else np.nan),
            control_reference_close=cb,control_threshold=cth,control_prior_cross_utc=cpre,
            control_forward_cross_utc=cfut,event_valid=evok,control_valid=cok,valid=valid,reason=reason))
        if not valid: continue
        for kind,anchor in (("event",e),("control",c)):
            for lead in (0,60):
                d=anchor-pd.Timedelta(minutes=lead)
                vals={}
                for h in (3,12):
                    if d-pd.Timedelta(hours=h)<x.index.min():
                        vals={}; break
                    vals[h]=snapshot(x,d,h)
                if not vals: continue
                acc=vals[3]["rush_quote_share"]-vals[12]["rush_quote_share"]
                snapshots.append(dict(pair_id=pid,symbol=sym,kind=kind,
                    decision_lead_minutes=lead,decision_time_utc=d,
                    event_onset_utc=efut if kind=="event" else pd.NaT,
                    actual_onset_lead_from_decision_minutes=((efut-d).total_seconds()/60 if kind=="event" else np.nan),
                    burstiness_acceleration=acc,
                    rush_quote_share_3h=vals[3]["rush_quote_share"],
                    rush_quote_share_12h=vals[12]["rush_quote_share"],
                    rush_imbalance_3h=vals[3]["rush_imbalance"],
                    buy_imbalance_3h=vals[3]["buy_imbalance"],
                    quote_volume_3h=vals[3]["quote_volume"],
                    quote_volume_12h=vals[12]["quote_volume"],
                    observed_trade_minutes_3h=vals[3]["observed_trade_minutes"],
                    observed_trade_minutes_12h=vals[12]["observed_trade_minutes"]))
    v=pd.DataFrame(validations); s=pd.DataFrame(snapshots)
    v.to_csv(a.output/"pair_validation.csv",index=False)
    s.to_csv(a.output/"snapshots.csv",index=False)
    out=[]
    if len(s):
        for (pid,sym,lead),g in s.groupby(["pair_id","symbol","decision_lead_minutes"]):
            ev=g[g.kind=="event"]; co=g[g.kind=="control"]
            if len(ev)==1 and len(co)==1:
                out.append(dict(pair_id=pid,symbol=sym,decision_lead_minutes=lead,
                    event_acceleration=ev.iloc[0].burstiness_acceleration,
                    control_acceleration=co.iloc[0].burstiness_acceleration,
                    paired_difference=ev.iloc[0].burstiness_acceleration-co.iloc[0].burstiness_acceleration,
                    event_onset_lead_from_decision_minutes=ev.iloc[0].actual_onset_lead_from_decision_minutes))
    r=pd.DataFrame(out); r.to_csv(a.output/"paired_burstiness_results.csv",index=False)
    primary=r[r.decision_lead_minutes==0] if len(r) else r
    secondary=r[r.decision_lead_minutes==60] if len(r) else r
    summary=[
        f"candidate_pairs={len(pairs)}",f"valid_pairs={int(v.valid.sum()) if len(v) else 0}",
        f"minute_rows={len(data)}",
        f"primary_positive_pairs={(primary.paired_difference>0).sum() if len(primary) else 0}/{len(primary)}",
        f"primary_median_paired_difference={primary.paired_difference.median() if len(primary) else np.nan}",
        f"secondary_positive_pairs={(secondary.paired_difference>0).sum() if len(secondary) else 0}/{len(secondary)}",
        f"secondary_median_paired_difference={secondary.paired_difference.median() if len(secondary) else np.nan}",
        "target=first 1m high >= 1.20 * last close strictly before anchor within [anchor,anchor+24h)",
        "event exclusion=no same threshold crossing in [anchor-60m,anchor)",
        "control exclusion=no same threshold crossing in [anchor-60m,anchor+24h)",
        "feature=trailing_3h_rush_quote_share_minus_trailing_12h_rush_quote_share",
        "rush cluster is a same-ms/same-aggressor proxy, not verified original-order flow",
        "no threshold tuning, live alerts, or orders"]
    (a.output/"summary.txt").write_text("\\n".join(summary)+"\\n")
    print("\\n".join(summary)); print(v.to_string(index=False)); print(r.to_string(index=False))

if __name__=="__main__": main()
