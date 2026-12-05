#!/usr/bin/env python3
"""HEAD-only Binance USD-M Futures aggTrades archive size audit. Does not download ZIP bodies."""
import argparse, csv, time, urllib.error, urllib.request
from datetime import date, timedelta

SYMBOL_DAYS = {
    # Candidate event windows; label-derived, not verified manipulation events.
    "FUSDT": ["2026-09-07","2026-09-08","2026-09-09","2026-09-10","2026-12-02","2026-12-03","2026-12-04"],
    "ZEREBROUSDT": ["2026-10-10","2026-10-11","2026-10-12","2026-10-13","2026-12-02","2026-12-03","2026-12-04"],
    "PORTALUSDT": ["2026-11-23","2026-11-24","2026-11-25","2026-11-26","2026-12-02","2026-12-03","2026-12-04"],
    "LPTUSDT": ["2026-12-02","2026-12-03","2026-12-04"],
}
BASE="https://data.binance.vision/data/futures/um/daily/aggTrades/{s}/{s}-aggTrades-{d}.zip"

def head(url):
    req=urllib.request.Request(url, method="HEAD", headers={"User-Agent":"PUMP14-archive-audit/1.0"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                length=r.headers.get("Content-Length")
                return r.status, int(length) if length else None, ""
        except urllib.error.HTTPError as e:
            if e.code in (429,500,502,503,504) and attempt<3:
                time.sleep(2**attempt); continue
            return e.code, None, str(e)
        except Exception as e:
            if attempt<3:
                time.sleep(2**attempt); continue
            return "ERR", None, str(e)
    return "ERR",None,"retries exhausted"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--cap-mb",type=float,default=50)
    ap.add_argument("--output",default="pump14_size_audit.csv")
    args=ap.parse_args()
    rows=[]
    for s, days in SYMBOL_DAYS.items():
        for d in sorted(set(days)):
            url=BASE.format(s=s,d=d)
            status,size,error=head(url)
            rows.append({"symbol":s,"date":d,"status":status,"bytes":size or "", "url":url,"error":error})
            print(f"{s} {d}: HTTP {status}, bytes={size}")
    known=sum(int(r["bytes"]) for r in rows if r["bytes"]!="")
    unknown=sum(1 for r in rows if r["bytes"]=="")
    mb=known/1_000_000
    print(f"TOTAL known={known} bytes ({mb:.3f} MB), unknown={unknown}, cap={args.cap_mb} MB")
    with open(args.output,"w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=["symbol","date","status","bytes","url","error"]);w.writeheader();w.writerows(rows)
    # Size audit is informational; missing dates/unknown lengths block downloads.
    if unknown or any(str(r["status"])!="200" for r in rows) or mb>args.cap_mb:
        raise SystemExit(2)
if __name__=="__main__": main()
