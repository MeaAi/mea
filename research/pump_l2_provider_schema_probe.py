#!/usr/bin/env python3
"""Targeted CryptoHFTData Binance Futures L2 schema + message-level sequence probe."""
import json,time,urllib.parse,urllib.request
from pathlib import Path
import pandas as pd
import zstandard as zstd

BASE="https://api.cryptohftdata.com/v1/download?"
SAMPLES=[
 ("EPTUSDT","2025-06-30",7),("AI16ZUSDT","2025-06-30",7),
 ("EPTUSDT","2025-07-01",8),("AI16ZUSDT","2025-07-01",8),
 ("ACXUSDT","2025-07-01",8),("1000WHYUSDT","2025-07-01",8),
]
OUT=Path("pump_l2_provider_probe");OUT.mkdir(exist_ok=True)

def fetch(sym,day,hour):
 key=f"binance_futures/{day}/{hour:02d}/{sym}_orderbook.parquet"
 url=BASE+urllib.parse.urlencode({"file":key})
 req=urllib.request.Request(url,headers={"User-Agent":"PUMP-L2-provider-probe/1.1"})
 with urllib.request.urlopen(req,timeout=90) as r:
  body=r.read()
  if r.status!=200: raise RuntimeError(f"HTTP {r.status}")
 path=OUT/f"{sym}_{day}_{hour:02d}.parquet";path.write_bytes(zstd.ZstdDecompressor().decompress(body))
 return key,path,len(body)

def probe(sym,day,hour):
 out={"symbol":sym,"date":day,"hour":hour}
 try:
  key,path,nbytes=fetch(sym,day,hour);df=pd.read_parquet(path)
  required=["event_type","received_time","event_time","first_update_id","final_update_id","prev_final_update_id","last_update_id","side"]
  missing=[c for c in required if c not in df.columns]
  out.update({"source_key":key,"bytes":nbytes,"rows":len(df),"columns":list(df.columns),
   "missing_expected_columns":missing,"event_type_rows":df.get("event_type",pd.Series(dtype=str)).astype(str).value_counts().to_dict(),
   "side_rows":df.get("side",pd.Series(dtype=str)).astype(str).value_counts().to_dict()})
  # Each price-level row repeats its parent message's IDs. Count unique messages,
  # not raw rows; preserve first appearance (published message order).
  if not missing:
   snap=df[df.event_type.astype(str)=="snapshot"]
   upd=df[df.event_type.astype(str)=="update"]
   snapkeys=["event_type","event_time","last_update_id"]
   upkeys=["event_type","received_time","event_time","first_update_id","final_update_id","prev_final_update_id"]
   snaps=snap.drop_duplicates([c for c in snapkeys if c in snap.columns],keep="first")
   updates=upd.drop_duplicates([c for c in upkeys if c in upd.columns],keep="first")
   out["message_counts"]={"snapshot_messages":len(snaps),"update_messages":len(updates),
    "snapshot_id_examples":snaps[[c for c in snapkeys if c in snaps.columns]].head(5).to_dict("records")}
   # Continuity is checked once per update message, in source row order.
   ids=updates[["first_update_id","final_update_id","prev_final_update_id"]].copy()
   for c in ids: ids[c]=pd.to_numeric(ids[c],errors="coerce")
   ids=ids.dropna(subset=["final_update_id"]).reset_index(drop=True)
   pu_mismatch=0;nonincreasing=0;gap_pairs=[]
   for i in range(1,len(ids)):
    prev_u=ids.loc[i-1,"final_update_id"];pu=ids.loc[i,"prev_final_update_id"]
    if pd.notna(pu) and pu!=prev_u:
     pu_mismatch+=1
     if len(gap_pairs)<8:gap_pairs.append({"prev_u":int(prev_u),"next_pu":int(pu),"next_U":None if pd.isna(ids.loc[i,"first_update_id"]) else int(ids.loc[i,"first_update_id"]),"next_u":int(ids.loc[i,"final_update_id"])})
    if ids.loc[i,"final_update_id"]<=prev_u:nonincreasing+=1
   out["message_sequence"]={"messages_with_final_id":len(ids),"adjacent_pu_mismatches":pu_mismatch,
    "nonincreasing_final_id_steps":nonincreasing,"sample_mismatches":gap_pairs}
   # snapshot anchor compatibility with first update in the hour
   if len(snaps) and len(ids):
    sid=pd.to_numeric(snaps["last_update_id"],errors="coerce").dropna()
    first=ids.iloc[0]
    out["snapshot_anchor"]={"snapshot_ids":int(len(sid)),"first_update_U":None if pd.isna(first.first_update_id) else int(first.first_update_id),
     "first_update_u":int(first.final_update_id),"compatible_any":bool(any((first.first_update_id<=v<=first.final_update_id) or (first.prev_final_update_id==v) for v in sid))}
  print("PROBE",sym,day,hour,json.dumps(out.get("message_counts",out.get("error",{}))),flush=True)
 except Exception as e:
  out["error"]=repr(e);print("PROBE_ERROR",sym,day,hour,repr(e),flush=True)
 return out

def main():
 results=[]
 for i,s in enumerate(SAMPLES):
  results.append(probe(*s))
  if i+1<len(SAMPLES):time.sleep(1.1)
 report={"purpose":"provider schema and message-level continuity only; no strategy thresholds/outcomes",
  "endpoint":"CryptoHFTData documented v1 download endpoint","message_grouping":"distinct parent messages; not raw price-level rows",
  "sample_count":len(SAMPLES),"results":results}
 Path("pump_l2_provider_probe_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
 print("PROBE_REPORT",json.dumps([{k:v for k,v in r.items() if k not in ("columns","sample_mismatches","snapshot_id_examples")} for r in results],indent=2),flush=True)
if __name__=="__main__":main()
