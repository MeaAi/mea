#!/usr/bin/env python3
"""Range-GET size/availability preflight for frozen PUMP32 L2 feature windows."""
import json,time,urllib.parse,urllib.request
from datetime import datetime,timezone,timedelta
from pathlib import Path
MANIFEST=Path("research/PUMP32_SAMPLE_MANIFEST_2026-12-06.json")
SOURCE_START=datetime(2025,6,28,0,0,tzinfo=timezone.utc)
LEAD=timedelta(hours=6); LOOKBACK=timedelta(hours=48); CAP=100_000_000
BASE="https://api.cryptohftdata.com/download?"
def dt_ms(x):return datetime.fromtimestamp(x/1000,tz=timezone.utc)
def hour_key(symbol,dt):
 dt=dt.astimezone(timezone.utc).replace(minute=0,second=0,microsecond=0)
 return(symbol,dt.strftime("%Y-%m-%d"),dt.hour)
def main():
 m=json.loads(MANIFEST.read_text(encoding="utf-8"));eligible=[];excluded=[]
 for e in m["events"]:
  anchors=[e["event_ts"],*e["controls"]]
  bad=[t for t in anchors if dt_ms(t)-LEAD-LOOKBACK<SOURCE_START]
  if bad:excluded.append({"symbol":e["symbol"],"reason":"required 48h window begins before provider history","anchors_before_source":len(bad)})
  else:eligible.append(e)
 files=set();anchors_report=[]
 for e in eligible:
  for kind,ts in [("event",e["event_ts"]),*[(f"control_{i+1}",t) for i,t in enumerate(e["controls"])] ]:
   a=dt_ms(ts);decision=a-LEAD;start=decision-LOOKBACK
   anchors_report.append({"symbol":e["symbol"],"kind":kind,"anchor":a.isoformat(),"decision_time":decision.isoformat(),"window_start":start.isoformat(),"window_end":(decision-timedelta(hours=1)).isoformat()})
   for n in range(48):files.add(hour_key(e["symbol"],start+timedelta(hours=n)))
 ordered=sorted(files);results=[];total=0
 for i,(sym,day,hour) in enumerate(ordered,1):
  key=f"binance_futures/{day}/{hour:02d}/{sym}_orderbook.parquet"
  url=BASE+urllib.parse.urlencode({"file":key})
  item={"symbol":sym,"date":day,"hour":hour,"key":key}
  try:
   req=urllib.request.Request(url,headers={"User-Agent":"PUMP-L2-range-preflight/1.0","Range":"bytes=0-0"})
   with urllib.request.urlopen(req,timeout=40) as r:
    status=r.status; cr=r.headers.get("Content-Range");cl=r.headers.get("Content-Length")
    if status==206 and cr and "/" in cr:
     size=int(cr.rsplit("/",1)[1]);item.update(status="ok",http_status=status,content_length=size,content_range=cr)
    elif status==200 and cl:
     size=int(cl);item.update(status="range_ignored",http_status=status,content_length=size)
    else:item.update(status="unknown",http_status=status,content_range=cr,content_length=None)
    # Range body should be one byte. Do not read full response if server ignored Range.
    if status==206:r.read(2)
  except Exception as e:item.update(status="error",error=repr(e),http_status=getattr(e,"code",None),content_length=None)
  if item.get("content_length") is not None:total+=item["content_length"]
  results.append(item)
  if i%50==0:print(f"Range progress {i}/{len(ordered)}; known total {total}; errors {sum(x['status'] not in ('ok','range_ignored') for x in results)}",flush=True)
  if i<len(ordered):time.sleep(1.05)
 errors=sum(x["status"] not in ("ok","range_ignored") for x in results)
 report={"source":"CryptoHFTData Binance USD-M Futures Range GET (bytes=0-0)",
 "frozen_manifest":"PUMP32_SAMPLE_MANIFEST_2026-12-06.json","selection_rule":"feature-blind date/provider-history exclusion; exact decision time anchor-6h; 48 completed hourly bars",
 "eligible_event_pairs":len(eligible),"eligible_events":[e["symbol"] for e in eligible],"excluded_event_pairs":excluded,
 "eligible_anchors":len(anchors_report),"unique_symbol_hour_files":len(ordered),"range_get_success":len(results)-errors,
 "errors_or_unknown":errors,"known_compressed_bytes":total,"cap_bytes":CAP,"under_cap":total<=CAP,
 "downloaded_full_files":False,"anchor_windows":anchors_report,"file_results":results}
 Path("pump_l2_frozen_sample_preflight.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
 print(json.dumps({k:v for k,v in report.items() if k not in ("anchor_windows","file_results")},indent=2))
if __name__=="__main__":main()
