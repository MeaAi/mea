#!/usr/bin/env python3
"""Download the frozen, source-available PUMP32 L2 windows to an Actions artifact."""
import json,time,urllib.parse,urllib.request,urllib.error
from datetime import datetime,timezone,timedelta
from pathlib import Path

MANIFEST=Path("research/PUMP32_SAMPLE_MANIFEST_2026-12-06.json")
SOURCE_START=datetime(2025,6,28,0,0,tzinfo=timezone.utc)
BASE="https://api.cryptohftdata.com/download?"
LEAD=timedelta(hours=6); LOOKBACK=timedelta(hours=48); PREHISTORY_HOURS=168
OUT=Path("pump_l2_frozen_sample_raw")

def dt_ms(v): return datetime.fromtimestamp(v/1000,tz=timezone.utc)
def key_for(symbol,dt):
 dt=dt.astimezone(timezone.utc).replace(minute=0,second=0,microsecond=0)
 return (symbol,dt.strftime("%Y-%m-%d"),dt.hour)

def main():
 m=json.loads(MANIFEST.read_text(encoding="utf-8"))
 eligible=[];excluded=[]
 for e in m["events"]:
  anchors=[e["event_ts"],*e["controls"]]
  bad=[x for x in anchors if dt_ms(x)-LEAD-LOOKBACK<SOURCE_START]
  if bad: excluded.append({"symbol":e["symbol"],"anchors_before_source":len(bad)})
  else: eligible.append(e)
 windows=[];files=set(); earliest_by_symbol={}
 for e in eligible:
  for kind,ts in [("event",e["event_ts"]),*[(f"control_{i+1}",x) for i,x in enumerate(e["controls"])] ]:
   anchor=dt_ms(ts); decision=anchor-LEAD; start=decision-LOOKBACK
   hrs=[key_for(e["symbol"],start+timedelta(hours=n)) for n in range(48)]
   files.update(hrs)
   earliest_by_symbol[e["symbol"]]=min(earliest_by_symbol.get(e["symbol"],start),start)
   windows.append({"symbol":e["symbol"],"kind":kind,"anchor":anchor.isoformat(),"decision_time":decision.isoformat(),
    "window_start":start.isoformat(),"window_end":(decision-timedelta(hours=1)).isoformat(),
    "files":[f"{s}/{d}_{h:02d}.parquet.zst" for s,d,h in hrs]})
 for sym,earliest in earliest_by_symbol.items():
  for n in range(PREHISTORY_HOURS,0,-1):
   files.add(key_for(sym,earliest-timedelta(hours=n)))
 OUT.mkdir(parents=True,exist_ok=True)
 results=[];total=0;errors=[]
 for i,(sym,day,hour) in enumerate(sorted(files),1):
  key=f"binance_futures/{day}/{hour:02d}/{sym}_orderbook.parquet"
  url=BASE+urllib.parse.urlencode({"file":key})
  dest=OUT/sym/f"{day}_{hour:02d}.parquet.zst";dest.parent.mkdir(parents=True,exist_ok=True)
  item={"symbol":sym,"date":day,"hour":hour,"key":key,"path":str(dest)}
  for attempt in range(4):
   try:
    req=urllib.request.Request(url,headers={"User-Agent":"PUMP-L2-one-time-full-download/1.0"})
    with urllib.request.urlopen(req,timeout=90) as r:
     body=r.read()
     if r.status!=200: raise RuntimeError(f"HTTP {r.status}")
     dest.write_bytes(body)
     item.update(status="ok",http_status=r.status,bytes=len(body));total+=len(body)
    break
   except Exception as exc:
    item.update(status="error",error=repr(exc))
    if attempt<3: time.sleep(3*(attempt+1))
  if item["status"]!="ok":errors.append(item)
  results.append(item)
  if i%50==0: print(f"Download progress {i}/{len(files)}; compressed bytes {total}; errors {len(errors)}",flush=True)
  if i<len(files):time.sleep(1.05)
 report={"source":"CryptoHFTData Binance USD-M Futures GET",
  "manifest":"PUMP32_SAMPLE_MANIFEST_2026-12-06.json","selection":"feature-blind provider-history eligibility; exact 48h windows at anchor-6h",
  "user_authorized_one_time_cap_waiver":True,"prehistory_hours_per_symbol":PREHISTORY_HOURS,
  "prehistory_symbols":sorted(earliest_by_symbol),"eligible_event_pairs":len(eligible),
  "eligible_symbols":[e["symbol"] for e in eligible],"excluded_pairs":excluded,
  "eligible_anchors":len(windows),"unique_files":len(files),"downloaded_files":sum(x["status"]=="ok" for x in results),
  "error_files":len(errors),"compressed_bytes":total,"full_download":True,
  "anchor_windows":windows,"file_results":results}
 Path("pump_l2_frozen_sample_download_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
 print(json.dumps({k:v for k,v in report.items() if k not in ("anchor_windows","file_results")},indent=2))
 # Preserve partial dataset and report even when some provider objects are unavailable.
 if errors: print(f"{len(errors)} files unavailable; partial dataset and report retained",flush=True)
if __name__=="__main__": main()
