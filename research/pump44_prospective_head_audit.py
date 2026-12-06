#!/usr/bin/env python3
"""PUMP44: HEAD-only Binance Vision daily aggTrades scope audit. Never downloads ZIP bodies."""
import csv, json, time, urllib.request, urllib.error
from datetime import date, timedelta
from pathlib import Path

SYMBOLS = [
 "FUSDT","ZKJUSDT","MITOUSDT","ZORAUSDT",
 "ZEREBROUSDT","PIPPINUSDT","HIVEUSDT","GPSUSDT",
 "PORTALUSDT","1000PEPEUSDT","ALICEUSDT","PIXELUSDT",
 "LPTUSDT","STXUSDT","CYBERUSDT","WLDUSDT",
]
# Frozen audit anchor: prospective observation begins 2026-12-06 UTC.
START = date(2026, 12, 6)
COMPLETED_DAYS = [START - timedelta(days=n) for n in (3,2,1)]
DATES = [d.isoformat() for d in COMPLETED_DAYS] + [START.isoformat()]
BASE = "https://data.binance.vision/data/futures/um/daily/aggTrades/{s}/{s}-aggTrades-{d}.zip"
CAP = 100_000_000
OUT = Path("pump44_head_audit"); OUT.mkdir(exist_ok=True)

def request_head(url):
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent":"PUMP44-HEAD-only-audit"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.status, int(r.headers.get("Content-Length") or 0), ""
        except urllib.error.HTTPError as e:
            if e.code in (429,500,502,503,504) and attempt < 2:
                time.sleep(2 ** attempt); continue
            return e.code, 0, str(e)
        except Exception as e:
            if attempt < 2:
                time.sleep(2 ** attempt); continue
            return "ERR", 0, repr(e)
    return "ERR", 0, "retry_exhausted"

rows=[]
for symbol in SYMBOLS:
    for day in DATES:
        url=BASE.format(s=symbol,d=day)
        status,size,error=request_head(url)
        cstatus,csize,cerror=request_head(url+".CHECKSUM")
        rows.append({
            "symbol":symbol,"date_utc":day,"archive_status":status,"archive_bytes":size,
            "checksum_status":cstatus,"checksum_bytes":csize,"url":url,
            "archive_error":error,"checksum_error":cerror,
            "size_known":bool(status==200 and size>0),
            "pair_ok":bool(status==200 and size>0 and cstatus==200),
        })
        time.sleep(0.05)

with (OUT/"head_manifest.csv").open("w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
known=sum(r["archive_bytes"] for r in rows if r["archive_status"]==200 and r["archive_bytes"]>0)
unknown=[r for r in rows if not r["size_known"] or r["checksum_status"]!=200]
bad_archive=[r for r in rows if r["archive_status"]!=200 or r["archive_bytes"]<=0]
bad_checksum=[r for r in rows if r["checksum_status"]!=200]
summary={
 "audit":"PUMP44_HEAD_ONLY","anchor_start_utc":START.isoformat(),
 "completed_days":COMPLETED_DAYS and [d.isoformat() for d in COMPLETED_DAYS],
 "start_day_partial_requested":START.isoformat(),
 "symbols":SYMBOLS,"symbol_count":len(SYMBOLS),"dates":DATES,
 "expected_pairs":len(SYMBOLS)*len(DATES),"checked_pairs":len(rows),
 "archive_http_200":sum(r["archive_status"]==200 for r in rows),
 "checksum_http_200":sum(r["checksum_status"]==200 for r in rows),
 "archive_missing_or_unknown":len(bad_archive),"checksum_unavailable":len(bad_checksum),
 "known_archive_bytes":known,"known_archive_MB_decimal":round(known/1e6,3),
 "unknown_or_incomplete_pairs":len(unknown),"hard_cap_bytes":CAP,
 "zip_bodies_downloaded":0,
 "decision":("BLOCK_MISSING_OR_UNKNOWN" if unknown else
             "BLOCK_OVER_100MB_CAP" if known>CAP else "PASS_HEAD_ONLY_WITHIN_CAP"),
 "rows":rows,
}
(OUT/"summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
print(json.dumps({k:v for k,v in summary.items() if k!="rows"},indent=2))
