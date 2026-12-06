#!/usr/bin/env python3
"""PUMP37 authorized exploratory Spot 5m basis test on the HEAD-confirmed partial sample."""
import csv, hashlib, io, json, os, time, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

ANCHORS=Path("research/PUMP37_BASIS_FUTURES_ANCHORS.csv")
OUT=Path("pump37_exploratory_results")
RAW=OUT/"raw"
CAP=1_000_000  # HEAD audit was 709,130 bytes; allow only small measurement drift.
ARTIFACT_ID=15960715339
REPO="MeaAi/mea"
HEAD_AUDIT_ARTIFACT=15960446243

def request(url,method="GET",headers=None):
    h={"User-Agent":"PUMP37-authorized-exploratory"}
    if headers:h.update(headers)
    req=urllib.request.Request(url,method=method,headers=h)
    with urllib.request.urlopen(req,timeout=60) as r:
        return r.status,r.headers,r.read() if method=="GET" else b""

def spot_urls(symbol,day):
    fn=f"{symbol}-5m-{day}.zip"
    base=f"https://data.binance.vision/data/spot/daily/klines/{symbol}/5m/{fn}"
    return base,base+".CHECKSUM"

def parse_day(symbol,day,path):
    with zipfile.ZipFile(path) as z:
        z.testzip()
        n=[x for x in z.namelist() if x.lower().endswith(".csv")][0]
        rows=[]
        with z.open(n) as f:
            for r in csv.reader(io.TextIOWrapper(f,encoding="utf-8")):
                if len(r)<7:continue
                ot=int(float(r[0])); ct=int(float(r[6])); close=float(r[4])
                # Binance Spot timestamps changed to microseconds in 2025.
                if ot>10**14: ot//=1000; ct//=1000
                rows.append((ct,close))
    rows.sort()
    return rows

def close_at(rows,target_ms):
    eligible=[x for x in rows if x[0]<=target_ms]
    if not eligible:return None,None
    ct,price=eligible[-1]
    age=(target_ms-ct)/60000
    if age>10:return None,age
    return price,age

def main():
    OUT.mkdir(exist_ok=True);RAW.mkdir(exist_ok=True)
    anchors=list(csv.DictReader(ANCHORS.open(encoding="utf-8",newline="")))
    if len(anchors)!=144:raise RuntimeError("Frozen PUMP37 anchor count mismatch")
    # Download the compact HEAD audit artifact to use its exact approved 200/200 pairs.
    tok=os.environ.get("GITHUB_TOKEN")
    if not tok:raise RuntimeError("GITHUB_TOKEN missing")
    api=f"https://api.github.com/repos/{REPO}/actions/artifacts/{HEAD_AUDIT_ARTIFACT}/zip"
    status,_,body=request(api,headers={"Authorization":f"Bearer {tok}","Accept":"application/vnd.github+json"})
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        audit=list(csv.DictReader(io.TextIOWrapper(z.open("head_audit.csv"),encoding="utf-8",newline="")))
    available={}
    for r in audit:
        if r["kind"]=="zip" and r["status"]=="200" and r["bytes"]:
            key=(r["symbol"],r["day"]); available[key]=int(r["bytes"])
    # Only archive pairs explicitly HEAD-confirmed 200 are eligible.
    pairs=set()
    for r in audit:
        if r["kind"]=="checksum" and r["status"]=="200":
            pairs.add((r["symbol"],r["day"]))
    valid_pairs={k for k in available if k in pairs}
    head_total=sum(available[k] for k in valid_pairs)
    if head_total>CAP:raise RuntimeError(f"Authorized spot download cap exceeded: {head_total} bytes")
    # Build exact required day boundaries and available-case anchors.
    plan=[]
    for r in anchors:
        d=int(datetime.fromisoformat(r["decision_time_utc"]).timestamp()*1000)
        end=(d//300000)*300000-1
        start=((d-3*3600*1000)//300000)*300000-1
        ed=datetime.fromtimestamp(end/1000,timezone.utc).date().isoformat()
        sd=datetime.fromtimestamp(start/1000,timezone.utc).date().isoformat()
        needed={(r["symbol"],ed),(r["symbol"],sd)}
        plan.append((r,start,end,needed))
    chosen=[x for x in plan if all(k in valid_pairs for k in x[3])]
    ev=sum(x[0]["kind"]=="event" for x in chosen); co=sum(x[0]["kind"]=="control" for x in chosen)
    # Download and verify all approved archives; enforce HEAD byte count, checksum and CRC.
    archive_keys=sorted({k for x in chosen for k in x[3]})
    manifest=[]
    for symbol,day in archive_keys:
        zurl,curl=spot_urls(symbol,day)
        _,_,zbytes=request(zurl)
        if len(zbytes)!=available[(symbol,day)]:raise RuntimeError(f"HEAD/GET size mismatch {symbol} {day}")
        _,_,cbytes=request(curl)
        expected=cbytes.decode("utf-8").strip().split()[0].lower()
        actual=hashlib.sha256(zbytes).hexdigest()
        if expected!=actual:raise RuntimeError(f"SHA256 mismatch {symbol} {day}")
        p=RAW/f"{symbol}-5m-{day}.zip";p.write_bytes(zbytes)
        with zipfile.ZipFile(p) as z:
            bad=z.testzip()
            if bad:raise RuntimeError(f"ZIP CRC failure {p}: {bad}")
        manifest.append({"symbol":symbol,"day":day,"bytes":len(zbytes),"sha256":actual,"zip_crc":"OK"})
    cache={}
    rows=[]
    for r,start,end,needed in chosen:
        symbol=r["symbol"]
        for day in {datetime.fromtimestamp(t/1000,timezone.utc).date().isoformat() for t in (start,end)}:
            k=(symbol,day)
            if k not in cache:cache[k]=parse_day(symbol,day,RAW/f"{symbol}-5m-{day}.zip")
        sp,age1=close_at(cache[(symbol,datetime.fromtimestamp(end/1000,timezone.utc).date().isoformat())],end)
        st,age0=close_at(cache[(symbol,datetime.fromtimestamp(start/1000,timezone.utc).date().isoformat())],start)
        reason=""
        if sp is None or st is None:reason="spot_close_missing_or_stale"
        else:
            f_end=float(r["futures_close_end"]); f_start=float(r["futures_close_start"])
            b_end=(f_end/sp); b_start=(f_start/st)
            change=__import__("math").log(b_end)-__import__("math").log(b_start)
        rows.append({**r,"spot_close_end":sp,"spot_close_start":st,"spot_age_end_min":age1,"spot_age_start_min":age0,
                     "basis_change_3h":change if not reason else "","valid":not bool(reason),"reason":reason})
    valid=[r for r in rows if r["valid"]]
    # Fetch compact baseline CSV from existing PUMP35 artifact; never use its raw BTC files.
    arturl=f"https://api.github.com/repos/{REPO}/actions/artifacts/{ARTIFACT_ID}/zip"
    _,_,art=request(arturl,headers={"Authorization":f"Bearer {tok}","Accept":"application/vnd.github+json"})
    with zipfile.ZipFile(io.BytesIO(art)) as z:
        bn="analysis/valid_decisions.csv"
        baseline=list(csv.DictReader(io.TextIOWrapper(z.open(bn),encoding="utf-8",newline="")))
    base={}
    for r in baseline:
        key=(r["sample"],r["symbol"],r["kind"],r["decision_time_utc"])
        base[key]=r["pump32_dev_rule"].strip().lower()=="true"
    for r in valid:
        key=(r["sample"],r["symbol"],r["kind"],r["decision_time_utc"])
        if key not in base:raise RuntimeError(f"Baseline key missing: {key}")
        r["pump32_dev_rule"]=base[key]
        r["basis_positive"]=float(r["basis_change_3h"])>0
        r["candidate_rule"]=r["pump32_dev_rule"] and r["basis_positive"]
    # Metrics only on valid exploratory rows, with no threshold tuning.
    def metrics(sub):
        e=[r for r in sub if r["kind"]=="event"];c=[r for r in sub if r["kind"]=="control"]
        bh=sum(r["pump32_dev_rule"] for r in e);bc=sum(r["pump32_dev_rule"] for r in c)
        nh=sum(r["candidate_rule"] for r in e);nc=sum(r["candidate_rule"] for r in c)
        return {"events":len(e),"controls":len(c),"baseline_event_hits":bh,"baseline_control_alerts":bc,
                "basis_positive_events":sum(r["basis_positive"] for r in e),"basis_positive_controls":sum(r["basis_positive"] for r in c),
                "candidate_event_hits":nh,"candidate_control_alerts":nc,
                "candidate_recall":nh/len(e) if e else None,"candidate_FPR":nc/len(c) if c else None,
                "baseline_recall":bh/len(e) if e else None,"baseline_FPR":bc/len(c) if c else None}
    summary={"scope":"EXPLORATORY_AVAILABLE_CASE_ONLY","head_zip_bytes":head_total,"downloaded_zip_bytes":sum(x["bytes"] for x in manifest),
             "approved_pairs_downloaded":len(manifest),"events_available_before_price_validation":ev,
             "controls_available_before_price_validation":co,"valid_basis_rows":len(valid),
             "metrics":metrics(valid),"by_sample":{},"no_holdout":True,"no_live_trading":True}
    for sample in ["PUMP24","PUMP25","PUMP26","PUMP27"]:
        summary["by_sample"][sample]=metrics([r for r in valid if r["sample"]==sample])
    with open(OUT/"basis_rows.csv","w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
    with open(OUT/"download_manifest.json","w",encoding="utf-8") as f:json.dump(manifest,f,indent=2)
    (OUT/"summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    (OUT/"summary.txt").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2))

if __name__=="__main__":main()
