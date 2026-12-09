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


def replay_frozen_wall(sym,day,hours):
 """Replay the frozen ask-wall pull-through rule from the first valid snapshot.
    Outcomes are measured on subsequent L2 mid updates; this is not candle execution simulation."""
 import heapq, statistics
 frames=[]
 for hh in hours:
  p=OUT/f"{sym}_{day}_{hh:02d}.parquet"
  if p.exists():
   q=pd.read_parquet(p)
   q["source_hour"]=hh
   frames.append(q)
 if not frames: return {"symbol":sym,"date":day,"status":"NO_FILES"}
 df=pd.concat(frames,ignore_index=True)
 sn=df[df.event_type.astype(str)=="snapshot"].copy()
 up=df[df.event_type.astype(str)=="update"].copy()
 if sn.empty or up.empty: return {"symbol":sym,"date":day,"status":"NO_SNAPSHOT_OR_UPDATES"}
 for c in ["event_time","transaction_time","received_time","first_update_id","final_update_id","prev_final_update_id","last_update_id","price","quantity"]:
  if c in sn: sn[c]=pd.to_numeric(sn[c],errors="coerce")
  if c in up: up[c]=pd.to_numeric(up[c],errors="coerce")
 sk=["event_type","event_time","last_update_id"]
 snap=sn.sort_values(["event_time","last_update_id"],kind="mergesort").iloc[0]
 snap_rows=sn[(sn.event_time==snap.event_time)&(sn.last_update_id==snap.last_update_id)].copy()
 sid=int(snap.last_update_id)
 book={"bid":{},"ask":{}}
 for r in snap_rows.itertuples(index=False):
  side=str(r.side).lower(); price=float(r.price); qty=float(r.quantity)
  if side in book and price>0 and qty>0: book[side][price]=qty
 bids=book["bid"]; asks=book["ask"]
 bid_heap=[-p for p in bids]; ask_heap=list(asks.keys()); heapq.heapify(bid_heap); heapq.heapify(ask_heap)
 large_asks={p for p,q in asks.items() if p*q>=10000.0}
 up=up.drop_duplicates(["first_update_id","final_update_id","prev_final_update_id","side","price","quantity"],keep="last")
 up=up.sort_values(["event_time","transaction_time","received_time","first_update_id","final_update_id"],kind="mergesort")
 up=up[up.final_update_id>=sid]
 if up.empty: return {"symbol":sym,"date":day,"status":"NO_ANCHORED_UPDATES","snapshot_id":sid}
 first=up.iloc[0]
 anchor_ok=bool(first.first_update_id<=sid<=first.final_update_id)
 if not anchor_ok: return {"symbol":sym,"date":day,"status":"ANCHOR_FAIL","snapshot_id":sid,"first_U":int(first.first_update_id),"first_u":int(first.final_update_id)}
 groups=list(up.groupby(["first_update_id","final_update_id","prev_final_update_id"],sort=False))
 active={}
 mids=[]
 signals=[]
 candidate_count=0
 empty_book_skips=0; crossed_book_skips=0
 prev_u=None
 previous_mid=None
 for (U,u,pu),g in groups:
  U=int(U);u=int(u);pu=int(pu)
  if prev_u is not None and pu!=prev_u:
   return {"symbol":sym,"date":day,"status":"SEQUENCE_BREAK_DURING_REPLAY","prev_u":prev_u,"next_pu":pu}
  prev_u=u
  changed_asks=[]
  for r in g.itertuples(index=False):
   side=str(r.side).lower()
   if side not in book: continue
   p=float(r.price);q=float(r.quantity)
   if p<=0: continue
   if q<=0:
    book[side].pop(p,None)
    if side=="ask": large_asks.discard(p)
   else:
    if p not in book[side]:
     if side=="bid": heapq.heappush(bid_heap,-p)
     else: heapq.heappush(ask_heap,p)
    book[side][p]=q
    if side=="ask":
     if p*q>=10000.0: large_asks.add(p)
     else: large_asks.discard(p)
   if side=="ask": changed_asks.append(p)
  while bid_heap and -bid_heap[0] not in bids: heapq.heappop(bid_heap)
  while ask_heap and ask_heap[0] not in asks: heapq.heappop(ask_heap)
  if not bid_heap or not ask_heap:
   empty_book_skips+=1; continue
  best_bid=-bid_heap[0]; best_ask=ask_heap[0]
  if best_bid<=0 or best_ask<=0 or best_ask<=best_bid:
   crossed_book_skips+=1; continue
  mid=(best_bid+best_ask)/2.0
  t=int(g.event_time.iloc[0])
  mids.append((t,mid))
  top_asks=heapq.nsmallest(20,asks.keys())
  if not top_asks: continue
  top_not=[p*asks[p] for p in top_asks if p in asks and asks[p]>0]
  if not top_not: continue
  med=statistics.median(top_not)
  threshold=max(10000.0,4.0*med)
  # Candidate wall levels are re-evaluated against the frozen 0.15%-0.80% band.
  for p in list(large_asks):
   q=asks.get(p,0.0)
   if q>0 and mid*1.0015<=p<=mid*1.008 and p*q>=threshold and p not in active:
    active[p]={"base_qty":q,"first_seen":t,"pulled_at":None,"pulled_u":None}
    candidate_count+=1
  for p,st in list(active.items()):
   if t-st["first_seen"]>180000:
    active.pop(p,None); continue
   q=asks.get(p,0.0)
   if q<=st["base_qty"]*0.30:
    if st["pulled_at"] is None:
     st["pulled_at"]=t; st["pulled_u"]=u
   else:
    st["pulled_at"]=None; st["pulled_u"]=None
   if st["pulled_at"] is not None and q<=st["base_qty"]*0.30 and previous_mid is not None and previous_mid<p<=mid and u>st["pulled_u"]:
    signals.append({"time_ms":t,"wall_price":p,"mid_at_signal":mid,"initial_qty":st["base_qty"],"remaining_qty":q,
      "pull_pct":100.0*(1.0-q/st["base_qty"]),"wall_age_sec":(t-st["first_seen"])/1000.0,
      "pull_to_cross_sec":(t-st["pulled_at"])/1000.0,"pull_update_id":st["pulled_u"],"cross_update_id":u})
    active.pop(p,None)
  previous_mid=mid
 # Evaluate first-touch +10% / -10% and MFE/MAE on available L2 mids for 30m and 60m.
 outcomes=[]
 times=[x[0] for x in mids]
 prices=[x[1] for x in mids]
 for s in signals:
  idx=next((i for i,(tt,_) in enumerate(mids) if tt>=s["time_ms"]),None)
  row=dict(s)
  for horizon in (30,60):
   if idx is None: row[f"{horizon}m_status"]="NO_POST_SIGNAL_DATA"; continue
   end=s["time_ms"]+horizon*60000
   fut=[p for tt,p in mids[idx+1:] if tt<=end]
   if not fut:
    row[f"{horizon}m_status"]="INCOMPLETE"; continue
   entry=s["mid_at_signal"]
   hi=max(fut);lo=min(fut)
   row[f"{horizon}m_mfe_pct"]=(hi/entry-1)*100
   row[f"{horizon}m_mae_pct"]=(lo/entry-1)*100
   path=[(tt,p) for tt,p in mids[idx+1:] if tt<=end]
   tp=next((tt for tt,p in path if p>=entry*1.10),None)
   sl=next((tt for tt,p in path if p<=entry*0.90),None)
   if tp is not None and (sl is None or tp<sl): label="TP10_FIRST"
   elif sl is not None and (tp is None or sl<tp): label="SL10_FIRST"
   elif tp is not None and sl is not None and tp==sl: label="SAME_UPDATE"
   else: label="NEITHER"
   row[f"{horizon}m_first_touch"]=label
   row[f"{horizon}m_observations"]=len(fut)
  outcomes.append(row)
 complete30=[x for x in outcomes if x.get("30m_status")!="INCOMPLETE" and "30m_first_touch" in x]
 complete60=[x for x in outcomes if x.get("60m_status")!="INCOMPLETE" and "60m_first_touch" in x]
 def summary(arr,h):
  return {"n":len(arr),"tp10_first":sum(x[f"{h}m_first_touch"]=="TP10_FIRST" for x in arr),
   "sl10_first":sum(x[f"{h}m_first_touch"]=="SL10_FIRST" for x in arr),
   "neither":sum(x[f"{h}m_first_touch"]=="NEITHER" for x in arr),
   "same_update":sum(x[f"{h}m_first_touch"]=="SAME_UPDATE" for x in arr),
   "median_mfe_pct":statistics.median([x[f"{h}m_mfe_pct"] for x in arr]) if arr else None,
   "median_mae_pct":statistics.median([x[f"{h}m_mae_pct"] for x in arr]) if arr else None}
 return {"symbol":sym,"date":day,"hours":hours,"status":"REPLAYED","snapshot_event_time":int(snap.event_time),
  "snapshot_last_update_id":sid,"snapshot_rows":len(snap_rows),"update_messages_replayed":len(groups),
  "anchor_pass":anchor_ok,"candidate_wall_instances":candidate_count,"signals":len(signals),
  "signals_detail":outcomes,"outcomes_30m":summary(complete30,30),"outcomes_60m":summary(complete60,60),
  "mid_observations":len(mids),"empty_book_skips":empty_book_skips,"crossed_book_skips":crossed_book_skips,"replay_start_ms":mids[0][0] if mids else None,"replay_end_ms":mids[-1][0] if mids else None}

def main():
 results=[]
 for i,s in enumerate(SAMPLES):
  results.append(probe(*s))
  if i+1<len(SAMPLES):time.sleep(1.1)
 # Verify continuity across every sampled adjacent-hour boundary per symbol/date.
 grouped={}
 for sym,day,hour in SAMPLES:
  grouped.setdefault((sym,day),[]).append(hour)
 boundary_checks=[]
 for (sym,day),hours in sorted(grouped.items()):
  hours=sorted(set(hours))
  for h0,h1 in zip(hours,hours[1:]):
   if h1!=h0+1: continue
   frames=[]
   for hh in (h0,h1):
    p=OUT/f"{sym}_{day}_{hh:02d}.parquet"
    if not p.exists():
     frames.append(None); continue
    q=pd.read_parquet(p)
    if "event_type" not in q or "final_update_id" not in q:
     frames.append(None); continue
    u=q[q.event_type.astype(str)=="update"].drop_duplicates(["first_update_id","final_update_id","prev_final_update_id"],keep="first").copy()
    for c in ["event_time","transaction_time","received_time","first_update_id","final_update_id","prev_final_update_id"]:
     if c in u: u[c]=pd.to_numeric(u[c],errors="coerce")
    u=u.sort_values(["event_time","transaction_time","received_time","first_update_id","final_update_id"],kind="mergesort").reset_index(drop=True)
    frames.append(u)
   if any(x is None or len(x)==0 for x in frames):
    boundary_checks.append({"symbol":sym,"date":day,"from_hour":h0,"to_hour":h1,"status":"NOT_CHECKED","reason":"missing file or no update messages"})
    continue
   left,right=frames
   prev=left.iloc[-1]; nxt=right.iloc[0]
   pu_match=bool(nxt.prev_final_update_id==prev.final_update_id)
   boundary_checks.append({"symbol":sym,"date":day,"from_hour":h0,"to_hour":h1,
    "status":"PASS" if pu_match else "MISMATCH","previous_last_u":int(prev.final_update_id),
    "next_first_pu":int(nxt.prev_final_update_id),"next_first_U":int(nxt.first_update_id),
    "next_first_u":int(nxt.final_update_id),"previous_event_time":int(prev.event_time),
    "next_event_time":int(nxt.event_time),"pu_matches_previous_u":pu_match})
 # Frozen ask-wall strategy replay only on snapshot-anchored June 30 ranges.
 replay_specs=[("EPTUSDT","2025-06-30",[6,7,8]),("AI16ZUSDT","2025-06-30",[6,7,8]),
  ("ACXUSDT","2025-06-30",[7]),("1000WHYUSDT","2025-06-30",[7])]
 wall_replays=[replay_frozen_wall(*spec) for spec in replay_specs]
 report={"purpose":"provider schema, message-level continuity, and frozen ask-wall L2 replay",
  "frozen_wall_replays":wall_replays,
  "cross_hour_boundary_checks":boundary_checks,
  "cross_hour_boundary_summary":{"checked":len([x for x in boundary_checks if x["status"]!="NOT_CHECKED"]),
   "pass":sum(x["status"]=="PASS" for x in boundary_checks),
   "mismatch":sum(x["status"]=="MISMATCH" for x in boundary_checks),
   "not_checked":sum(x["status"]=="NOT_CHECKED" for x in boundary_checks)},
  "endpoint":"CryptoHFTData documented v1 download endpoint","message_grouping":"distinct parent update tuples (U,u,pu), sorted by exchange event time with deterministic tie-breakers",
  "sample_count":len(SAMPLES),"results":results}
 Path("pump_l2_provider_probe_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
 print("PROBE_REPORT",json.dumps([{k:v for k,v in r.items() if k not in ("columns","sample_mismatches","snapshot_id_examples")} for r in results],indent=2),flush=True)
if __name__=="__main__":main()
