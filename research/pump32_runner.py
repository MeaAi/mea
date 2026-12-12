#!/usr/bin/env python3
"""PUMP32 frozen sample archive audit/download and fixed base-rule evaluation."""
import csv, hashlib, json, os, sys, time, urllib.request, urllib.error, zipfile
from datetime import datetime, timezone, date, timedelta
from pathlib import Path
from urllib.parse import quote
import subprocess
import pandas as pd
import numpy as np

ROOT=Path("pump32_results"); RAW=ROOT/"raw"; OUT=ROOT/"analysis"
PER_SYMBOL_CAP=50_000_000; GLOBAL_CAP=250_000_000
LEAD=360; THRESHOLD=0.0115

def dt(ts):
    return datetime.fromtimestamp(ts/1000,timezone.utc)
def url_for(symbol,day):
    s=quote(symbol,safe="")
    return f"https://data.binance.vision/data/futures/um/daily/aggTrades/{s}/{s}-aggTrades-{day}.zip"
def request(url,method):
    req=urllib.request.Request(url,method=method,headers={"User-Agent":"PUMP32-frozen-validation"})
    with urllib.request.urlopen(req,timeout=45) as r:
        return r.status,r.headers,(r.read() if method=="GET" else b"")

DAY_CACHE={}
def recovery18(symbol, decision_iso):
    decision_ms=int(pd.Timestamp(decision_iso).timestamp()*1000)
    start_ms=decision_ms-18*60*60*1000
    start_day=datetime.fromtimestamp(start_ms/1000,timezone.utc).date().isoformat()
    end_day=datetime.fromtimestamp(decision_ms/1000,timezone.utc).date().isoformat()
    chunks=[]
    for day in sorted({start_day,end_day}):
        key=(symbol,day)
        if key not in DAY_CACHE:
            target=RAW/f"{symbol}-{day}.zip"
            if not target.exists(): return (None,None,None,"missing_archive:"+day)
            with zipfile.ZipFile(target) as outer:
                csvname=outer.namelist()[0]
                with outer.open(csvname) as f:
                    # Binance USD-M aggTrades archive columns use "timestamp" (column 5),
                    # not "transact_time". Match the canonical parser in pump14_forward24h_analyze.py.
                    frame=pd.read_csv(f,header=0)
            if frame.shape[1] < 6:
                return (None,None,None,"aggtrades_schema_lt_6_columns")
            frame=frame.iloc[:,:7].copy()
            frame.columns=["agg_id","price","qty","first_id","last_id","timestamp","buyer_is_maker"]
            ts=pd.to_numeric(frame["timestamp"],errors="coerce")
            px=pd.to_numeric(frame["price"],errors="coerce")
            valid=ts.notna() & px.notna()
            DAY_CACHE[key]=(ts[valid].to_numpy(dtype=np.int64),px[valid].to_numpy(dtype=np.float64))
        ts,px=DAY_CACHE[key]
        mask=(ts>=start_ms)&(ts<=decision_ms)
        if mask.any(): chunks.append((ts[mask],px[mask]))
    if not chunks: return (None,None,None,"no_trades")
    t=np.concatenate([x[0] for x in chunks]); p=np.concatenate([x[1] for x in chunks])
    order=np.argsort(t); t=t[order]; p=p[order]
    first_gap=(int(t[0])-start_ms)/60000
    last_gap=(decision_ms-int(t[-1]))/60000
    if first_gap>10 or last_gap>10:
        return (None,first_gap,last_gap,"trade_gap_gt_10m")
    return (float(p[-1]/np.min(p)-1),first_gap,last_gap,"valid")

def main():
    ROOT.mkdir(exist_ok=True); RAW.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
    source_path=Path("source_artifact/pump02_event_controls.json")
    if not source_path.exists(): raise RuntimeError("Parent PUMP02 artifact JSON missing")
    source=json.load(open(source_path,encoding="utf-8"))
    if not isinstance(source.get("events"),list) or not isinstance(source.get("controls_data"),list):
        raise RuntimeError("Parent artifact schema mismatch")
    m=json.load(open("research/PUMP32_SAMPLE_MANIFEST_2026-12-06.json",encoding="utf-8"))
    if len(m.get("events",[]))!=16 or sum(len(e.get("controls",[])) for e in m["events"])!=80:
        raise RuntimeError("Frozen manifest count mismatch")
    known={(e["symbol"],e["ts"]) for e in source["events"] if e.get("h")=="24h" and e.get("th")==0.2 and e.get("watch") is True}
    control_keys={(c["symbol"],c["event_ts"],c["ts"]) for c in source["controls_data"] if c.get("h")=="24h" and c.get("th")==0.2 and c.get("watch") is True}
    for e in m["events"]:
        if (e["symbol"],e["event_ts"]) not in known: raise RuntimeError("Manifest event not in parent artifact")
        if len(set(e["controls"]))!=5: raise RuntimeError("Control duplication in manifest")
        for cts in e["controls"]:
            if (e["symbol"],e["event_ts"],cts) not in control_keys: raise RuntimeError("Manifest control not in parent artifact")
    pairs=[]; days=set(); per_symbol_days={}
    for e in m["events"]:
        ev=dt(e["event_ts"]).isoformat().replace("+00:00","Z")
        for cts in e["controls"]:
            co=dt(cts).isoformat().replace("+00:00","Z")
            pairs.append([e["symbol"],ev,co])
        for ts in [e["event_ts"]]+e["controls"]:
            d=dt(ts).date()
            for off in (-1,0,1):
                day=(d+timedelta(days=off)).isoformat()
                days.add((e["symbol"],day)); per_symbol_days.setdefault(e["symbol"],set()).add(day)
    with open(ROOT/"pairs.csv","w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["symbol","event_anchor_utc","control_anchor_utc"]); w.writerows(pairs)
    rows=[]
    for symbol,day in sorted(days):
        u=url_for(symbol,day)
        try:
            status,h,_=request(u,"HEAD"); size=int(h.get("Content-Length",""))
            rows.append([symbol,day,status,size,u,""])
        except Exception as ex: rows.append([symbol,day,"ERROR","",u,str(ex)])
    with open(ROOT/"head_audit.csv","w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["symbol","day","status","bytes","url","error"]); w.writerows(rows)
    good=[r for r in rows if r[2]==200 and isinstance(r[3],int)]
    total=sum(r[3] for r in good)
    symbol_totals={s:sum(r[3] for r in good if r[0]==s) for s in per_symbol_days}
    report=["PUMP32 HEAD archive gate","event_count=16","control_count=80",
            f"unique_archives={len(days)}",f"head_success={len(good)}/{len(days)}",
            f"compressed_total_bytes={total}",f"compressed_total_MB={total/1e6:.3f}",
            "per_symbol_bytes="+json.dumps(symbol_totals,sort_keys=True)]
    if len(good)!=len(days):
        report.append("decision=STOP_HEAD_INCOMPLETE")
    elif any(v>PER_SYMBOL_CAP for v in symbol_totals.values()):
        report.append("decision=STOP_PER_SYMBOL_50MB_CAP")
    elif total>GLOBAL_CAP:
        report.append("decision=STOP_GLOBAL_250MB_CAP")
    else:
        report.append("decision=DOWNLOAD_AND_EVALUATE")
    (ROOT/"gate_summary.txt").write_text("\n".join(report)+"\n",encoding="utf-8")
    print("\n".join(report))
    if report[-1]!="decision=DOWNLOAD_AND_EVALUATE": return
    sums=[]
    for symbol,day,status,expected,u,err in rows:
        target=RAW/f"{symbol}-{day}.zip"
        _,_,data=request(u,"GET")
        if len(data)!=expected: raise RuntimeError(f"SIZE_MISMATCH {symbol} {day}")
        target.write_bytes(data)
        with zipfile.ZipFile(target) as z:
            bad=z.testzip()
            if bad: raise RuntimeError(f"ZIP_CRC_FAILURE {target.name}")
        sums.append(hashlib.sha256(data).hexdigest()+"  "+str(target))
        time.sleep(.1)
    (ROOT/"SHA256SUMS.txt").write_text("\n".join(sums)+"\n",encoding="utf-8")
    subprocess.run([sys.executable,"research/pump14_forward24h_analyze.py","--pairs",str(ROOT/"pairs.csv"),"--archives",str(RAW),"--output",str(OUT)],check=True)
    v=pd.read_csv(OUT/"pair_validation.csv"); d=pd.read_csv(OUT/"paired_diagnostics.csv")
    if d.empty: raise RuntimeError("No diagnostic rows")
    d=d[d["decision_lead_minutes"]==LEAD].copy()
    valid=v[v["valid"].astype(str).str.lower().isin(["true","1"])].copy()
    d=d.merge(valid[["pair_id","event_onset_utc","control_label_open_utc","aligned_control_decision_utc"]],on="pair_id",how="inner")
    event_map={}
    event_windows=d.drop_duplicates(["symbol","event_onset_utc"])
    for _,r in event_windows.iterrows():
        decision=(pd.Timestamp(r["event_onset_utc"])-pd.Timedelta(minutes=LEAD)).isoformat()
        event_map[(r["symbol"],r["event_onset_utc"])]=recovery18(r["symbol"],decision)
    control_map={}
    for _,r in d[["pair_id","symbol","aligned_control_decision_utc"]].drop_duplicates("pair_id").iterrows():
        control_map[r["pair_id"]]=recovery18(r["symbol"],r["aligned_control_decision_utc"])
    d["event_recovery_18h"]=[event_map[(r["symbol"],r["event_onset_utc"])][0] for _,r in d.iterrows()]
    d["control_recovery_18h"]=[control_map[r["pair_id"]][0] for _,r in d.iterrows()]
    d["event_recovery_reason"]=[event_map[(r["symbol"],r["event_onset_utc"])][3] for _,r in d.iterrows()]
    d["control_recovery_reason"]=[control_map[r["pair_id"]][3] for _,r in d.iterrows()]
    feature_valid=d["event_recovery_18h"].notna() & d["control_recovery_18h"].notna()
    feature_missing_event=int(event_windows["symbol"].nunique()-sum(v[0] is not None for v in event_map.values()))
    feature_missing_control=int(sum(v[0] is None for v in control_map.values()))
    d.to_csv(OUT/"recovery_feature_all_pairs.csv",index=False)
    d=d[feature_valid].copy()
    d["event_base_signal"]=d["event_return_12h"]>=THRESHOLD
    d["control_base_signal"]=d["control_return_12h"]>=THRESHOLD
    d["event_relative_signal"]=d["event_base_signal"] & (d["event_return_3h"] < 0.5*d["event_return_12h"])
    d["control_relative_signal"]=d["control_base_signal"] & (d["control_return_3h"] < 0.5*d["control_return_12h"])
    d["event_recovery_signal"]=d["event_base_signal"] & (d["event_recovery_18h"]>=0.03)
    d["control_recovery_signal"]=d["control_base_signal"] & (d["control_recovery_18h"]>=0.03)
    d["event_candidate_signal"]=d["event_relative_signal"] & (d["event_recovery_18h"]>=0.03)
    d["control_candidate_signal"]=d["control_relative_signal"] & (d["control_recovery_18h"]>=0.03)
    qmap={e["symbol"]:i//4+1 for i,e in enumerate(m["events"])}
    d["coverage_quartile"]=d["symbol"].map(qmap)
    ev=d.drop_duplicates(["symbol","event_onset_utc"])
    n=len(ev); nc=len(d)
    base_hits=int(ev.event_base_signal.sum()); base_alerts=int(d.control_base_signal.sum())
    rel_hits=int(ev.event_relative_signal.sum()); rel_alerts=int(d.control_relative_signal.sum())
    rec_hits=int(ev.event_recovery_signal.sum()); rec_alerts=int(d.control_recovery_signal.sum())
    cand_hits=int(ev.event_candidate_signal.sum()); cand_alerts=int(d.control_candidate_signal.sum())
    invalid_pairs=int((~v["valid"].astype(str).str.lower().isin(["true","1"])).sum())
    summary=[f"valid_events_with_feature={n}",f"valid_controls_with_feature={nc}",
             f"invalid_label_pairs_excluded={invalid_pairs}",f"feature_missing_events={feature_missing_event}",f"feature_missing_controls={feature_missing_control}",
             f"base_event_hits={base_hits}/{n}",f"base_event_recall={(base_hits/n if n else float('nan')):.4f}",
             f"base_control_alerts={base_alerts}/{nc}",f"base_control_FPR={(base_alerts/nc if nc else float('nan')):.4f}",
             f"relative_event_hits={rel_hits}/{n}",f"relative_control_alerts={rel_alerts}/{nc}",
             f"recovery_event_hits={rec_hits}/{n}",f"recovery_control_alerts={rec_alerts}/{nc}",
             f"candidate_event_hits={cand_hits}/{n}",f"candidate_event_recall={(cand_hits/n if n else float('nan')):.4f}",
             f"candidate_control_alerts={cand_alerts}/{nc}",f"candidate_control_FPR={(cand_alerts/nc if nc else float('nan')):.4f}",
             f"candidate_matched_precision={(cand_hits/(cand_hits+cand_alerts) if cand_hits+cand_alerts else float('nan')):.4f}",
             "candidate=base AND return_3h<0.5*return_12h AND recovery_18h_from_low>=0.03",
             "matched precision is not natural-market deployment precision","no live alerts/orders"]
    for q in range(1,5):
        qe=ev[ev.coverage_quartile==q]; qc=d[d.coverage_quartile==q]
        qfpr=int(qc.control_candidate_signal.sum())/len(qc) if len(qc) else float("nan")
        summary.append(f"Q{q}: events={int(qe.event_candidate_signal.sum())}/{len(qe)}, controls={int(qc.control_candidate_signal.sum())}/{len(qc)}, FPR={qfpr:.4f}")
    (OUT/"pump32_summary.txt").write_text("\n".join(summary)+"\n",encoding="utf-8")
    ev.to_csv(OUT/"event_decisions.csv",index=False); d.to_csv(OUT/"pair_decisions.csv",index=False)
    print("\n".join(summary))
if __name__=="__main__": main()

# GitHub execution trigger: run the frozen PUMP32 combined-signal validation; no rule changes.
