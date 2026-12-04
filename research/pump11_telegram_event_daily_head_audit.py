#!/usr/bin/env python3
"""PUMP-11 daily archive metadata audit for fixed event windows. HEAD only."""
import csv, io, json, time
from collections import defaultdict
from datetime import date, timedelta, datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

SOURCE = "https://raw.githubusercontent.com/SystemsLab-Sapienza/pump-and-dump-dataset/master/pump_telegram.csv"
BASE = "https://data.binance.vision/data/spot/daily/klines"
OUT = Path("out"); OUT.mkdir(exist_ok=True)

def fetch_csv():
    req=Request(SOURCE,headers={"User-Agent":"PUMP11-daily-head-audit/1.0"})
    with urlopen(req,timeout=30) as resp: return resp.read().decode("utf-8-sig")

def head(url):
    req=Request(url,method="HEAD",headers={"User-Agent":"PUMP11-daily-head-audit/1.0"})
    try:
        with urlopen(req,timeout=25) as resp:
            return {"status":resp.status,"bytes":int(resp.headers.get("Content-Length",0) or 0),
                    "last_modified":resp.headers.get("Last-Modified"),"etag":resp.headers.get("ETag")}
    except HTTPError as e:
        return {"status":e.code,"bytes":0}
    except (URLError,TimeoutError) as e:
        return {"status":"ERROR","bytes":0,"error":str(e)}

def main():
    raw=fetch_csv(); rows=list(csv.DictReader(io.StringIO(raw)))
    binance=[r for r in rows if r.get("exchange","").strip().lower()=="binance"]
    anchors={}
    for r in binance:
        symbol=r["symbol"].strip().upper()
        d=date.fromisoformat(r["date"].strip())
        key=(symbol,d,r["hour"].strip())
        anchors.setdefault(key,r)
    # For 48h pre-event features plus 24h post-event response, daily files
    # covering event date-2 through event date+1 are needed.
    event_days=sorted({(r["symbol"].strip().upper()+"BTC",date.fromisoformat(r["date"].strip()))
                       for r in anchors.values()})
    requests=set()
    for pair,day in event_days:
        for offset in (-2,-1,0,1):
            requests.add((pair,day+timedelta(days=offset)))
    records=[]
    for i,(pair,day) in enumerate(sorted(requests),1):
        ds=day.isoformat(); fn=f"{pair}-1m-{ds}.zip"
        url=f"{BASE}/{pair}/1m/{fn}"
        a=head(url); c=head(url+".CHECKSUM")
        records.append({"pair":pair,"date":ds,"archive_url":url,
          "archive_status":a["status"],"archive_bytes":a["bytes"],
          "checksum_status":c["status"],"checksum_bytes":c["bytes"],
          "archive_last_modified":a.get("last_modified"),"archive_etag":a.get("etag")})
        if i%25==0: print(f"HEAD audited {i}/{len(requests)} daily partitions",flush=True)
        time.sleep(0.04)
    with (OUT/"pump11_daily_partitions.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(records[0])); w.writeheader(); w.writerows(records)
    avail=[r for r in records if r["archive_status"]==200 and r["checksum_status"]==200]
    missing=[r for r in records if r not in avail]
    nbytes=sum(r["archive_bytes"] for r in avail)
    summary={"created_utc":datetime.utcnow().isoformat()+"Z","source":SOURCE,
      "source_rows":len(rows),"binance_rows":len(binance),
      "unique_binance_anchors":len(anchors),"unique_symbol_event_dates":len(event_days),
      "daily_partitions_requested":len(requests),
      "available_archive_checksum_pairs":len(avail),"missing_or_error_pairs":len(missing),
      "available_zip_bytes":nbytes,"available_zip_mb_decimal":round(nbytes/1e6,3),
      "monthly_stage0_available_zip_bytes":185266927,
      "estimated_reduction_vs_monthly_percent":round((1-nbytes/185266927)*100,2),
      "downloaded_market_zip_count":0,
      "window":"event UTC date -2,-1,0,+1; covers 48h pre-event plus 24h post-event response",
      "note":"HEAD-only. No market ZIP body downloaded. Event announcement benchmark is coordinated-pump specific; not natural-pump ground truth.",
      "missing_pairs":[{"pair":r["pair"],"date":r["date"],"archive_status":r["archive_status"],"checksum_status":r["checksum_status"]} for r in missing]}
    (OUT/"pump11_daily_summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print("PUMP11_DAILY_AUDIT "+json.dumps(summary,separators=(",",":")),flush=True)
if __name__=="__main__": main()
