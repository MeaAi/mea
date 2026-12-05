#!/usr/bin/env python3
"""PUMP36 development-only market-basket excess-return test on PUMP24-PUMP27 anchors."""
import csv, hashlib, time, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone, timedelta
from pathlib import Path
import pandas as pd
import numpy as np

ROOT=Path("pump36_results"); RAW=ROOT/"raw"; OUT=ROOT/"analysis"
BTC_SOURCE=Path("source_btc/raw")
ASSETS=["BTCUSDT","ETHUSDT","BNBUSDT","SOLUSDT","XRPUSDT","DOGEUSDT"]
NEW_ASSETS=ASSETS[1:]
NEW_CAP=25_000_000
BASE_THRESHOLD=0.0115
MAX_WORKERS=6

def url_for(symbol,day):
    return f"https://data.binance.vision/data/futures/um/daily/klines/{symbol}/5m/{symbol}-5m-{day}.zip"

def request(url,method):
    req=urllib.request.Request(url,method=method,headers={"User-Agent":"PUMP36-market-basket-development"})
    with urllib.request.urlopen(req,timeout=45) as r:
        return r.status,r.headers,(r.read() if method=="GET" else b"")

def safe_request(symbol,day,method):
    url=url_for(symbol,day)
    last=None
    for attempt in range(3):
        try:
            status,headers,body=request(url,method)
            return {"symbol":symbol,"day":day,"status":status,"bytes":int(headers.get("Content-Length","")) if headers.get("Content-Length") else None,"url":url,"body":body,"error":""}
        except Exception as ex:
            last=str(ex); time.sleep(.5*(attempt+1))
    return {"symbol":symbol,"day":day,"status":"ERROR","bytes":None,"url":url,"body":b"","error":last or "request_failed"}

def load_klines(paths):
    frames=[]
    for path in paths:
        with zipfile.ZipFile(path) as z:
            name=z.namelist()[0]
            with z.open(name) as f:
                frame=pd.read_csv(f,header=None,usecols=[0,4,6],names=["open_time","close","close_time"])
        frame["close_time"]=pd.to_numeric(frame["close_time"],errors="coerce")
        frame["close"]=pd.to_numeric(frame["close"],errors="coerce")
        frames.append(frame.dropna(subset=["close_time","close"]))
    x=pd.concat(frames,ignore_index=True).drop_duplicates("close_time").sort_values("close_time")
    return x.close_time.to_numpy(dtype=np.int64),x.close.to_numpy(dtype=np.float64)

def return12(cts,closes,decision_ms):
    i=np.searchsorted(cts,decision_ms,side="right")-1
    j=np.searchsorted(cts,decision_ms-12*60*60*1000,side="right")-1
    if i<0 or j<0:return np.nan,"no_prior_close"
    end_gap=(decision_ms-cts[i])/60000
    start_gap=(decision_ms-12*60*60*1000-cts[j])/60000
    if end_gap>10 or start_gap>10:return np.nan,f"stale_close:{end_gap:.1f}/{start_gap:.1f}m"
    return closes[i]/closes[j]-1,""

def auc_score(df,feature):
    if df.kind.nunique()!=2:return float("nan")
    y=(df.kind=="event").astype(int).to_numpy()
    x=df[feature].to_numpy(dtype=float)
    ranks=pd.Series(x).rank(method="average").to_numpy()
    n1=int(y.sum()); n0=len(y)-n1
    if not n1 or not n0:return float("nan")
    return float((ranks[y==1].sum()-n1*(n1+1)/2)/(n1*n0))

def main():
    ROOT.mkdir(exist_ok=True); RAW.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
    anchors=pd.read_csv("research/PUMP35_BTC_RELATIVE_DEV_ANCHORS.csv")
    if len(anchors)!=144 or int((anchors.kind=="event").sum())!=24 or int((anchors.kind=="control").sum())!=120:
        raise RuntimeError("Frozen PUMP24-PUMP27 anchor count mismatch")
    if not BTC_SOURCE.exists() or len(list(BTC_SOURCE.glob("BTCUSDT-5m-*.zip")))<140:
        raise RuntimeError("Reusable PUMP35 BTC artifact missing/incomplete")
    days=set()
    for value in anchors.decision_time_utc:
        t=pd.Timestamp(value).to_pydatetime().astimezone(timezone.utc)
        days.add((t.date()-timedelta(days=1)).isoformat()); days.add(t.date().isoformat())
    tasks=[(s,d) for s in NEW_ASSETS for d in sorted(days)]
    results=[]
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futs=[pool.submit(safe_request,s,d,"HEAD") for s,d in tasks]
        for fut in as_completed(futs): results.append(fut.result())
    results.sort(key=lambda x:(x["symbol"],x["day"]))
    pd.DataFrame([{k:v for k,v in x.items() if k!="body"} for x in results]).to_csv(ROOT/"head_audit.csv",index=False)
    good=[x for x in results if x["status"]==200 and x["bytes"] is not None]
    total=sum(x["bytes"] for x in good)
    summary=[f"assets={','.join(ASSETS)}",f"new_assets={len(NEW_ASSETS)}",f"unique_days_per_asset={len(days)}",
             f"head_success={len(good)}/{len(tasks)}",f"new_compressed_bytes={total}",f"new_compressed_MB={total/1e6:.3f}"]
    if len(good)!=len(tasks):summary.append("decision=STOP_HEAD_INCOMPLETE")
    elif total>NEW_CAP:summary.append("decision=STOP_25MB_CAP")
    else:summary.append("decision=DOWNLOAD_AND_EVALUATE")
    (ROOT/"gate_summary.txt").write_text("\n".join(summary)+"\n",encoding="utf-8"); print("\n".join(summary))
    if summary[-1]!="decision=DOWNLOAD_AND_EVALUATE":return
    def download_one(item):
        r=safe_request(item["symbol"],item["day"],"GET")
        if r["status"]!=200 or len(r["body"])!=item["bytes"]:
            raise RuntimeError(f"DOWNLOAD_SIZE_OR_HTTP_FAILURE {item['symbol']} {item['day']} {r['status']} {len(r['body'])}/{item['bytes']}")
        path=RAW/f'{item["symbol"]}-5m-{item["day"]}.zip';path.write_bytes(r["body"])
        with zipfile.ZipFile(path) as z:
            bad=z.testzip()
            if bad:raise RuntimeError(f"ZIP_CRC_FAILURE {path.name}")
        return hashlib.sha256(r["body"]).hexdigest()+"  "+str(path)
    checks=[]
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futs=[pool.submit(download_one,x) for x in good]
        for fut in as_completed(futs):checks.append(fut.result())
    (ROOT/"SHA256SUMS.txt").write_text("\n".join(sorted(checks))+"\n",encoding="utf-8")
    prices={}
    for asset in ASSETS:
        paths=sorted(BTC_SOURCE.glob("BTCUSDT-5m-*.zip")) if asset=="BTCUSDT" else sorted(RAW.glob(f"{asset}-5m-*.zip"))
        if len(paths)<len(days):raise RuntimeError(f"Missing daily archives for {asset}: {len(paths)}/{len(days)}")
        prices[asset]=load_klines(paths)
    market_returns=[]; reasons=[]
    for _,r in anchors.iterrows():
        t=int(pd.Timestamp(r.decision_time_utc).timestamp()*1000)
        vals=[]; why=[]
        for asset in ASSETS:
            ret,reason=return12(*prices[asset],t)
            vals.append(ret)
            if reason:why.append(asset+":"+reason)
        if any(pd.isna(v) for v in vals):
            market_returns.append(np.nan); reasons.append(";".join(why) or "missing_asset_return")
        else:
            market_returns.append(float(np.median(vals))); reasons.append("")
    anchors["market_median_return_12h"]=market_returns
    anchors["excess_market_12h"]=anchors.return_12h-anchors.market_median_return_12h
    anchors["feature_reason"]=reasons
    valid=anchors[anchors.market_median_return_12h.notna()].copy()
    valid["base"]=valid.return_12h>=BASE_THRESHOLD
    valid["relative"]=valid.return_3h<0.5*valid.return_12h
    valid["recovery"]=valid.recovery_18h>=0.03
    valid["pump32_dev_rule"]=valid.base&valid.relative&valid.recovery
    full_hits=int(anchors.loc[anchors.kind=="event","pump32_dev_rule"].sum()) if "pump32_dev_rule" in anchors else int(((anchors.return_12h>=BASE_THRESHOLD)&(anchors.return_3h<0.5*anchors.return_12h)&(anchors.recovery_18h>=.03)&(anchors.kind=="event")).sum())
    full_alerts=int(((anchors.return_12h>=BASE_THRESHOLD)&(anchors.return_3h<0.5*anchors.return_12h)&(anchors.recovery_18h>=.03)&(anchors.kind=="control")).sum())
    if full_hits!=15 or full_alerts!=20:raise RuntimeError(f"PUMP32 baseline mismatch {full_hits}/24 {full_alerts}/120")
    valid["btc_excess_positive"]=valid.return_12h-valid.btc_return_12h if "btc_return_12h" in valid else np.nan
    valid["new_rule"]=valid.pump32_dev_rule&(valid.excess_market_12h>0)
    ev=valid[valid.kind=="event"];co=valid[valid.kind=="control"]
    base_hits=int(ev.pump32_dev_rule.sum());base_alerts=int(co.pump32_dev_rule.sum())
    new_hits=int(ev.new_rule.sum());new_alerts=int(co.new_rule.sum())
    summary += [f"valid_events={len(ev)}/24",f"valid_controls={len(co)}/120",f"missing_market_features={int(anchors.market_median_return_12h.isna().sum())}",
                f"pump32_baseline={base_hits}/24_events,{base_alerts}/120_controls",
                f"new_rule_event_hits={new_hits}/{len(ev)}",f"new_rule_recall={(new_hits/len(ev) if len(ev) else float('nan')):.4f}",
                f"new_rule_control_alerts={new_alerts}/{len(co)}",f"new_rule_FPR={(new_alerts/len(co) if len(co) else float('nan')):.4f}",
                f"new_rule_matched_precision={(new_hits/(new_hits+new_alerts) if new_hits+new_alerts else float('nan')):.4f}",
                f"excess_market_AUC_all={auc_score(valid,'excess_market_12h'):.4f}",
                f"excess_market_AUC_within_PUMP32={auc_score(valid[valid.pump32_dev_rule],'excess_market_12h'):.4f}",
                f"median_excess_events={ev.excess_market_12h.median():.6f}",f"median_excess_controls={co.excess_market_12h.median():.6f}",
                "new_rule=PUMP32_dev_rule AND (alt_return_12h - median(BTC,ETH,BNB,SOL,XRP,DOGE 12h returns) > 0)"]
    for sample in ["PUMP24","PUMP25","PUMP26","PUMP27"]:
        se=valid[(valid["sample"]==sample)&(valid["kind"]=="event")]
        sc=valid[(valid["sample"]==sample)&(valid["kind"]=="control")]
        summary.append(f"{sample}: events={int(se.new_rule.sum())}/{len(se)}, controls={int(sc.new_rule.sum())}/{len(sc)}, FPR={(int(sc.new_rule.sum())/len(sc) if len(sc) else float('nan')):.4f}")
    (OUT/"pump36_summary.txt").write_text("\n".join(summary)+"\n",encoding="utf-8")
    anchors.to_csv(OUT/"anchors_with_market_basket.csv",index=False);valid.to_csv(OUT/"valid_decisions.csv",index=False)
    print("\n".join(summary))
    if len(ev)<20 or len(co)<100:print("decision=INCONCLUSIVE_FEATURE_COVERAGE")
    elif new_hits/len(ev)>=.60 and new_alerts/len(co)<=.20 and ((base_alerts-new_alerts)>=2 and (base_hits-new_hits)<=1 or (new_hits-base_hits)>=2 and (new_alerts-base_alerts)<=2):
        print("decision=DEVELOPMENT_GATE_PASS_POTENTIAL_PUMP37")
    else:print("decision=REJECT_NO_PUMP37")

if __name__=="__main__":
    main()
