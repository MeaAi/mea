#!/usr/bin/env python3
"""Small access/schema pilot for CryptoHFTData Binance Futures L2."""
import json, os, urllib.request, urllib.parse, hashlib
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

CASES = [
    ("event_EPT", "EPTUSDT", "2025-07-11", 19),
    ("control_EPT", "EPTUSDT", "2025-07-02", 1),
]
OUT=Path("l2_pilot"); OUT.mkdir(exist_ok=True)
rows=[]
for label,symbol,day,hour in CASES:
    key=f"binance_futures/{day}/{hour:02d}/{symbol}_orderbook.parquet"
    url="https://api.cryptohftdata.com/download?"+urllib.parse.urlencode({"file":key})
    path=OUT/f"{label}.parquet"
    req=urllib.request.Request(url,headers={"User-Agent":"PUMP-L2-research/1.0"})
    try:
        with urllib.request.urlopen(req,timeout=90) as r, open(path,"wb") as f:
            while True:
                b=r.read(1024*1024)
                if not b: break
                f.write(b)
        df=pd.read_parquet(path)
        required={"received_time","event_time","symbol","event_type","side","price","quantity"}
        missing=sorted(required-set(df.columns))
        rows.append({
            "case":label,"symbol":symbol,"utc_hour":f"{day}T{hour:02d}:00:00Z",
            "status":"ok" if not missing and len(df)>0 else "schema_or_empty_failure",
            "bytes":path.stat().st_size,"rows":len(df),"columns":list(df.columns),
            "missing_required":missing,"event_types":df.event_type.value_counts().to_dict() if "event_type" in df else {},
            "sides":df.side.value_counts().to_dict() if "side" in df else {},
            "snapshots":int((df.event_type=="snapshot").sum()) if "event_type" in df else 0,
            "min_event_time":int(df.event_time.min()) if len(df) and "event_time" in df else None,
            "max_event_time":int(df.event_time.max()) if len(df) and "event_time" in df else None,
            "sha256":hashlib.sha256(path.read_bytes()).hexdigest()
        })
    except Exception as e:
        rows.append({"case":label,"symbol":symbol,"utc_hour":f"{day}T{hour:02d}:00:00Z","status":"download_or_parse_failed","error":repr(e)})
        if path.exists(): path.unlink()
report={"source":"CryptoHFTData public single-file download","dataset":"Binance USD-M Futures L2","cases":rows}
(OUT/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report,indent=2))
if not all(x["status"]=="ok" for x in rows):
    raise SystemExit(1)
