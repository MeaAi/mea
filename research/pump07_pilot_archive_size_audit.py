#!/usr/bin/env python3
"""HEAD-only size/availability audit for the predeclared PUMP-07 pilot."""
import json, urllib.request, urllib.error, time
from datetime import datetime, timezone

pairs = {
"MAVIAUSDT":["2025-05","2025-06","2025-07","2025-08","2025-09","2025-11","2025-12","2026-01","2026-02"],
"WIFUSDT":["2024-11","2024-12","2025-01","2025-02","2025-10","2025-11","2025-12","2026-01"],
"1000RATSUSDT":["2024-11","2024-12","2025-01","2025-02","2026-01","2026-02","2026-03","2026-04","2026-05"],
}
base="https://data.binance.vision/data/futures/um/monthly"
results=[]
def head(url):
    req=urllib.request.Request(url, method="HEAD", headers={"User-Agent":"PUMP07-metadata-audit/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return {"status":r.status,"bytes":int(r.headers.get("Content-Length") or 0) or None,
                    "last_modified":r.headers.get("Last-Modified"),"etag":r.headers.get("ETag")}
    except urllib.error.HTTPError as e:
        return {"status":e.code,"bytes":None,"error":str(e)}
    except Exception as e:
        return {"status":"ERROR","bytes":None,"error":str(e)}
for symbol, months in pairs.items():
    for month in months:
        names=[("klines",f"{symbol}-1m-{month}.zip",f"{base}/klines/{symbol}/1m/{symbol}-1m-{month}.zip"),
               ("aggTrades",f"{symbol}-aggTrades-{month}.zip",f"{base}/aggTrades/{symbol}/{symbol}-aggTrades-{month}.zip")]
        for kind,name,url in names:
            row={"symbol":symbol,"month":month,"kind":kind,"file":name,"url":url}
            row.update(head(url))
            row["checksum"]=head(url+".CHECKSUM")
            results.append(row)
            print(json.dumps(row,ensure_ascii=False),flush=True)
            time.sleep(0.15)
ok=[r for r in results if r["status"]==200]
missing=[r for r in results if r["status"]!=200]
total=sum(r["bytes"] or 0 for r in ok)
report={"created_utc":datetime.now(timezone.utc).isoformat(),"source":"Binance Vision USD-M monthly archives",
        "symbol_month_partitions":sum(map(len,pairs.values())),"archive_checks":len(results),
        "available_archives":len(ok),"unavailable_or_unknown":len(missing),
        "known_archive_bytes":total,"known_archive_GB_decimal":round(total/1e9,3),
        "results":results}
with open("pump07-pilot-archive-size-audit.json","w") as f: json.dump(report,f,indent=2)
print("SUMMARY "+json.dumps({k:v for k,v in report.items() if k!="results"}),flush=True)
