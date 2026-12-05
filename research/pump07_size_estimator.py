#!/usr/bin/env python3
"""Estimate Binance Vision USD-M monthly aggTrades archive sizes without downloading archives."""
import argparse, json, urllib.request, urllib.error
from datetime import datetime, timezone

BASE = "https://data.binance.vision/data/futures/um/monthly/aggTrades"

def probe(url):
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent":"PUMP07-size-estimator/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return {"status": r.status, "bytes": int(r.headers.get("Content-Length", "0")) or None,
                    "content_type": r.headers.get("Content-Type")}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "bytes": None, "error": str(e)}
    except Exception as e:
        return {"status": None, "bytes": None, "error": str(e)}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--month", default="2024-05")
    p.add_argument("--symbols", default="BTCUSDT,ETHUSDT,SOLUSDT")
    p.add_argument("--cap-mb", type=float, default=150.0)
    p.add_argument("--out", default="pump07_size_estimate.json")
    a=p.parse_args()
    try: datetime.strptime(a.month, "%Y-%m")
    except ValueError: p.error("--month must be YYYY-MM")
    symbols=[x.strip().upper() for x in a.symbols.split(",") if x.strip()]
    rows=[]
    for s in symbols:
        name=f"{s}-aggTrades-{a.month}.zip"
        url=f"{BASE}/{s}/{name}"
        r=probe(url); rows.append({"symbol":s,"archive":name,"url":url,**r})
    known=sum(x["bytes"] or 0 for x in rows)
    all_known=all(x["bytes"] is not None for x in rows)
    cap=int(a.cap_mb*1024*1024)
    if not all_known:
        decision="NO_DOWNLOAD_SIZE_GATE_INCOMPLETE"
    elif known > cap:
        btc=next((x for x in rows if x["symbol"]=="BTCUSDT"),None)
        if btc and btc["bytes"] is not None and btc["bytes"] <= cap:
            decision="REDUCE_TO_BTC_ONLY"
        else:
            decision="MONTHLY_ARCHIVE_EXCEEDS_CAP_OR_UNAVAILABLE"
    else:
        decision="COMBINED_PILOT_WITHIN_CAP"
    report={"source":"Binance Vision official USD-M monthly aggTrades HEAD metadata",
            "month":a.month,"cap_mb":a.cap_mb,"archives":rows,
            "known_total_bytes":known if all_known else None,
            "known_total_mb":round(known/1024/1024,3) if all_known else None,
            "all_sizes_known":all_known,"decision":decision,
            "measured_at_utc":datetime.now(timezone.utc).isoformat(),
            "note":"HEAD metadata only; no market archive was downloaded. If Content-Length is unavailable, do not assume the archive is small."}
    with open(a.out,"w",encoding="utf-8") as f: json.dump(report,f,indent=2)
    print(json.dumps(report,indent=2))
    if not all_known: raise SystemExit(2)
if __name__=="__main__": main()
