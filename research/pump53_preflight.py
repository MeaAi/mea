#!/usr/bin/env python3
"""PUMP53 HEAD-only archive audit; pre-listing daily history is optional and explicit."""
import argparse, json, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE="https://data.binance.vision/data/futures/um/daily/klines"\nMONTHLY_BASE="https://data.binance.vision/data/futures/um/monthly/klines"
DAY=86400000
def utc_day(ms):
    return datetime.fromtimestamp(ms/1000, timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0)

def head(item):
    key,url=item
    req=urllib.request.Request(url,method="HEAD",headers={"User-Agent":"PUMP53-preflight/1.1"})
    try:
        with urllib.request.urlopen(req,timeout=25) as r:
            return {"key":key,"url":url,"status":r.status,"bytes":int(r.headers.get("Content-Length","0"))}
    except urllib.error.HTTPError as e:
        return {"key":key,"url":url,"status":e.code,"bytes":0}
    except Exception as e:
        return {"key":key,"url":url,"status":type(e).__name__+":"+str(e),"bytes":0}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--manifest",default="research/PUMP32_SAMPLE_MANIFEST_2026-12-06.json")
    ap.add_argument("--output",default="pump53_preflight.json")
    ap.add_argument("--cap-bytes",type=int,default=100_000_000)
    a=ap.parse_args()
    src=json.loads(Path(a.manifest).read_text())
    anchors=[]
    for e in src["events"]:
        anchors.append((e["symbol"],e["event_ts"],"event"))
        anchors.extend((e["symbol"],t,"control") for t in e["controls"])
    files={}
    daily_by_symbol={}
    for symbol,anchor,kind in anchors:
        decision=utc_day(anchor)
        first=decision-timedelta(minutes=1080)
        last=decision+timedelta(hours=48)-timedelta(minutes=1)
        d=first
        while d<=last:
            name=f"{symbol}-1m-{d:%Y-%m-%d}.zip"
            files[f"1m/{symbol}/{name}"]=f"{BASE}/{symbol}/1m/{name}"
            d+=timedelta(days=1)
        start_month=(decision-timedelta(days=260)).replace(day=1)
        end_month=decision.replace(day=1)
        m=start_month
        while m<=end_month:
            name=f"{symbol}-1d-{m:%Y-%m}.zip"
            key=f"1d/{symbol}/{name}"
            daily_by_symbol.setdefault(symbol,set()).add(key)
            files[key]=f"{MONTHLY_BASE}/{symbol}/1d/{name}"
            m=(m.replace(day=28)+timedelta(days=4)).replace(day=1)
    with ThreadPoolExecutor(max_workers=12) as pool:
        rows=list(pool.map(head,sorted(files.items())))
    bykey={r["key"]:r for r in rows}
    optional_leading=[]; required_missing=[]
    for symbol,keys in daily_by_symbol.items():
        ordered=sorted(keys)
        first_available=None
        for key in ordered:
            r=bykey[key]
            if r["status"]==200 and r["bytes"]>0:
                first_available=key
                break
        if first_available is None:
            required_missing.extend(ordered)
            continue
        for key in ordered:
            r=bykey[key]
            if key < first_available and r["status"]==404:
                optional_leading.append(key)
            elif r["status"]!=200 or r["bytes"]<=0:
                required_missing.append(key)
    for r in rows:
        if r["key"].startswith("1m/") and (r["status"]!=200 or r["bytes"]<=0):
            required_missing.append(r["key"])
    optional_set=set(optional_leading)
    required_set=set(required_missing)
    included=[r for r in rows if r["key"] not in optional_set]
    total=sum(r["bytes"] for r in included if r["status"]==200)
    out={"protocol":"PUMP53 HEAD-only preflight v1.1",
         "anchors":len(anchors),"unique_archives_requested":len(files),
         "archives_to_download":len(included),"estimated_compressed_bytes":total,
         "cap_bytes":a.cap_bytes,"within_cap":(a.cap_bytes==0 or total<=a.cap_bytes) and not required_set,
         "prelisting_daily_archives_skipped":sorted(optional_set),
         "missing_or_unmeasured_required":sorted(required_set),
         "files":included,"market_data_downloaded_bytes":0}
    Path(a.output).write_text(json.dumps(out,indent=2))
    print(json.dumps({k:v for k,v in out.items() if k!="files"},indent=2))
    if required_set or (a.cap_bytes>0 and total>a.cap_bytes): raise SystemExit(2)
if __name__=="__main__": main()
