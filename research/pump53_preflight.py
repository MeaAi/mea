#!/usr/bin/env python3
"""PUMP53 preflight: HEAD-only Binance Vision size/access audit. Never downloads market data."""
import argparse, json, math, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path

BASE="https://data.binance.vision/data/futures/um/daily/klines"
DAY=86400000
CAP=100_000_000

def utc_day(ms):
    return datetime.fromtimestamp(ms/1000, timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--manifest",default="research/PUMP32_SAMPLE_MANIFEST_2026-12-06.json")
    ap.add_argument("--output",default="pump53_preflight.json")
    ap.add_argument("--cap-bytes",type=int,default=CAP)
    a=ap.parse_args()
    src=json.loads(Path(a.manifest).read_text())
    anchors=[]
    for e in src["events"]:
        anchors.append((e["symbol"],e["event_ts"],"event"))
        anchors.extend((e["symbol"],t,"control") for t in e["controls"])
    files={}
    for symbol,anchor,kind in anchors:
        decision=utc_day(anchor)
        # Exact PUMP32 needs 1,080 completed minutes ending at decision.
        first=decision-timedelta(minutes=1080)
        last=decision+timedelta(hours=48)-timedelta(minutes=1)
        d=first
        while d<=last:
            name=f"{symbol}-1m-{d:%Y-%m-%d}.zip"
            files[f"1m/{symbol}/{name}"]=f"{BASE}/{symbol}/1m/{name}"
            d+=timedelta(days=1)
        # 250 completed daily bars before decision for EMA200 warm-up.
        start_month=(decision-timedelta(days=260)).replace(day=1)
        end_month=decision.replace(day=1)
        m=start_month
        while m<=end_month:
            name=f"{symbol}-1d-{m:%Y-%m}.zip"
            files[f"1d/{symbol}/{name}"]=f"{BASE}/{symbol}/1d/{name}"
            m=(m.replace(day=28)+timedelta(days=4)).replace(day=1)
    rows=[]; total=0; missing=[]
    for key,url in sorted(files.items()):
        req=urllib.request.Request(url,method="HEAD",headers={"User-Agent":"PUMP53-preflight/1.0"})
        try:
            with urllib.request.urlopen(req,timeout=20) as r:
                size=int(r.headers.get("Content-Length","0"))
                status=r.status
        except urllib.error.HTTPError as e:
            size=0; status=e.code
        except Exception as e:
            size=0; status=type(e).__name__+":"+str(e)
        rows.append({"key":key,"url":url,"status":status,"bytes":size})
        if not isinstance(status,int) or status!=200 or size<=0: missing.append(key)
        total+=size
    out={"protocol":"PUMP53 HEAD-only preflight","anchors":len(anchors),"unique_archives":len(files),
         "estimated_compressed_bytes":total,"cap_bytes":a.cap_bytes,
         "within_cap":total<=a.cap_bytes and not missing,"missing_or_unmeasured":missing,
         "files":rows,"market_data_downloaded_bytes":0}
    Path(a.output).write_text(json.dumps(out,indent=2))
    print(json.dumps({k:v for k,v in out.items() if k!="files"},indent=2))
    if missing or (a.cap_bytes > 0 and total>a.cap_bytes): raise SystemExit(2)
if __name__=="__main__": main()
