#!/usr/bin/env python3
"""PUMP-11 Stage 0: HEAD-only audit of historical Telegram-announcement event archives."""
import csv, io, json, os, time
from collections import Counter
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from pathlib import Path

SOURCE = "https://raw.githubusercontent.com/SystemsLab-Sapienza/pump-and-dump-dataset/master/pump_telegram.csv"
BASE = "https://data.binance.vision/data/spot/monthly/klines"
OUT = Path("out"); OUT.mkdir(exist_ok=True)

def fetch_csv():
    req=Request(SOURCE,headers={"User-Agent":"PUMP11-stage0-audit/1.0"})
    with urlopen(req,timeout=30) as resp: return resp.read().decode("utf-8-sig")

def head(url):
    req=Request(url,method="HEAD",headers={"User-Agent":"PUMP11-stage0-audit/1.0"})
    try:
        with urlopen(req,timeout=25) as resp:
            return {"status":resp.status,"bytes":int(resp.headers.get("Content-Length",0) or 0),
                    "last_modified":resp.headers.get("Last-Modified"),"etag":resp.headers.get("ETag")}
    except HTTPError as e:
        return {"status":e.code,"bytes":0,"last_modified":None,"etag":None}
    except (URLError,TimeoutError) as e:
        return {"status":"ERROR","bytes":0,"error":str(e)}

def main():
    raw=fetch_csv()
    rows=list(csv.DictReader(io.StringIO(raw)))
    binance=[r for r in rows if r["exchange"].strip().lower()=="binance"]
    unique={}
    for r in binance:
        key=(r["symbol"].strip().upper(),r["date"].strip(),r["hour"].strip(),r["exchange"].strip().lower())
        unique.setdefault(key,r)
    anchors=list(unique.values())
    partitions=sorted({(r["symbol"].strip().upper()+"BTC",r["date"][:7]) for r in anchors})
    records=[]
    for i,(pair,month) in enumerate(partitions,1):
        year,mo=month.split("-")
        fn=f"{pair}-1m-{year}-{mo}.zip"
        url=f"{BASE}/{pair}/1m/{fn}"
        archive=head(url); checksum=head(url+".CHECKSUM")
        records.append({"pair":pair,"month":month,"archive_url":url,
            "archive_status":archive["status"],"archive_bytes":archive["bytes"],
            "checksum_status":checksum["status"],"checksum_bytes":checksum["bytes"],
            "archive_last_modified":archive.get("last_modified"),
            "archive_etag":archive.get("etag")})
        if i%10==0: print(f"HEAD audited {i}/{len(partitions)} partitions",flush=True)
        time.sleep(0.05)
    with (OUT/"pump11_stage0_partitions.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(records[0])); w.writeheader(); w.writerows(records)
    avail=[r for r in records if r["archive_status"]==200 and r["checksum_status"]==200]
    missing=[r for r in records if r not in avail]
    summary={"created_utc":datetime.utcnow().isoformat()+"Z","source":SOURCE,
        "source_csv_bytes":len(raw.encode()),"source_rows":len(rows),
        "source_date_range":[min(r["date"] for r in rows),max(r["date"] for r in rows)],
        "source_symbols":len({r["symbol"] for r in rows}),
        "binance_rows":len(binance),"unique_binance_anchors":len(anchors),
        "group_duplicate_rows_collapsed":len(binance)-len(anchors),
        "binance_unique_symbols":len({r["symbol"] for r in anchors}),
        "unique_symbol_month_partitions":len(partitions),
        "available_archive_checksum_pairs":len(avail),"missing_or_error_pairs":len(missing),
        "available_zip_bytes":sum(r["archive_bytes"] for r in avail),
        "available_zip_mb_decimal":round(sum(r["archive_bytes"] for r in avail)/1e6,3),
        "downloaded_market_zip_count":0,
        "note":"HEAD-only metadata audit. No market ZIP body downloaded. All pairs are historical SYMBOLBTC Spot archives; event announcements are coordinated pump signals, not natural pump ground truth.",
        "missing_pairs":[{"pair":r["pair"],"month":r["month"],"archive_status":r["archive_status"],"checksum_status":r["checksum_status"]} for r in missing]}
    (OUT/"pump11_stage0_summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print("PUMP11_STAGE0 "+json.dumps(summary,separators=(",",":")),flush=True)
if __name__=="__main__": main()
