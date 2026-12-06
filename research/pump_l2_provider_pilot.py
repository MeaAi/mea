#!/usr/bin/env python3
"""Bounded 48h CryptoHFTData L2 coverage and sequence QA for one event/control pair."""
import json, urllib.request, urllib.parse, hashlib, time
from datetime import datetime,timezone,timedelta
from pathlib import Path
import pandas as pd, zstandard as zstd
OUT=Path("l2_48h_pilot"); OUT.mkdir(exist_ok=True)
CASES=[
 ("event_EPT","EPTUSDT",datetime(2025,7,11,19,tzinfo=timezone.utc)),
 ("control_EPT","EPTUSDT",datetime(2025,7,2,1,tzinfo=timezone.utc)),
]
all_reports=[]
for label,symbol,anchor in CASES:
 case_dir=OUT/label; case_dir.mkdir(exist_ok=True)
 hours=[anchor-timedelta(hours=i) for i in range(48,0,-1)]
 prev_final=None; file_reports=[]; missing_files=[]
 for dt in hours:
  day=dt.strftime("%Y-%m-%d"); hour=dt.hour
  key=f"binance_futures/{day}/{hour:02d}/{symbol}_orderbook.parquet"
  url="https://api.cryptohftdata.com/download?"+urllib.parse.urlencode({"file":key})
  raw=case_dir/f"{day}_{hour:02d}.parquet.zst"
  try:
   req=urllib.request.Request(url,headers={"User-Agent":"PUMP-L2-research/1.0"})
   with urllib.request.urlopen(req,timeout=90) as r: body=r.read(); status=r.status
   raw.write_bytes(body)
   parquet=case_dir/"temp.parquet"
   with open(raw,"rb") as src, open(parquet,"wb") as dst: zstd.ZstdDecompressor().copy_stream(src,dst)
   df=pd.read_parquet(parquet); parquet.unlink()
   msg=df.groupby("received_time",sort=True).agg(first_update_id=("first_update_id","first"),
     final_update_id=("final_update_id","first"),prev_final_update_id=("prev_final_update_id","first")).reset_index()
   mismatch=int((msg.prev_final_update_id.iloc[1:].to_numpy()!=msg.final_update_id.iloc[:-1].to_numpy()).sum()) if len(msg)>1 else 0
   first_prev=None if msg.empty or pd.isna(msg.prev_final_update_id.iloc[0]) else int(msg.prev_final_update_id.iloc[0])
   first_u=None if msg.empty or pd.isna(msg.first_update_id.iloc[0]) else int(msg.first_update_id.iloc[0])
   last_u=None if msg.empty or pd.isna(msg.final_update_id.iloc[-1]) else int(msg.final_update_id.iloc[-1])
   cross_ok=(prev_final is None or first_prev==prev_final)
   file_reports.append({"hour":dt.isoformat(),"status":"ok","http_status":status,"compressed_bytes":len(body),
    "rows":len(df),"messages":len(msg),"snapshots":int((df.event_type=="snapshot").sum()),
    "updates":int((df.event_type=="update").sum()),"first_prev":first_prev,"first_update":first_u,
    "last_final":last_u,"within_file_chain_mismatches":mismatch,"cross_hour_chain_ok":cross_ok,
    "sha256":hashlib.sha256(body).hexdigest()})
   if last_u is not None: prev_final=last_u
  except Exception as e:
   missing_files.append({"hour":dt.isoformat(),"error":repr(e)})
   file_reports.append({"hour":dt.isoformat(),"status":"missing","error":repr(e)})
  time.sleep(0.05)
 all_reports.append({"case":label,"symbol":symbol,"anchor":anchor.isoformat(),"hours_requested":48,
  "files_ok":sum(x["status"]=="ok" for x in file_reports),"files_missing":len(missing_files),
  "compressed_bytes_total":sum(x.get("compressed_bytes",0) for x in file_reports),
  "rows_total":sum(x.get("rows",0) for x in file_reports),
  "snapshots_total":sum(x.get("snapshots",0) for x in file_reports),
  "within_file_mismatches_total":sum(x.get("within_file_chain_mismatches",0) for x in file_reports),
  "cross_hour_chain_failures":sum(1 for x in file_reports if x.get("cross_hour_chain_ok") is False),
  "file_reports":file_reports,"missing_files":missing_files})
report={"source":"CryptoHFTData","dataset":"binance_futures incremental L2 hourly files","lookback_hours":48,"cases":all_reports}
(OUT/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps([{k:v for k,v in c.items() if k not in ("file_reports","missing_files")} for c in all_reports],indent=2))
if any(c["files_missing"] for c in all_reports): raise SystemExit(1)
