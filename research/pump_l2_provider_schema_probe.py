#!/usr/bin/env python3
"""Targeted CryptoHFTData Binance Futures L2 schema + message-level sequence probe."""
import json,time,urllib.parse,urllib.request
from pathlib import Path
import pandas as pd
import zstandard as zstd

BASE="https://api.cryptohftdata.com/v1/download?"
SAMPLES=[
 # Existing schema/sequence anchors
 ("EPTUSDT","2025-06-30",7),("AI16ZUSDT","2025-06-30",7),
 ("EPTUSDT","2025-07-01",8),("AI16ZUSDT","2025-07-01",8),
 ("ACXUSDT","2025-07-01",8),("1000WHYUSDT","2025-07-01",8),
 # Adjacent hours around the EPT control window and same-date controls
 ("EPTUSDT","2025-06-30",6),("EPTUSDT","2025-06-30",8),
 ("AI16ZUSDT","2025-06-30",6),("AI16ZUSDT","2025-06-30",8),
 ("ACXUSDT","2025-06-30",7),("1000WHYUSDT","2025-06-30",7),
 ("EPTUSDT","2025-07-01",7),("EPTUSDT","2025-07-01",9),
 ("AI16ZUSDT","2025-07-01",7),("AI16ZUSDT","2025-07-01",9),
 ("ACXUSDT","2025-07-01",7),("ACXUSDT","2025-07-01",9),
 ("1000WHYUSDT","2025-07-01",7),("1000WHYUSDT","2025-07-01",9),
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
  # Price-level rows repeat their parent message IDs. Parent identity is
  # the update tuple (U,u,pu), independent of per-level row timestamps/order.
  if not missing:
   snap=df[df.event_type.astype(str)=="snapshot"].copy()
   upd=df[df.event_type.astype(str)=="update"].copy()
   snapkeys=["event_type","event_time","last_update_id"]
   snaps=snap.drop_duplicates(snapkeys,keep="first").sort_values(["event_time","last_update_id"])
   upkeys=["first_update_id","final_update_id","prev_final_update_id"]
   updates=upd.drop_duplicates(upkeys,keep="first").copy()
   for c in ["event_time","transaction_time","received_time","first_update_id","final_update_id","prev_final_update_id"]:
    if c in updates: updates[c]=pd.to_numeric(updates[c],errors="coerce")
   # Exchange event time is the primary chronology; transaction/receive times
   # and IDs are deterministic tie-breakers. Never trust parquet row order.
   updates=updates.sort_values(["event_time","transaction_time","received_time","first_update_id","final_update_id"],kind="mergesort").reset_index(drop=True)
   out["message_counts"]={"snapshot_messages":len(snaps),"update_messages":len(updates),
    "snapshot_id_examples":snaps[snapkeys].head(5).to_dict("records"),
    "duplicate_parent_id_rows_collapsed":int(len(upd)-len(updates))}
   ids=updates[["event_time","transaction_time","received_time","first_update_id","final_update_id","prev_final_update_id"]].dropna(subset=["final_update_id"]).reset_index(drop=True)
   pu_mismatch=0;nonincreasing=0;gap_pairs=[]
   for i in range(1,len(ids)):
    prev_u=ids.loc[i-1,"final_update_id"];pu=ids.loc[i,"prev_final_update_id"]
    if pd.notna(pu) and pu!=prev_u:
     pu_mismatch+=1
     if len(gap_pairs)<8:gap_pairs.append({"prev_u":int(prev_u),"next_pu":int(pu),"next_U":None if pd.isna(ids.loc[i,"first_update_id"]) else int(ids.loc[i,"first_update_id"]),"next_u":int(ids.loc[i,"final_update_id"]),"prev_event_time":int(ids.loc[i-1,"event_time"]),"next_event_time":int(ids.loc[i,"event_time"])})
    if ids.loc[i,"final_update_id"]<=prev_u:nonincreasing+=1
   out["message_sequence"]={"ordering":"event_time, transaction_time, received_time, U, u","messages_with_final_id":len(ids),"adjacent_pu_mismatches":pu_mismatch,
    "nonincreasing_final_id_steps":nonincreasing,"sample_mismatches":gap_pairs}
   # Binance snapshot sync rule: discard buffered events while u < lastUpdateId;
   # the first remaining event must satisfy U <= lastUpdateId <= u. Select by
   # update-ID chronology, not wall-clock timestamp relative to snapshot fetch.
   anchors=[]
   if len(snaps) and len(ids):
    for _,sr in snaps.iterrows():
     sid=pd.to_numeric(pd.Series([sr.last_update_id]),errors="coerce").iloc[0]
     eligible=ids[ids.final_update_id>=sid]
     if len(eligible):
      ev=eligible.iloc[0]
      anchors.append({"snapshot_event_time":int(sr.event_time),"lastUpdateId":int(sid),
       "first_eligible_U":None if pd.isna(ev.first_update_id) else int(ev.first_update_id),
       "first_eligible_u":int(ev.final_update_id),
       "compatible_U_le_id_le_u":bool(ev.first_update_id<=sid<=ev.final_update_id)})
   out["snapshot_anchor"]={"snapshots_checked":len(anchors),"compatible_count":sum(a["compatible_U_le_id_le_u"] for a in anchors),
    "examples":anchors[:8]}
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
  "endpoint":"CryptoHFTData documented v1 download endpoint","message_grouping":"distinct parent update tuples (U,u,pu), sorted by exchange event time with deterministic tie-breakers",
  "sample_count":len(SAMPLES),"results":results}
 Path("pump_l2_provider_probe_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
 print("PROBE_REPORT",json.dumps([{k:v for k,v in r.items() if k not in ("columns","sample_mismatches","snapshot_id_examples")} for r in results],indent=2),flush=True)
if __name__=="__main__":main()
