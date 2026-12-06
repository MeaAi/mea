#!/usr/bin/env python3
"""Download frozen PUMP anchor bookDepth archives and run preregistered descriptive test."""
import concurrent.futures as cf, csv, datetime as dt, io, json, math, os, statistics, urllib.request, zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PREFLIGHT=Path("pump_liquidity_bookdepth_preflight.json")
MANIFEST=ROOT/"PUMP32_SAMPLE_MANIFEST_2026-12-06.json"
DATA=Path("pump_liquidity_raw")
OUT=Path("pump_liquidity_results.json")
BANDS=[-2.0,-1.0,1.0,2.0]
UA="PUMP-research/1.0"

def day(ms): return dt.datetime.fromtimestamp(ms/1000,dt.timezone.utc).date()
def parse_csv(blob):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        names=[n for n in z.namelist() if n.lower().endswith(".csv")]
        if len(names)!=1: raise ValueError(f"expected one CSV, got {names}")
        raw=z.read(names[0]).decode("utf-8-sig").splitlines()
    reader=csv.reader(raw)
    rows=list(reader)
    if not rows: raise ValueError("empty CSV")
    first=[x.strip().lower() for x in rows[0]]
    has_header=any(x in ("timestamp","percentage","depth","notional") for x in first)
    if has_header:
        ix={k:first.index(k) for k in ("timestamp","percentage","depth","notional")}
        body=rows[1:]
    else:
        ix={"timestamp":0,"percentage":1,"depth":2,"notional":3}; body=rows
    out=[]
    for r in body:
        if len(r)<=max(ix.values()): continue
        try:
            ts=r[ix["timestamp"]].strip()
            try:
                stamp=int(float(ts))
            except ValueError:
                stamp=int(dt.datetime.strptime(ts,"%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.timezone.utc).timestamp()*1000)
            out.append((stamp,float(r[ix["percentage"]]),float(r[ix["depth"]]),float(r[ix["notional"]])))
        except (ValueError,IndexError):
            continue
    return out

def main():
    pre=json.loads(PREFLIGHT.read_text()); manifest=json.loads(MANIFEST.read_text())
    jobs=pre["rows"]; DATA.mkdir(exist_ok=True)
    def get(item):
        path=DATA/f'{item["symbol"]}-{item["date"]}.zip'
        if path.exists() and path.stat().st_size==item["bytes"]: return (item,path,None)
        req=urllib.request.Request(item["url"],headers={"User-Agent":UA})
        try:
            with urllib.request.urlopen(req,timeout=90) as r: blob=r.read()
            if len(blob)!=item["bytes"]: raise ValueError(f"size mismatch {len(blob)} != {item['bytes']}")
            with zipfile.ZipFile(io.BytesIO(blob)) as z: bad=z.testzip()
            if bad: raise ValueError(f"bad ZIP member {bad}")
            path.write_bytes(blob); return (item,path,None)
        except Exception as e: return (item,None,str(e))
    with cf.ThreadPoolExecutor(max_workers=8) as ex: fetched=list(ex.map(get,jobs))
    failures=[{"symbol":i["symbol"],"date":i["date"],"error":e} for i,p,e in fetched if e]
    if failures: raise RuntimeError("archive download failures: "+json.dumps(failures[:20]))
    by_symbol={}
    total_rows=0; bad_files=[]
    for item,path,_ in fetched:
        try: rows=parse_csv(path.read_bytes())
        except Exception as e: bad_files.append({"file":str(path),"error":str(e)}); continue
        total_rows+=len(rows); by_symbol.setdefault(item["symbol"],[]).extend(rows)
    if bad_files: raise RuntimeError("CSV parse failures: "+json.dumps(bad_files[:10]))
    for s in by_symbol: by_symbol[s].sort(key=lambda x:x[0])

    anchors=[]
    for ev in manifest["events"]:
        anchors.append({"symbol":ev["symbol"],"anchor_ts":ev["event_ts"],"kind":"event"})
        anchors.extend({"symbol":ev["symbol"],"anchor_ts":t,"kind":"control"} for t in ev["controls"])
    results=[]; missing=[]
    for a in anchors:
        decision=a["anchor_ts"]-manifest["lead_minutes"]*60000
        start=decision-48*3600*1000
        allrows=[r for r in by_symbol.get(a["symbol"],[]) if start<=r[0]<=decision]
        per={}
        for band in BANDS:
            rr=[r for r in allrows if r[1]==band and r[2]>0 and r[3]>0]
            # 48h expected 5760 snapshots at ~30s cadence; tolerate small exporter gaps.
            if len(rr)<5000: per[str(band)]={"n":len(rr),"valid":False}; continue
            rr.sort(key=lambda x:x[0])
            def med(lo,hi):
                v=[x[3] for x in rr if lo<=x[0]<hi]
                return statistics.median(v) if v else None
            m_recent=med(decision-1*3600*1000,decision+1)
            m_prev=med(decision-7*3600*1000,decision-1*3600*1000)
            m_early=med(start, start+6*3600*1000)
            vals=[x[3] for x in rr]
            # The ratio is notional depth, hence approximate average price at the band.
            per[str(band)]={"n":len(rr),"valid":True,
                "recent1h_vs_prev6h":(m_recent/m_prev if m_recent and m_prev else None),
                "last1h_vs_first6h":(m_recent/m_early if m_recent and m_early else None),
                "notional_cv":(statistics.pstdev(vals)/statistics.mean(vals) if statistics.mean(vals) else None),
                "depth_last1h_vs_prev6h":None}
            # Use depth (base units) separately, not notional, for depletion.
            def dmed(lo,hi):
                v=[x[2] for x in rr if lo<=x[0]<hi]
                return statistics.median(v) if v else None
            dr,dp,de=dmed(decision-3600000,decision+1),dmed(decision-7*3600000,decision-3600000),dmed(start,start+6*3600000)
            per[str(band)]["depth_last1h_vs_prev6h"]=dr/dp if dr and dp else None
            per[str(band)]["depth_last1h_vs_first6h"]=dr/de if dr and de else None
        # cross-side ratios using paired per-band medians in final 1h
        ratios={}
        for b in [1.0,2.0]:
            ask=[r[2] for r in allrows if r[1]==b and decision-3600000<=r[0]<=decision]
            bid=[r[2] for r in allrows if r[1]==-b and decision-3600000<=r[0]<=decision]
            ratios[str(b)]=statistics.median(ask)/statistics.median(bid) if ask and bid and statistics.median(bid)>0 else None
        results.append({**a,"decision_ts":decision,"bands":per,"ask_bid_depth_ratio_last1h":ratios})
    # Rank AUC: probability event score > control, ties count half.
    def auc(vals):
        e=[v for y,v in vals if y==1 and v is not None and math.isfinite(v)]
        c=[v for y,v in vals if y==0 and v is not None and math.isfinite(v)]
        if not e or not c:return {"events":len(e),"controls":len(c),"auc":None}
        wins=sum(1 if x>z else .5 if x==z else 0 for x in e for z in c)
        return {"events":len(e),"controls":len(c),"auc":wins/(len(e)*len(c)),
                "event_median":statistics.median(e),"control_median":statistics.median(c),
                "median_ratio":statistics.median(e)/statistics.median(c) if statistics.median(c)!=0 else None}
    metrics={}
    feature_names=[]
    for b in BANDS:
        for k in ["depth_last1h_vs_prev6h","depth_last1h_vs_first6h","recent1h_vs_prev6h","last1h_vs_first6h"]:
            feature_names.append((f"band{b}:{k}",lambda r,b=str(b),k=k:r["bands"][b].get(k)))
    for b in ["1.0","2.0"]:
        feature_names.append((f"ask_bid_ratio:{b}",lambda r,b=b:r["ask_bid_depth_ratio_last1h"].get(b)))
    for name,fn in feature_names: metrics[name]=auc([(1 if r["kind"]=="event" else 0,fn(r)) for r in results])
    valid={str(b):sum(1 for r in results if r["bands"][str(b)]["valid"]) for b in BANDS}
    out={"protocol":"PUMP liquidity depth depletion descriptive holdout; no threshold tuning",
         "manifest":"PUMP32_SAMPLE_MANIFEST_2026-12-06.json","anchors":len(results),
         "events":sum(r["kind"]=="event" for r in results),"controls":sum(r["kind"]=="control" for r in results),
         "archives_expected":len(jobs),"archives_downloaded":len(fetched)-len(failures),
         "compressed_bytes":sum(p.stat().st_size for _,p,_ in fetched if p),
         "csv_rows":total_rows,"valid_anchor_counts_by_band":valid,
         "features":metrics,"anchor_results":results,
         "limitations":["30s cumulative bands; no per-order cancellation identity","event/control sample remains frozen; no threshold optimization"]}
    OUT.write_text(json.dumps(out,indent=2))
    print(json.dumps({k:v for k,v in out.items() if k!="anchor_results"},indent=2))
if __name__=="__main__": main()
