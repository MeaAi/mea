#!/usr/bin/env python3
"""CryptoHFTData Binance Futures L2 file-format and historical-coverage pilot."""
import json, urllib.request, urllib.parse, hashlib
from pathlib import Path
import pandas as pd
import zstandard as zstd
OUT=Path("l2_pilot"); OUT.mkdir(exist_ok=True)
CASES=[
 ("event_EPT","EPTUSDT","2025-07-11",19),
 ("control_EPT","EPTUSDT","2025-07-02",1),
]
rows=[]
for label,symbol,day,hour in CASES:
 key=f"binance_futures/{day}/{hour:02d}/{symbol}_orderbook.parquet"
 url="https://api.cryptohftdata.com/download?"+urllib.parse.urlencode({"file":key})
 raw=OUT/f"{label}.parquet.zst"; parquet=OUT/f"{label}.parquet"
 req=urllib.request.Request(url,headers={"User-Agent":"PUMP-L2-research/1.0"})
 try:
  with urllib.request.urlopen(req,timeout=90) as r:
   status=r.status; headers=dict(r.headers); final_url=r.geturl(); body=r.read()
  raw.write_bytes(body)
  with open(raw,"rb") as src, open(parquet,"wb") as dst:
   zstd.ZstdDecompressor().copy_stream(src,dst)
  df=pd.read_parquet(parquet)
  required={"received_time","event_time","symbol","event_type","side","price","quantity","first_update_id","final_update_id","prev_final_update_id"}
  missing=sorted(required-set(df.columns))
  rows.append({
   "case":label,"symbol":symbol,"utc_hour":f"{day}T{hour:02d}:00:00Z","http_status":status,
   "content_type":headers.get("Content-Type"),"compressed_bytes":len(body),
   "parquet_bytes":parquet.stat().st_size,"status":"ok" if not missing and len(df)>0 else "schema_or_empty_failure",
   "rows":len(df),"columns":list(df.columns),"missing_required":missing,
   "event_types":df.event_type.value_counts().to_dict(),"sides":df.side.value_counts().to_dict(),
   "snapshots":int((df.event_type=="snapshot").sum()),
   "min_event_time":int(df.event_time.min()),"max_event_time":int(df.event_time.max()),
   "sequence_gap_candidates":int((df.prev_final_update_id.notna() & df.final_update_id.shift().notna() &
       (df.prev_final_update_id != df.final_update_id.shift())).sum()),
   "sha256_compressed":hashlib.sha256(body).hexdigest()
  })
  parquet.unlink()
 except Exception as e:
  rows.append({"case":label,"symbol":symbol,"utc_hour":f"{day}T{hour:02d}:00:00Z","status":"download_or_parse_failed","error":repr(e)})
  if parquet.exists(): parquet.unlink()
report={"source":"CryptoHFTData public single-file download","dataset":"Binance USD-M Futures L2","cases":rows}
(OUT/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report,indent=2))
if not all(x.get("status")=="ok" for x in rows): raise SystemExit(1)
