#!/usr/bin/env python3
"""Small access/schema pilot for CryptoHFTData Binance Futures L2."""
import json, urllib.request, urllib.parse, hashlib
from pathlib import Path
import pandas as pd
OUT=Path("l2_pilot"); OUT.mkdir(exist_ok=True)
CASES=[
 ("known_sample_BTC","BTCUSDT","2026-09-02",12),
 ("event_EPT","EPTUSDT","2025-07-11",19),
 ("control_EPT","EPTUSDT","2025-07-02",1),
]
rows=[]
for label,symbol,day,hour in CASES:
 key=f"binance_futures/{day}/{hour:02d}/{symbol}_orderbook.parquet"
 url="https://api.cryptohftdata.com/download?"+urllib.parse.urlencode({"file":key})
 path=OUT/f"{label}.bin"
 req=urllib.request.Request(url,headers={"User-Agent":"PUMP-L2-research/1.0"})
 try:
  with urllib.request.urlopen(req,timeout=90) as r:
   status=r.status; headers=dict(r.headers); final_url=r.geturl()
   body=r.read()
  path.write_bytes(body)
  row={"case":label,"symbol":symbol,"utc_hour":f"{day}T{hour:02d}:00:00Z","http_status":status,
       "content_type":headers.get("Content-Type"),"bytes":len(body),"final_url":final_url,
       "prefix_hex":body[:32].hex(),"prefix_text":body[:240].decode("utf-8","replace"),
       "sha256":hashlib.sha256(body).hexdigest()}
  if body[:4]==b"PAR1" and body[-4:]==b"PAR1":
   df=pd.read_parquet(path)
   row.update({"status":"ok","rows":len(df),"columns":list(df.columns),
    "event_types":df.event_type.value_counts().to_dict() if "event_type" in df else {},
    "sides":df.side.value_counts().to_dict() if "side" in df else {},
    "snapshots":int((df.event_type=="snapshot").sum()) if "event_type" in df else 0})
  else: row["status"]="not_parquet"
  rows.append(row)
 except Exception as e: rows.append({"case":label,"symbol":symbol,"status":"request_failed","error":repr(e)})
report={"source":"CryptoHFTData public single-file download","dataset":"Binance USD-M Futures L2","cases":rows}
(OUT/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report,indent=2))
if not any(x.get("status")=="ok" for x in rows): raise SystemExit(1)
