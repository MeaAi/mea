#!/usr/bin/env python3
"""PUMP42B: separate 7-day H4 aggTrades HEAD-only size audit; no ZIP bodies downloaded."""
import csv, urllib.request, urllib.error, time
from pathlib import Path
import pandas as pd

ANCHORS="research/PUMP35_BTC_RELATIVE_DEV_ANCHORS.csv"
OUT=Path("pump42b_results"); OUT.mkdir(exist_ok=True)
BASE="https://data.binance.vision/data/futures/um/daily/aggTrades/{s}/{s}-aggTrades-{d}.zip"
CAP=100_000_000
DAYS=7

def head(url):
    req=urllib.request.Request(url,method="HEAD",headers={"User-Agent":"PUMP42B-H4-7day-size-audit"})
    for k in range(3):
        try:
            with urllib.request.urlopen(req,timeout=20) as r:
                return r.status,int(r.headers.get("Content-Length","0") or 0),""
        except urllib.error.HTTPError as e:
            if e.code in (429,500,502,503,504) and k<2: time.sleep(2**k); continue
            return e.code,0,str(e)
        except Exception as e:
            if k<2: time.sleep(2**k); continue
            return "ERR",0,str(e)
    return "ERR",0,"retry_exhausted"

a=pd.read_csv(ANCHORS)
a["pump32"]=(a.return_12h>=.0115)&(a.return_3h<.5*a.return_12h)&(a.recovery_18h>=.03)
c=a[a.pump32].copy()
if len(c)!=35 or int((c.kind=="event").sum())!=15 or int((c.kind=="control").sum())!=20:
    raise SystemExit(f"Frozen PUMP32 candidate mismatch: {len(c)} rows")
tasks=set()
for r in c.itertuples():
    t=pd.Timestamp(r.decision_time_utc)
    for n in range(0,DAYS+1):
        d=(t.normalize()-pd.Timedelta(days=n)).strftime("%Y-%m-%d")
        tasks.add((r.symbol,d))
rows=[]
for i,(s,d) in enumerate(sorted(tasks),1):
    url=BASE.format(s=s,d=d); status,size,error=head(url)
    rows.append({"symbol":s,"date":d,"status":status,"bytes":size,"url":url,"error":error})
    if i%25==0: print(f"HEAD checked {i}/{len(tasks)}")
with open(OUT/"head_manifest.csv","w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
known=sum(x["bytes"] for x in rows if x["status"]==200)
bad=[x for x in rows if x["status"]!=200 or not x["bytes"]]
summary=[f"lookback_days={DAYS}",
 f"candidate_anchors={len(c)} events={int((c.kind=='event').sum())} controls={int((c.kind=='control').sum())}",
 f"unique_symbol_day_archives={len(rows)}",f"head_200={len(rows)-len(bad)}/{len(rows)}",
 f"known_compressed_bytes={known}",f"known_compressed_MB={known/1e6:.3f}",
 f"missing_or_unavailable={len(bad)}",f"download_cap_bytes={CAP}"]
if bad: summary.append("decision=BLOCK_INCOMPLETE_ARCHIVE_COVERAGE")
elif known>CAP: summary.append("decision=BLOCK_OVER_100MB_CAP")
else: summary.append("decision=DOWNLOAD_WITHIN_CAP")
(OUT/"summary.txt").write_text("\n".join(summary)+"\n")
print("\n".join(summary))
