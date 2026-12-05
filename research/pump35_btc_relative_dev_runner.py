#!/usr/bin/env python3
"""PUMP35 development-only BTC-relative return test on frozen PUMP24-PUMP27 anchors."""
import csv, hashlib, time, urllib.request, zipfile, json
from datetime import datetime, timezone, timedelta
from pathlib import Path
import pandas as pd
import numpy as np

ROOT=Path("pump35_results"); RAW=ROOT/"raw"; OUT=ROOT/"analysis"
CAP=50_000_000
BASE_THRESHOLD=0.0115

def head_or_get(url,method):
    req=urllib.request.Request(url,method=method,headers={"User-Agent":"PUMP35-BTC-relative-development"})
    with urllib.request.urlopen(req,timeout=45) as r:
        return r.status,r.headers,(r.read() if method=="GET" else b"")

def archive_url(day):
    name=f"BTCUSDT-5m-{day}.zip"
    return f"https://data.binance.vision/data/futures/um/daily/klines/BTCUSDT/5m/{name}"

def main():
    ROOT.mkdir(exist_ok=True); RAW.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
    anchors=pd.read_csv("research/PUMP35_BTC_RELATIVE_DEV_ANCHORS.csv")
    if len(anchors)!=144 or int((anchors.kind=="event").sum())!=24 or int((anchors.kind=="control").sum())!=120:
        raise RuntimeError("Frozen development anchor count mismatch")
    if anchors.decision_time_utc.isna().any() or anchors[["return_3h","return_12h","recovery_18h"]].isna().any().any():
        raise RuntimeError("Missing frozen altcoin feature value")
    days=set()
    for value in anchors.decision_time_utc:
        t=pd.Timestamp(value).to_pydatetime().astimezone(timezone.utc)
        days.add((t.date()-timedelta(days=1)).isoformat())
        days.add(t.date().isoformat())
    audit=[]
    for day in sorted(days):
        url=archive_url(day)
        try:
            status,h,_=head_or_get(url,"HEAD")
            size=int(h.get("Content-Length",""))
            audit.append({"day":day,"status":status,"bytes":size,"url":url,"error":""})
        except Exception as ex:
            audit.append({"day":day,"status":"ERROR","bytes":None,"url":url,"error":str(ex)})
    pd.DataFrame(audit).to_csv(ROOT/"head_audit.csv",index=False)
    good=[x for x in audit if x["status"]==200 and x["bytes"] is not None]
    total=sum(x["bytes"] for x in good)
    summary=[f"unique_days={len(days)}",f"head_success={len(good)}/{len(days)}",
             f"compressed_total_bytes={total}",f"compressed_total_MB={total/1e6:.3f}"]
    if len(good)!=len(days):
        summary.append("decision=STOP_HEAD_INCOMPLETE")
    elif total>CAP:
        summary.append("decision=STOP_50MB_CAP")
    else:
        summary.append("decision=DOWNLOAD_AND_EVALUATE")
    (ROOT/"gate_summary.txt").write_text("\n".join(summary)+"\n",encoding="utf-8")
    print("\n".join(summary))
    if summary[-1]!="decision=DOWNLOAD_AND_EVALUATE": return
    checks=[]
    for item in audit:
        url=item["url"]; day=item["day"]; expected=item["bytes"]
        _,_,body=head_or_get(url,"GET")
        if len(body)!=expected: raise RuntimeError(f"SIZE_MISMATCH {day}")
        path=RAW/f"BTCUSDT-5m-{day}.zip"; path.write_bytes(body)
        with zipfile.ZipFile(path) as z:
            bad=z.testzip()
            if bad: raise RuntimeError(f"ZIP_CRC_FAILURE {day}")
        checks.append(hashlib.sha256(body).hexdigest()+"  "+str(path))
        time.sleep(.05)
    (ROOT/"SHA256SUMS.txt").write_text("\n".join(checks)+"\n",encoding="utf-8")
    frames=[]
    for path in sorted(RAW.glob("*.zip")):
        with zipfile.ZipFile(path) as z:
            name=z.namelist()[0]
            with z.open(name) as f:
                frame=pd.read_csv(f,header=None,usecols=[0,4,6],names=["open_time","close","close_time"])
        frame["open_time"]=pd.to_numeric(frame["open_time"],errors="coerce")
        frame["close_time"]=pd.to_numeric(frame["close_time"],errors="coerce")
        frame["close"]=pd.to_numeric(frame["close"],errors="coerce")
        frames.append(frame.dropna())
    candles=pd.concat(frames,ignore_index=True).drop_duplicates("close_time").sort_values("close_time")
    cts=candles.close_time.to_numpy(dtype=np.int64); closes=candles.close.to_numpy(dtype=np.float64)
    btc=[]; missing=[]
    for _,r in anchors.iterrows():
        t=int(pd.Timestamp(r.decision_time_utc).timestamp()*1000)
        i=np.searchsorted(cts,t,side="right")-1
        j=np.searchsorted(cts,t-12*60*60*1000,side="right")-1
        if i<0 or j<0:
            btc.append(np.nan); missing.append("no_prior_close"); continue
        end_gap=(t-cts[i])/60000
        start_gap=(t-12*60*60*1000-cts[j])/60000
        if end_gap>10 or start_gap>10:
            btc.append(np.nan); missing.append(f"stale_close:end={end_gap:.1f}m,start={start_gap:.1f}m"); continue
        btc.append(closes[i]/closes[j]-1); missing.append("")
    anchors["btc_return_12h"]=btc
    anchors["excess_return_12h"]=anchors["return_12h"]-anchors["btc_return_12h"]
    anchors["feature_reason"]=missing
    anchors["base"]=anchors.return_12h>=BASE_THRESHOLD
    anchors["relative"]=anchors.return_3h<0.5*anchors.return_12h
    anchors["recovery"]=anchors.recovery_18h>=0.03
    anchors["pump32_dev_rule"]=anchors.base & anchors.relative & anchors.recovery
    base_full_hits=int(anchors.loc[anchors.kind=="event","pump32_dev_rule"].sum())
    base_full_alerts=int(anchors.loc[anchors.kind=="control","pump32_dev_rule"].sum())
    if base_full_hits!=15 or base_full_alerts!=20:
        raise RuntimeError(f"PUMP32 development baseline QA mismatch: {base_full_hits}/24 events, {base_full_alerts}/120 controls")
    valid=anchors[anchors.btc_return_12h.notna()].copy()
    valid["btc_excess_positive"]=valid.excess_return_12h>0
    valid["new_rule"]=valid.pump32_dev_rule & valid.btc_excess_positive
    ev=valid[valid.kind=="event"]; co=valid[valid.kind=="control"]
    def count(mask,df): return int(mask.loc[df.index].sum())
    base_hits=count(valid.pump32_dev_rule,ev); base_alerts=count(valid.pump32_dev_rule,co)
    new_hits=count(valid.new_rule,ev); new_alerts=count(valid.new_rule,co)
    summary=[f"valid_events={len(ev)}/24",f"valid_controls={len(co)}/120",
             f"full_sample_pump32_baseline={base_full_hits}/24_events,{base_full_alerts}/120_controls",
             f"missing_btc_features={int(anchors.btc_return_12h.isna().sum())}",
             f"pump32_dev_event_hits={base_hits}/{len(ev)}",
             f"pump32_dev_event_recall={(base_hits/len(ev) if len(ev) else float('nan')):.4f}",
             f"pump32_dev_control_alerts={base_alerts}/{len(co)}",
             f"pump32_dev_control_FPR={(base_alerts/len(co) if len(co) else float('nan')):.4f}",
             f"new_rule_event_hits={new_hits}/{len(ev)}",
             f"new_rule_event_recall={(new_hits/len(ev) if len(ev) else float('nan')):.4f}",
             f"new_rule_control_alerts={new_alerts}/{len(co)}",
             f"new_rule_control_FPR={(new_alerts/len(co) if len(co) else float('nan')):.4f}",
             f"new_rule_matched_precision={(new_hits/(new_hits+new_alerts) if new_hits+new_alerts else float('nan')):.4f}",
             f"median_btc_return_events={ev.btc_return_12h.median():.6f}",
             f"median_btc_return_controls={co.btc_return_12h.median():.6f}",
             f"median_excess_events={ev.excess_return_12h.median():.6f}",
             f"median_excess_controls={co.excess_return_12h.median():.6f}",
             "new_rule=PUMP32_dev_rule AND (alt_return_12h - BTCUSDT_5m_return_12h > 0)",
             "PUMP24-PUMP27 is development-only; no independent approval"]
    for sample in ["PUMP24","PUMP25","PUMP26","PUMP27"]:
        se=valid[(valid["sample"]==sample)&(valid.kind=="event")]
        sc=valid[(valid["sample"]==sample)&(valid.kind=="control")]
        eh=int(se.new_rule.sum()); ca=int(sc.new_rule.sum())
        summary.append(f"{sample}: events={eh}/{len(se)}, controls={ca}/{len(sc)}, FPR={(ca/len(sc) if len(sc) else float('nan')):.4f}")
    (OUT/"pump35_summary.txt").write_text("\n".join(summary)+"\n",encoding="utf-8")
    anchors.to_csv(OUT/"anchors_with_btc.csv",index=False)
    valid.to_csv(OUT/"valid_decisions.csv",index=False)
    print("\n".join(summary))
    if len(ev)<20 or len(co)<100:
        print("decision=INCONCLUSIVE_FEATURE_COVERAGE")
    elif new_hits/len(ev)>=0.60 and new_alerts/len(co)<=0.20 and ((base_alerts-new_alerts)>=2 and (base_hits-new_hits)<=1 or (new_hits-base_hits)>=2 and (new_alerts-base_alerts)<=2):
        print("decision=DEVELOPMENT_GATE_PASS_POTENTIAL_PUMP35")
    else:
        print("decision=REJECT_NO_PUMP35")

if __name__=="__main__":
    main()
