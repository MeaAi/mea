#!/usr/bin/env python3
"""PUMP-08 daily aggTrades P95-share extraction; raw archives are ephemeral."""
from __future__ import annotations
import argparse, csv, gzip, hashlib, json, sys, time, urllib.request
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from pathlib import Path
import importlib.util

HERE=Path(__file__).resolve().parent
SPEC=importlib.util.spec_from_file_location("binance_public_pipeline", HERE/"binance_public_pipeline.py")
P=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(P)
BASE="https://data.binance.vision/data/futures/um/daily/aggTrades"
WINDOW=48*60
def dt(s): return datetime.fromisoformat(s.replace("Z","+00:00")).astimezone(timezone.utc)
def day_range(anchor, offset):
    end=dt(anchor).date(); start=end-timedelta(days=offset)
    d=start
    while d<=end:
        yield d
        d+=timedelta(days=1)
def daily_archive(symbol, day, root):
    name=f"{symbol}-aggTrades-{day.isoformat()}.zip"
    url=f"{BASE}/{symbol}/{name}"
    path=root/"cache"/symbol/name
    P.download(url,path)
    side=Path(str(path)+".CHECKSUM")
    P.download(url+".CHECKSUM",side)
    digest=P.check_sha256(path,side)
    return path,{"file":name,"bytes":path.stat().st_size,"sha256":digest}
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--manifest",default=str(HERE/"PUMP08_SAMPLE_MANIFEST.json"))
    ap.add_argument("--out",default="pump08-p95-output")
    args=ap.parse_args()
    manifest=json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    summary={"study":manifest["study"],"method":"sum minute P95-tail aggTrade quote notional / sum all aggTrade quote notional; prior 30 completed UTC days only","window_hours":[6,12,24,48],"symbols":[],"raw_archives_retained":False}
    for rec in manifest["symbols"]:
        symbol=rec["symbol"]; anchors=[]
        for ev in rec["events"]:
            for role,key in (("event","event_utc"),("control","control_utc")):
                at=dt(ev[key]); ms=int(at.timestamp()*1000)
                anchors.append({"role":role,"anchor":at,"ms":ms,"start":ms-WINDOW*60000})
        days=sorted({d for a in anchors for d in day_range(a["anchor"].isoformat(),manifest["lookback_days"])})
        targets=sorted(anchors,key=lambda a:a["ms"])
        state={"days":deque(),"first_day":None,"last_day":None}
        minute_data=defaultdict(lambda:[0.0]*5)
        archive_qa=[]; ready_days=set()
        print(f"[{symbol}] {len(days)} daily archives",flush=True)
        for day in days:
            path=None
            try:
                path,meta=daily_archive(symbol,day,out)
                flow,trade_meta=P.load_aggtrades(path,100000.0,state)
                # f[11] is P95-tail quote notional; f[2]+f[3] is total quote notional.
                for minute,f in flow.items():
                    minute_data[minute][0]+=f[11]
                    minute_data[minute][1]+=f[2]+f[3]
                    minute_data[minute][2]+=f[4]+f[5]
                ready_days.update(k for k,v in trade_meta["size_tail"]["daily_thresholds"].items() if v["ready"])
                archive_qa.append({"date":day.isoformat(),**meta,"rows":trade_meta["rows"]})
            finally:
                if path:
                    path.unlink(missing_ok=True)
                    Path(str(path)+".CHECKSUM").unlink(missing_ok=True)
                    Path(str(path)+".part").unlink(missing_ok=True)
        # Minute observations are aggregated only inside each anchor-exclusive window.
        anchor_results=[]
        for a in targets:
            row={"symbol":symbol,"role":a["role"],"anchor_utc":a["anchor"].isoformat(),"windows":{}}
            for hours in (6,12,24,48):
                start=a["ms"]-hours*60*60000
                first=start//60000; last=(a["ms"]-1)//60000
                p95=total=trades=0.0; valid=0
                for minute in range(first,last+1):
                    v=minute_data.get(minute)
                    if v is None: continue
                    p95+=v[0]; total+=v[1]; trades+=v[2]; valid+=1
                row["windows"][str(hours)]={"p95_notional_share":p95/total if total>0 else None,"p95_tail_quote":p95,"total_quote":total,"aggtrade_count":trades,"minutes_with_trades":valid,"expected_minutes":hours*60}
            anchor_results.append(row)
        summary["symbols"].append({"symbol":symbol,"daily_archive_count":len(days),"archive_bytes":sum(x["bytes"] for x in archive_qa),"archives":archive_qa,"anchors":anchor_results})
        print(f"[{symbol}] done: {len(anchor_results)} anchors; {sum(x['bytes'] for x in archive_qa):,} bytes",flush=True)
    # Write compact paired rows; retain archive checksums and per-symbol QA, not raw archives.
    flat=[a for s in summary["symbols"] for a in s["anchors"]]
    (out/"qa_report.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    with (out/"anchor_features.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["symbol","role","anchor_utc","hours","p95_notional_share","p95_tail_quote","total_quote","aggtrade_count","minutes_with_trades","expected_minutes"])
        for a in flat:
            for h,v in a["windows"].items(): w.writerow([a["symbol"],a["role"],a["anchor_utc"],h,v["p95_notional_share"],v["p95_tail_quote"],v["total_quote"],v["aggtrade_count"],v["minutes_with_trades"],v["expected_minutes"]])
    print("PUMP08 EXTRACTION COMPLETE "+json.dumps({"symbols":len(summary["symbols"]),"anchors":len(flat),"daily_archives":sum(s["daily_archive_count"] for s in summary["symbols"]),"bytes":sum(s["archive_bytes"] for s in summary["symbols"])}),flush=True)
if __name__=="__main__":
    try: main()
    except Exception as e: print(f"FATAL: {e}",file=sys.stderr); raise
