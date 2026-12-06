#!/usr/bin/env python3
"""PUMP37 HEAD-only spot archive coverage/size audit. Never downloads ZIP bodies."""
import csv, urllib.request, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone, timedelta
from pathlib import Path

ANCHORS="research/PUMP37_BASIS_FUTURES_ANCHORS.csv"
OUT=Path("pump37_spot_head_results")
CAP=25_000_000
WORKERS=8

def urls(symbol,day):
    name=f"{symbol}-5m-{day}.zip"
    base=f"https://data.binance.vision/data/spot/daily/klines/{symbol}/5m/{name}"
    return base,base+".CHECKSUM"

def head(url):
    req=urllib.request.Request(url,method="HEAD",headers={"User-Agent":"PUMP37-spot-basis-head-audit"})
    try:
        with urllib.request.urlopen(req,timeout=35) as r:
            return r.status,int(r.headers.get("Content-Length","0")),r.headers.get("Last-Modified",""),""
    except Exception as ex:
        code=getattr(ex,"code","ERROR")
        return code,None,"",str(ex)

def main():
    OUT.mkdir(exist_ok=True)
    with open(ANCHORS,encoding="utf-8",newline="") as f: rows=list(csv.DictReader(f))
    if len(rows)!=144 or sum(r["kind"]=="event" for r in rows)!=24 or sum(r["kind"]=="control" for r in rows)!=120:
        raise RuntimeError("PUMP37 frozen anchor count mismatch")
    tasks={}
    anchor_days=[]
    for r in rows:
        decision=int(datetime.fromisoformat(r["decision_time_utc"]).timestamp()*1000)
        t_end=(decision//300000)*300000-1
        t_start=((decision-3*60*60*1000)//300000)*300000-1
        de=datetime.fromtimestamp(t_end/1000,timezone.utc).date().isoformat()
        ds=datetime.fromtimestamp(t_start/1000,timezone.utc).date().isoformat()
        needed={(r["symbol"],de),(r["symbol"],ds)}
        anchor_days.append((r,needed))
        for symbol,day in needed:
            z,c=urls(symbol,day)
            tasks[(symbol,day,"zip")]=z
            tasks[(symbol,day,"checksum")]=c
    results={}
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futs={pool.submit(head,url):key for key,url in tasks.items()}
        for fut in as_completed(futs):results[futs[fut]]=fut.result()
    audit=[]
    zip_ok=set(); check_ok=set(); total=0
    for key,url in sorted(tasks.items()):
        status,size,lastmod,error=results[key]
        symbol,day,kind=key
        audit.append({"symbol":symbol,"day":day,"kind":kind,"status":status,"bytes":size,"last_modified":lastmod,"url":url,"error":error})
        if kind=="zip" and status==200 and size is not None:
            zip_ok.add((symbol,day));total+=size
        if kind=="checksum" and status==200:
            check_ok.add((symbol,day))
    with open(OUT/"head_audit.csv","w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(audit[0].keys()));w.writeheader();w.writerows(audit)
    valid_events=valid_controls=0
    for r,needed in anchor_days:
        ok=all(x in zip_ok and x in check_ok for x in needed)
        if ok and r["kind"]=="event":valid_events+=1
        if ok and r["kind"]=="control":valid_controls+=1
    summary=[f"anchors={len(rows)}",f"event_anchors_available={valid_events}/24",
             f"control_anchors_available={valid_controls}/120",f"unique_symbol_day_archives={len(zip_ok)}",
             f"zip_head_success={len(zip_ok)}/{len(set((s,d) for s,d,k in tasks))}",
             f"checksum_head_success={len(check_ok)}/{len(set((s,d) for s,d,k in tasks))}",
             f"compressed_zip_bytes={total}",f"compressed_zip_MB={total/1e6:.3f}",
             f"spot_timestamps_expected=UTC_microseconds_for_2025_plus; normalize_to_ms_before_join",
             "zip_body_downloaded=0"]
    if valid_events<20 or valid_controls<100:summary.append("decision=STOP_INSUFFICIENT_SPOT_COVERAGE")
    elif len(zip_ok)!=len(set((s,d) for s,d,k in tasks)) or len(check_ok)!=len(set((s,d) for s,d,k in tasks)):
        summary.append("decision=STOP_INCOMPLETE_ARCHIVE_OR_CHECKSUM")
    elif total>CAP:summary.append("decision=STOP_25MB_CAP")
    else:summary.append("decision=READY_FOR_USER_APPROVAL_BEFORE_DOWNLOAD")
    (OUT/"summary.txt").write_text("\n".join(summary)+"\n",encoding="utf-8")
    print("\n".join(summary))

if __name__=="__main__":main()
