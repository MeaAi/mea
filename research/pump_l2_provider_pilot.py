#!/usr/bin/env python3
"""CryptoHFTData Binance Futures L2 access and continuity pilot."""
import json, urllib.request, urllib.parse, hashlib
from pathlib import Path
import pandas as pd, zstandard as zstd
OUT=Path("l2_pilot"); OUT.mkdir(exist_ok=True)
CASES=[
 ("event_prev","EPTUSDT","2025-07-11",18),
 ("event_anchor","EPTUSDT","2025-07-11",19),
 ("control_prev2","EPTUSDT","2025-07-01",23),
 ("control_prev","EPTUSDT","2025-07-02",0),
 ("control_anchor","EPTUSDT","2025-07-02",1),
]
rows=[]
for label,symbol,day,hour in CASES:
 key=f"binance_futures/{day}/{hour:02d}/{symbol}_orderbook.parquet"
 url="https://api.cryptohftdata.com/download?"+urllib.parse.urlencode({"file":key})
 raw=OUT/f"{label}.parquet.zst"; parquet=OUT/f"{label}.parquet"
 req=urllib.request.Request(url,headers={"User-Agent":"PUMP-L2-research/1.0"})
 try:
  with urllib.request.urlopen(req,timeout=90) as r:
   status=r.status; ctype=r.headers.get("Content-Type"); body=r.read()
  raw.write_bytes(body)
  with open(raw,"rb") as src, open(parquet,"wb") as dst: zstd.ZstdDecompressor().copy_stream(src,dst)
  df=pd.read_parquet(parquet)
  required={"received_time","event_time","symbol","event_type","side","price","quantity","first_update_id","final_update_id","prev_final_update_id"}
  missing=sorted(required-set(df.columns))
  # One row per received websocket message; preserve first-seen order.
  msg=df.groupby("received_time",sort=False).agg(event_time=("event_time","first"),
    first_update_id=("first_update_id","first"),final_update_id=("final_update_id","first"),
    prev_final_update_id=("prev_final_update_id","first")).reset_index()
  mismatch=int((msg.prev_final_update_id.iloc[1:].to_numpy()!=msg.final_update_id.iloc[:-1].to_numpy()).sum()) if len(msg)>1 else 0
  rows.append({"case":label,"symbol":symbol,"utc_hour":f"{day}T{hour:02d}:00:00Z","http_status":status,
   "content_type":ctype,"compressed_bytes":len(body),"parquet_bytes":parquet.stat().st_size,
   "status":"ok" if not missing and len(df)>0 else "schema_or_empty_failure","rows":len(df),
   "message_count":len(msg),"columns":list(df.columns),"missing_required":missing,
   "event_types":df.event_type.value_counts().to_dict(),"sides":df.side.value_counts().to_dict(),
   "snapshots":int((df.event_type=="snapshot").sum()),"first_event_time":int(df.event_time.min()),
   "last_event_time":int(df.event_time.max()),
   "first_prev_final_update_id":None if msg.empty or pd.isna(msg.prev_final_update_id.iloc[0]) else int(msg.prev_final_update_id.iloc[0]),
   "first_update_id":None if msg.empty or pd.isna(msg.first_update_id.iloc[0]) else int(msg.first_update_id.iloc[0]),
   "first_final_update_id":None if msg.empty or pd.isna(msg.final_update_id.iloc[0]) else int(msg.final_update_id.iloc[0]),
   "last_final_update_id":None if msg.empty or pd.isna(msg.final_update_id.iloc[-1]) else int(msg.final_update_id.iloc[-1]),
   "within_file_message_chain_mismatches":mismatch,"sha256_compressed":hashlib.sha256(body).hexdigest()})
  parquet.unlink()
 except Exception as e:
  rows.append({"case":label,"symbol":symbol,"utc_hour":f"{day}T{hour:02d}:00:00Z","status":"download_or_parse_failed","error":repr(e)})
  if parquet.exists(): parquet.unlink()
report={"source":"CryptoHFTData public single-file download","dataset":"Binance USD-M Futures L2","cases":rows}
(OUT/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report,indent=2))
if not all(x.get("status")=="ok" for x in rows): raise SystemExit(1)
