#!/usr/bin/env python3
"""PUMP14 matched event/control analysis using the exact PUMP-02 hourly-label semantics."""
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

def inspect_anchor(x, anchor):
    # PUMP-02 event timestamp is the 1h kline OPEN time. The threshold
    # compares this hour's high with the close of the 1h candle 24 rows earlier.
    ref_time=anchor-pd.Timedelta(hours=23)
    ref=x.loc[x.index<=ref_time-pd.Timedelta(minutes=1),"close"].dropna()
    if ref.empty: return None
    base=float(ref.iloc[-1]); threshold=base*1.20
    prior=x.loc[(x.index>=anchor-pd.Timedelta(hours=1))&(x.index<anchor)]
    prior_cross=prior[prior.high>=threshold]
    event_hour=x.loc[(x.index>=anchor)&(x.index<anchor+pd.Timedelta(hours=1))]
    event_cross=event_hour[event_hour.high>=threshold]
    onset=event_cross.index[0] if len(event_cross) else pd.NaT
    return dict(reference_close=base,threshold=threshold,
        prior_cross=(prior_cross.index[0] if len(prior_cross) else pd.NaT),
        onset=onset,prior_ok=len(prior_cross)==0)

def snapshot(x,decision,hours):
    w=x.loc[(x.index>=decision-pd.Timedelta(hours=hours))&(x.index<decision)]
    q=float(w.quote_volume.sum())
    rb=float(w.rush_buy_quote.sum()); rs=float(w.rush_sell_quote.sum())
    b=float(w.buy_quote.sum()); s=float(w.sell_quote.sum())
    return dict(observed_trade_minutes=len(w),quote_volume=q,
        rush_quote_share=(rb+rs)/q if q else np.nan,
        rush_imbalance=(rb-rs)/(rb+rs) if rb+rs else np.nan,
        buy_imbalance=(b-s)/q if q else np.nan,trades=int(w.trades.sum()),
        max_minute_quote_share=(float(w.quote_volume.max())/q if q and len(w) else np.nan),
        window_return=(float(w.close.iloc[-1]/w.close.iloc[0]-1) if len(w)>1 and w.close.iloc[0] else np.nan))

def baseline_rush_imbalance_12h(x, decision):
    # Six non-overlapping trailing-12h windows over the prior 72h.
    # Current window ends at decision; baseline windows end 12h,24h,...72h earlier.
    values=[]
    for k in range(1,7):
        t=decision-pd.Timedelta(hours=12*k)
        w=x.loc[(x.index>=t-pd.Timedelta(hours=12))&(x.index<t)]
        rb=float(w.rush_buy_quote.sum()); rs=float(w.rush_sell_quote.sum())
        values.append((rb-rs)/(rb+rs) if rb+rs else np.nan)
    vals=np.asarray([v for v in values if np.isfinite(v)],dtype=float)
    if len(vals)<4: return dict(n=len(vals),median=np.nan,mad=np.nan,z=np.nan,percentile=np.nan)
    med=float(np.median(vals)); mad=float(np.median(np.abs(vals-med)))
    current=snapshot(x,decision,12)["rush_imbalance"]
    z=((current-med)/(1.4826*mad)) if mad>0 and np.isfinite(current) else np.nan
    pct=float((np.sum(vals<current)+0.5*np.sum(vals==current))/len(vals)) if np.isfinite(current) else np.nan
    return dict(n=len(vals),median=med,mad=mad,z=z,percentile=pct)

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
        if x is None or x.empty:
            validations.append(dict(pair_id=pid,symbol=sym,valid=False,reason="symbol_missing")); continue
        em=inspect_anchor(x,et); cm=inspect_anchor(x,ct)
        if em is None or cm is None:
            validations.append(dict(pair_id=pid,symbol=sym,valid=False,reason="reference_price_missing")); continue
        event_valid=bool(em["prior_ok"] and pd.notna(em["onset"]))
        control_valid=bool(cm["prior_ok"] and pd.isna(cm["onset"]))
        offset=((em["onset"]-et).total_seconds()/60 if pd.notna(em["onset"]) else np.nan)
        control_decision=(ct+pd.Timedelta(minutes=offset) if event_valid else pd.NaT)
        reasons=[]
        if not event_valid: reasons.append("event_hour_no_first_crossing_or_prior_cross")
        if not control_valid: reasons.append("control_hour_not_negative")
        valid=bool(event_valid and control_valid)
        validations.append(dict(pair_id=pid,symbol=sym,event_label_open_utc=et,
            event_reference_close=em["reference_close"],event_threshold=em["threshold"],
            event_prior_cross_utc=em["prior_cross"],event_onset_utc=em["onset"],
            event_onset_offset_minutes=offset,event_valid=event_valid,
            control_label_open_utc=ct,control_reference_close=cm["reference_close"],
            control_threshold=cm["threshold"],control_prior_cross_utc=cm["prior_cross"],
            control_hour_cross_utc=cm["onset"],control_valid=control_valid,
            aligned_control_decision_utc=control_decision,valid=valid,
            reason="valid" if valid else ";".join(reasons)))
        if not valid: continue
        for kind,anchor in (("event",em["onset"]),("control",control_decision)):
            for lead in (0,15,30,60,180,360,720):
                decision=anchor-pd.Timedelta(minutes=lead)
                vals={}
                for h in (3,12):
                    if decision-pd.Timedelta(hours=h)<x.index.min():
                        vals={}; break
                    vals[h]=snapshot(x,decision,h)
                if not vals: continue
                accel=vals[3]["rush_quote_share"]-vals[12]["rush_quote_share"]
                baseline=baseline_rush_imbalance_12h(x,decision)
                snapshots.append(dict(pair_id=pid,symbol=sym,kind=kind,
                    decision_lead_minutes=lead,decision_time_utc=decision,
                    actual_onset_lead_minutes=((em["onset"]-decision).total_seconds()/60 if kind=="event" else np.nan),
                    burstiness_acceleration=accel,
                    rush_quote_share_3h=vals[3]["rush_quote_share"],
                    rush_quote_share_12h=vals[12]["rush_quote_share"],
                    rush_imbalance_3h=vals[3]["rush_imbalance"],
                    rush_imbalance_12h=vals[12]["rush_imbalance"],
                    baseline_rush_imbalance_12h_n=baseline["n"],
                    baseline_rush_imbalance_12h_median=baseline["median"],
                    baseline_rush_imbalance_12h_mad=baseline["mad"],
                    baseline_rush_imbalance_12h_z=baseline["z"],
                    baseline_rush_imbalance_12h_percentile=baseline["percentile"],
                    buy_imbalance_3h=vals[3]["buy_imbalance"],
                    buy_imbalance_12h=vals[12]["buy_imbalance"],
                    quote_volume_3h=vals[3]["quote_volume"],
                    quote_volume_12h=vals[12]["quote_volume"],
                    quote_volume_acceleration=(4*vals[3]["quote_volume"]/vals[12]["quote_volume"] if vals[12]["quote_volume"] else np.nan),
                    trades_3h=vals[3]["trades"],trades_12h=vals[12]["trades"],
                    trade_count_acceleration=(4*vals[3]["trades"]/vals[12]["trades"] if vals[12]["trades"] else np.nan),
                    return_3h=vals[3]["window_return"],return_12h=vals[12]["window_return"],
                    max_minute_quote_share_3h=vals[3]["max_minute_quote_share"],
                    max_minute_quote_share_12h=vals[12]["max_minute_quote_share"],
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
    diagnostic_rows=[]
    if len(s):
        for (pid,sym,lead),g in s.groupby(["pair_id","symbol","decision_lead_minutes"]):
            ev=g[g.kind=="event"]; co=g[g.kind=="control"]
            if len(ev)!=1 or len(co)!=1: continue
            ev=ev.iloc[0]; co=co.iloc[0]
            fields=["burstiness_acceleration","rush_imbalance_3h","rush_imbalance_12h",
                    "buy_imbalance_3h","buy_imbalance_12h",
                    "baseline_rush_imbalance_12h_n","baseline_rush_imbalance_12h_z",
                    "baseline_rush_imbalance_12h_percentile","quote_volume_acceleration",
                    "trade_count_acceleration","return_3h","return_12h",
                    "max_minute_quote_share_3h","max_minute_quote_share_12h"]
            row={"pair_id":pid,"symbol":sym,"decision_lead_minutes":lead}
            for field in fields:
                row[f"event_{field}"]=ev[field]
                row[f"control_{field}"]=co[field]
                row[f"paired_diff_{field}"]=ev[field]-co[field] if pd.notna(ev[field]) and pd.notna(co[field]) else np.nan
            diagnostic_rows.append(row)
    pd.DataFrame(diagnostic_rows).to_csv(a.output/"paired_diagnostics.csv",index=False)
    primary=r[r.decision_lead_minutes==0] if len(r) else r
    secondary=r[r.decision_lead_minutes==60] if len(r) else r
    summary=[
        f"candidate_pairs={len(pairs)}",f"valid_pairs={int(v.valid.sum()) if len(v) else 0}",
        f"minute_rows={len(data)}",
        f"primary_positive_pairs={(primary.paired_difference>0).sum() if len(primary) else 0}/{len(primary)}",
        f"primary_median_paired_difference={primary.paired_difference.median() if len(primary) else np.nan}",
        f"secondary_positive_pairs={(secondary.paired_difference>0).sum() if len(secondary) else 0}/{len(secondary)}",
        f"secondary_median_paired_difference={secondary.paired_difference.median() if len(secondary) else np.nan}",
        "label=PUMP-02 1h candle OPEN; reference=close of 1h candle 24 rows earlier",
        "event=first 1m high >= +20% during [label_open,label_open+1h), with no prior-hour crossing",
        "control=no prior-hour or current-hour crossing; control decision shifted by event onset offset",
        "feature=trailing_3h_rush_quote_share_minus_trailing_12h_rush_quote_share",
        "rush cluster is a same-ms/same-aggressor proxy, not verified original-order flow",
        "no threshold tuning, live alerts, or orders"]
    (a.output/"summary.txt").write_text("\n".join(summary)+"\n")
    print("\n".join(summary)); print(v.to_string(index=False)); print(r.to_string(index=False))
    print(pd.DataFrame(diagnostic_rows).to_string(index=False))

if __name__=="__main__": main()
