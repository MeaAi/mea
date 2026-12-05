#!/usr/bin/env python3
"""PUMP14 forward-24h matched event/control analysis with true minute-onset alignment."""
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
            with z.open(member) as f:
                x=pd.read_csv(f,header=0)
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

def last_close_at_or_before(x,t):
    q=x.loc[x.index<=t,"close"].dropna()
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
        sym=p.symbol; et=p.event_anchor_utc; ct=p.control_anchor_utc; x=by.get(sym)
        if x is None:
            validations.append(dict(pair_id=pid,symbol=sym,valid=False,reason="symbol_missing")); continue
        # Manifest timestamps are hourly event-label CLOSE times, not pump onset.
        # Reconstruct the true 1m onset in the preceding 24h; it must lie in the
        # final hour before the label, matching the corrected PUMP14 convention.
        eb=last_close_at_or_before(x,et-pd.Timedelta(hours=24))
        cb=last_close_at_or_before(x,ct-pd.Timedelta(hours=24))
        if not np.isfinite(eb) or not np.isfinite(cb):
            validations.append(dict(pair_id=pid,symbol=sym,valid=False,reason="reference_close_missing")); continue
        eth=eb*1.20; cth=cb*1.20
        ecross=first_cross(x,et-pd.Timedelta(hours=24),et,eth)
        eok=pd.notna(ecross) and ecross>=et-pd.Timedelta(hours=1)
        ccheck=x.loc[(x.index>=ct-pd.Timedelta(hours=24))&(x.index<=ct+pd.Timedelta(hours=48))]
        ccross=ccheck[ccheck.high>=cth]
        cok=len(ccross)==0
        offset=(et-ecross) if eok else pd.NaT
        ca=(ct-offset) if eok else pd.NaT
        reasons=[]
        if not eok:
            reasons.append("event_no_cross_in_preceding_hour" if pd.notna(ecross) else "event_no_24h_cross")
        if not cok: reasons.append("control_crossed_in_exclusion_window")
        valid=bool(eok and cok)
        validations.append(dict(pair_id=pid,symbol=sym,event_label_utc=et,
            event_reference_close=eb,event_threshold=eth,event_first_cross_utc=ecross,
            event_lead_minutes=(offset.total_seconds()/60 if pd.notna(offset) else np.nan),
            event_valid=eok,control_label_utc=ct,control_reference_close=cb,
            control_threshold=cth,control_first_cross_utc=(ccross.index[0] if len(ccross) else pd.NaT),
            control_valid=cok,aligned_control_decision_utc=ca,valid=valid,
            reason="valid" if valid else ";".join(reasons)))
        if not valid: continue
        for kind,anchor in (("event",ecross),("control",ca)):
            for lead in (0,60):
                decision=anchor-pd.Timedelta(minutes=lead)
                vals={}
                for h in (3,12):
                    if decision-pd.Timedelta(hours=h)<x.index.min():
                        vals={}; break
                    vals[h]=snapshot(x,decision,h)
                if not vals: continue
                accel=vals[3]["rush_quote_share"]-vals[12]["rush_quote_share"]
                snapshots.append(dict(pair_id=pid,symbol=sym,kind=kind,
                    decision_lead_minutes=lead,decision_time_utc=decision,
                    actual_onset_lead_minutes=((ecross-decision).total_seconds()/60 if kind=="event" else np.nan),
                    burstiness_acceleration=accel,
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
                    event_onset_lead_from_decision_minutes=ev.iloc[0].actual_onset_lead_minutes))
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
        "target=first 1m high >= 1.20 * close at or before label_time-24h within [label_time-24h,label_time]",
        "event onset must be in the final 60 minutes before the hourly label close",
        "control exclusion=no same +20% crossing in [control_label-24h,control_label+48h)",
        "control decision time shifted by event label-to-onset offset",
        "feature=trailing_3h_rush_quote_share_minus_trailing_12h_rush_quote_share",
        "rush cluster is a same-ms/same-aggressor proxy, not verified original-order flow",
        "no threshold tuning, live alerts, or orders"]
    (a.output/"summary.txt").write_text("\\n".join(summary)+"\\n")
    print("\\n".join(summary)); print(v.to_string(index=False)); print(r.to_string(index=False))

if __name__=="__main__": main()
