#!/usr/bin/env python3
"""Estimate source coverage and compressed bytes for 24h pre-window checkpoint scan."""
import json,urllib.parse,urllib.request,urllib.error,time
from datetime import datetime,timezone,timedelta
from pathlib import Path
M=json.loads(Path("research/PUMP32_SAMPLE_MANIFEST_2026-12-06.json").read_text())
SOURCE=datetime(2025,6,28,tzinfo=timezone.utc); BASE="https://api.cryptohftdata.com/download?"
def dt(ms): return datetime.fromtimestamp(ms/1000,tz=timezone.utc)
def key(sym,t):
 t=t.replace(minute=0,second=0,microsecond=0)
 return (sym,t.strftime("%Y-%m-%d"),t.hour)
def main():
 syms={}
 for e in M["events"]:
  ts=[e["event_ts"],*e["controls"]]
  if any(dt(x)-timedelta(hours=54)<SOURCE for x in ts): continue
  earliest=min(dt(x)-timedelta(hours=54) for x in ts)
  syms[e["symbol"]]=earliest
 files=set()
 for sym,earliest in syms.items():
  for n in range(24,0,-1): files.add(key(sym,earliest-timedelta(hours=n)))
 results=[];total=0;unknown=0;missing=0
 for i,(sym,day,hour) in enumerate(sorted(files),1):
  keyname=f"binance_futures/{day}/{hour:02d}/{sym}_orderbook.parquet"
  url=BASE+urllib.parse.urlencode({"file":keyname})
  item={"symbol":sym,"date":day,"hour":hour,"key":keyname}
  try:
   req=urllib.request.Request(url,headers={"User-Agent":"PUMP-L2-checkpoint-byte-scan/1.0","Range":"bytes=0-0"})
   with urllib.request.urlopen(req,timeout=45) as r:
    cr=r.headers.get("Content-Range","")
    if r.status==206 and "/" in cr:
     size=int(cr.rsplit("/",1)[1]);item.update(status="available",bytes=size);total+=size
    elif r.status==200:
     item.update(status="range_ignored",bytes=None);unknown+=1
    else:item.update(status=f"http_{r.status}",bytes=None);unknown+=1
  except urllib.error.HTTPError as e:
   item.update(status=f"http_{e.code}",bytes=0)
   if e.code==404:missing+=1
   else:unknown+=1
  except Exception as e:item.update(status="error",error=repr(e),bytes=None);unknown+=1
  results.append(item)
  if i%50==0:print(f"probe {i}/{len(files)} known_bytes={total} unknown={unknown}",flush=True)
  if i<len(files):time.sleep(.25)
 out={"scan_hours_before_earliest_window":24,"symbols":len(syms),"unique_files":len(files),
 "known_available_bytes":total,"known_available_MB":round(total/1e6,3),"missing_404":missing,
 "unknown_size_or_errors":unknown,"within_100MB_known_size":total<100_000_000 and unknown==0,"files":results}
 Path("pump_l2_precheckpoint_24h_size_scan.json").write_text(json.dumps(out,indent=2))
 print(json.dumps({k:v for k,v in out.items() if k!="files"},indent=2))
if __name__=="__main__":main()
