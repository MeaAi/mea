#!/usr/bin/env python3
import io,json,heapq,statistics,bisect,zstandard as zstd
from pathlib import Path
from datetime import datetime
import pandas as pd
SRC=Path("source-artifact");RAW=SRC/"pump_l2_frozen_sample_raw"
dl=json.loads((SRC/"pump_l2_frozen_sample_download_report.json").read_text())
manifest=json.loads(Path("research/PUMP32_SAMPLE_MANIFEST_2026-12-06.json").read_text())
D=zstd.ZstdDecompressor()
def to_ms(s): return int(datetime.fromisoformat(s.replace("Z","+00:00")).timestamp()*1000)
def hour_replay(path):
 try: df=pd.read_parquet(io.BytesIO(D.decompress(path.read_bytes())))
 except Exception as e:return {"status":"READ_FAIL","error":repr(e)},[],[]
 need=["event_type","event_time","first_update_id","final_update_id","prev_final_update_id","last_update_id","side","price","quantity"]
 if any(c not in df for c in need):return {"status":"SCHEMA_FAIL"},[],[]
 for c in ["event_time","transaction_time","received_time","first_update_id","final_update_id","prev_final_update_id","last_update_id","price","quantity"]:
  if c in df:df[c]=pd.to_numeric(df[c],errors="coerce")
 sn=df[df.event_type.astype(str)=="snapshot"];up=df[df.event_type.astype(str)=="update"].copy()
 if sn.empty or up.empty:return {"status":"NO_SNAPSHOT"},[],[]
 s=sn.sort_values(["event_time","last_update_id"],kind="mergesort").iloc[0];sid=int(s.last_update_id)
 sr=sn[(sn.event_time==s.event_time)&(sn.last_update_id==s.last_update_id)]
 book={"bid":{},"ask":{}}
 for r in sr.itertuples(index=False):
  side=str(r.side).lower();p=float(r.price);q=float(r.quantity)
  if side in book and p>0 and q>0:book[side][p]=q
 bids,asks=book["bid"],book["ask"];ask_prices=sorted(asks);bh=[-p for p in bids];ah=list(asks);heapq.heapify(bh);heapq.heapify(ah)
 up=up.drop_duplicates(["first_update_id","final_update_id","prev_final_update_id","side","price","quantity"],keep="last")
 sort=["event_time"]+([ "transaction_time"] if "transaction_time" in up else [])+([ "received_time"] if "received_time" in up else [])+["first_update_id","final_update_id"]
 up=up.sort_values(sort,kind="mergesort");msgs=up.drop_duplicates(["first_update_id","final_update_id","prev_final_update_id"]).sort_values(sort,kind="mergesort")
 msgs=msgs[msgs.final_update_id>=sid]
 if msgs.empty:return {"status":"NO_ANCHOR"},[],[]
 f=msgs.iloc[0]
 if not f.first_update_id<=sid<=f.final_update_id:return {"status":"ANCHOR_FAIL"},[],[]
 groups=list(up[up.final_update_id>=sid].groupby(["first_update_id","final_update_id","prev_final_update_id"],sort=False))
 active={};signals=[];mids=[];prev_u=None;prev_mid=None;wall_count=0
 for (U,u,pu),g in groups:
  U,u,pu=int(U),int(u),int(pu)
  if prev_u is not None and pu!=prev_u:return {"status":"PU_BREAK"},[],[]
  prev_u=u
  for r in g.itertuples(index=False):
   side=str(r.side).lower()
   if side not in book:continue
   p=float(r.price);q=float(r.quantity)
   if p<=0:continue
   if q<=0:
    book[side].pop(p,None)
    if side=="ask":
     j=bisect.bisect_left(ask_prices,p)
     if j<len(ask_prices) and ask_prices[j]==p:ask_prices.pop(j)
   else:
    if p not in book[side]:
     if side=="bid":heapq.heappush(bh,-p)
     else:heapq.heappush(ah,p);bisect.insort(ask_prices,p)
    book[side][p]=q
  while bh and -bh[0] not in bids:heapq.heappop(bh)
  while ah and ah[0] not in asks:heapq.heappop(ah)
  if not bh or not ah:continue
  bb,ba=-bh[0],ah[0]
  if ba<=bb:continue
  mid=(bb+ba)/2;t=int(g.event_time.iloc[0]);mids.append((t,mid))
  top=heapq.nsmallest(20,asks);vals=[p*asks[p] for p in top if asks.get(p,0)>0]
  if not vals:continue
  thresh=max(10000,4*statistics.median(vals))
  lo=bisect.bisect_left(ask_prices,mid*1.0015);hi=bisect.bisect_right(ask_prices,mid*1.008)
  for p in ask_prices[lo:hi]:
   q=asks.get(p,0)
   if p*q>=thresh and p*q>=10000 and p not in active:
    active[p]={"q0":q,"seen":t,"pull_t":None,"pull_u":None};wall_count+=1
  for p,st in list(active.items()):
   if t-st["seen"]>180000:active.pop(p,None);continue
   q=asks.get(p,0)
   if q<=.3*st["q0"]:
    if st["pull_t"] is None:st["pull_t"]=t;st["pull_u"]=u
   else:st["pull_t"]=None;st["pull_u"]=None
   if st["pull_t"] is not None and q<=.3*st["q0"] and prev_mid is not None and prev_mid<p<=mid and u>st["pull_u"]:
    signals.append({"time_ms":t,"wall_price":p,"mid":mid,"pull_pct":100*(1-q/st["q0"]),"wall_age_sec":(t-st["seen"])/1000,"pull_to_cross_sec":(t-st["pull_t"])/1000})
    active.pop(p,None)
  prev_mid=mid
 return {"status":"OK","messages":len(groups),"candidate_walls":wall_count,"signals":len(signals)},signals,mids
def main():
 paths=set()
 for w in dl.get("anchor_windows",[]):
  for f in w.get("files",[]):paths.add(RAW/f)
 statuses=[];signals={};mids={}
 for file_index,p in enumerate(sorted(paths),1):
  if not p.exists():statuses.append({"file":str(p),"status":"MISSING"});continue
  sym=p.parent.name;st,ss,mm=hour_replay(p);statuses.append({"file":str(p),**st})
  if st.get("status")=="OK":
   signals.setdefault(sym,[]).extend(ss);mids.setdefault(sym,[]).extend(mm)
  if file_index%50==0:print(f"Replay progress {file_index}/{len(paths)} hours; signals {sum(len(v) for v in signals.values())}",flush=True)
 for sym in mids:mids[sym].sort()
 for sym in signals:signals[sym].sort(key=lambda x:x["time_ms"])
 windows=[]
 for w in dl.get("anchor_windows",[]):
  sym=w["symbol"];a=to_ms(w["window_start"]);b=to_ms(w["window_end"])
  ss=[x for x in signals.get(sym,[]) if a<=x["time_ms"]<=b]
  windows.append({"symbol":sym,"kind":w["kind"],"signal_count":len(ss),"signal_times":[x["time_ms"] for x in ss],"window_start":w["window_start"],"window_end":w["window_end"]})
 sigout=[]
 for sym,ss in signals.items():
  mm=mids.get(sym,[]);tt=[x[0] for x in mm]
  for s in ss:
   i=next((i for i,t in enumerate(tt) if t>=s["time_ms"]),None);row={"symbol":sym,**s}
   fut=[] if i is None else [(t,p) for t,p in mm[i+1:] if t<=s["time_ms"]+3600000]
   if not fut:row["outcome"]="NO_FORWARD_DATA"
   else:
    tp=next((t for t,p in fut if p>=s["mid"]*1.20),None);sl=next((t for t,p in fut if p<=s["mid"]*.90),None)
    row["outcome"]="TP20_FIRST" if tp is not None and (sl is None or tp<sl) else ("SL10_FIRST" if sl is not None and (tp is None or sl<tp) else "NEITHER_60M")
    row["mfe60_pct"]=(max(p for t,p in fut)/s["mid"]-1)*100;row["mae60_pct"]=(min(p for t,p in fut)/s["mid"]-1)*100
   sigout.append(row)
 ev=[x for x in windows if x["kind"]=="event"];co=[x for x in windows if x["kind"].startswith("control")]
 ea=sum(x["signal_count"]>0 for x in ev);ca=sum(x["signal_count"]>0 for x in co)
 counts={k:sum(x.get("outcome")==k for x in sigout) for k in ["TP20_FIRST","SL10_FIRST","NEITHER_60M","NO_FORWARD_DATA"]}
 report={"source_run":47934618156,"source_artifact":16115436998,"manifest_events":len(manifest["events"]),"manifest_controls":sum(len(x["controls"]) for x in manifest["events"]),
 "eligible_events":dl.get("eligible_event_pairs"),"eligible_anchors":dl.get("eligible_anchors"),"unique_hour_files":len(paths),"valid_hour_files":sum(x.get("status")=="OK" for x in statuses),"invalid_or_missing_hour_files":sum(x.get("status")!="OK" for x in statuses),
 "event_windows":len(ev),"events_with_signal":ea,"event_capture":ea/len(ev) if ev else None,"control_windows":len(co),"controls_with_signal":ca,"control_false_alarm":ca/len(co) if co else None,
 "window_precision":ea/(ea+ca) if ea+ca else None,"signals":len(sigout),"outcomes_60m":counts,"tp20_first_rate":counts["TP20_FIRST"]/len(sigout) if sigout else None,
 "windows_detail":windows,"signals_detail":sigout,"hour_diagnostics":statuses}
 Path("pump_l2_pump32_strict_report.json").write_text(json.dumps(report,indent=2))
 print(json.dumps({k:v for k,v in report.items() if k not in ["windows_detail","signals_detail","hour_diagnostics"]},indent=2))
if __name__=="__main__":main()
