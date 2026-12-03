#!/usr/bin/env python3
"""PUMP-08 minute-kline realized-volatility baseline extraction."""
from __future__ import annotations
import argparse, csv, json, sys, importlib.util
from datetime import datetime, timezone
from pathlib import Path

HERE=Path(__file__).resolve().parent
SPEC=importlib.util.spec_from_file_location("binance_public_pipeline", HERE/"binance_public_pipeline.py")
P=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(P)

def dt(s):
    return datetime.fromisoformat(s.replace("Z","+00:00")).astimezone(timezone.utc)

def month_key(minute):
    d=datetime.fromtimestamp(minute*60,timezone.utc)
    return f"{d.year:04d}-{d.month:02d}"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--manifest",default=str(HERE/"PUMP08_SAMPLE_MANIFEST.json"))
    ap.add_argument("--out",default="pump08-kline-baseline")
    args=ap.parse_args()
    manifest=json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    allrows=[]; qa=[]
    for rec in manifest["symbols"]:
        symbol=rec["symbol"]; anchors=[]
        for ev in rec["events"]:
            for role,key in (("event","event_utc"),("control","control_utc")):
                at=dt(ev[key]); am=int(at.timestamp()//60)
                anchors.append({"role":role,"year":ev["year"],"anchor":at,"minute":am})
        needed={}
        for a in anchors:
            for h in (6,12,24,48):
                first=a["minute"]-h*60
                last=a["minute"]-1
                # Include one prior close to compute exactly h*60 close-to-close returns.
                for m in range(first-1,last+1):
                    needed.setdefault(month_key(m),set()).add(m)
        symbol_months=sorted(needed)
        closes={}
        symbol_qa=[]
        print(f"[{symbol}] {len(symbol_months)} monthly kline archives",flush=True)
        for month in symbol_months:
            path=None
            try:
                path,meta=P.archive("klines",symbol,month,out)
                bars,units=P.load_klines(path)
                keep=needed[month]
                for minute in keep:
                    if minute in bars: closes[minute]=bars[minute]["close"]
                symbol_qa.append({"month":month,"archive":meta,"rows":len(bars),"timestamp_units":units})
            finally:
                if path:
                    path.unlink(missing_ok=True)
                    Path(str(path)+".CHECKSUM").unlink(missing_ok=True)
                    Path(str(path)+".part").unlink(missing_ok=True)
        for a in anchors:
            row={"symbol":symbol,"year":a["year"],"role":a["role"],"anchor_utc":a["anchor"].isoformat(),"windows":{}}
            for h in (6,12,24,48):
                first=a["minute"]-h*60; last=a["minute"]-1
                seq=[closes.get(m) for m in range(first-1,last+1)]
                missing=sum(v is None for v in seq)
                rv=None
                if missing==0 and len(seq)==h*60+1 and all(v>0 for v in seq):
                    import math
                    rv=math.sqrt(sum(math.log(seq[i]/seq[i-1])**2 for i in range(1,len(seq))))
                row["windows"][str(h)]={"realized_volatility":rv,"expected_closes":h*60+1,"missing_closes":missing,"returns":h*60}
            allrows.append(row)
        qa.append({"symbol":symbol,"monthly_archive_count":len(symbol_months),"archives":symbol_qa,"anchors":len(anchors)})
        print(f"[{symbol}] complete; {len(anchors)} anchors",flush=True)
    (out/"kline_qa.json").write_text(json.dumps({"study":"PUMP-08 1m realized-volatility baseline","symbols":qa,"raw_archives_retained":False},indent=2),encoding="utf-8")
    with (out/"realized_volatility.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["symbol","year","role","anchor_utc","hours","realized_volatility","expected_closes","missing_closes","returns"])
        for a in allrows:
            for h,v in a["windows"].items():
                w.writerow([a["symbol"],a["year"],a["role"],a["anchor_utc"],h,v["realized_volatility"],v["expected_closes"],v["missing_closes"],v["returns"]])
    print("PUMP08 KLINE BASELINE COMPLETE "+json.dumps({"symbols":len(qa),"anchors":len(allrows),"archive_count":sum(x["monthly_archive_count"] for x in qa),"missing_close_total":sum(v["missing_closes"] for a in allrows for v in a["windows"].values())}),flush=True)
if __name__=="__main__":
    try: main()
    except Exception as e: print(f"FATAL: {e}",file=sys.stderr); raise
