#!/usr/bin/env python3
"""PUMP-12 frozen-rule shadow replay using checksum-verified Binance Vision 1h archives.
Archives are available after UTC day close; this is delayed chronological shadowing, not live alerts.
"""
import argparse,csv,datetime as dt,hashlib,io,json,pathlib,re,time,urllib.error,urllib.request,zipfile
UTC=dt.timezone.utc; START=dt.date(2026,12,6); END=dt.date(2027,6,4); DATA_END=END+dt.timedelta(days=2)
SYMS=["FUSDT","ZEREBROUSDT","PORTALUSDT","LPTUSDT"]
BASE="https://data.binance.vision/data/futures/um/daily/klines"
ROOT=pathlib.Path("research/data/pump12")
BF=["symbol","open_time","open","high","low","close","quote_volume","trades","taker_buy_quote"]
AF=["symbol","rule","signal_time","close","drawdown_7d","ret_6h","qv_6h","qv_6h_p95","cooldown_hours"]
def request(url,method="GET"):
 for attempt in range(4):
  try:
   r=urllib.request.urlopen(urllib.request.Request(url,method=method,headers={"User-Agent":"PUMP12-shadow/1.0"}),timeout=40)
   return r.status,r.headers,r.read()
  except urllib.error.HTTPError as e:
   if e.code==404 or attempt==3:raise
   time.sleep(2**attempt)
  except Exception:
   if attempt==3:raise
   time.sleep(2**attempt)
 raise RuntimeError("request retries exhausted")
def url_for(s,d):
 name=f"{s}-1h-{d.isoformat()}.zip"; return f"{BASE}/{s}/1h/{name}"
def getday(s,d):
 u=url_for(s,d); _,_,zbytes=request(u); _,_,cb=request(u+".CHECKSUM")
 m=re.search(rb"([0-9a-fA-F]{64})",cb)
 if not m or hashlib.sha256(zbytes).hexdigest()!=m.group(1).decode().lower(): raise ValueError(f"checksum failed {s} {d}")
 with zipfile.ZipFile(io.BytesIO(zbytes)) as z:
  names=[x for x in z.namelist() if x.lower().endswith(".csv")]
  if len(names)!=1: raise ValueError(f"bad csv member {s} {d}")
  out=[]
  with z.open(names[0]) as f:
   for a in csv.reader(io.TextIOWrapper(f,encoding="utf-8")):
    if not a or not a[0].isdigit(): continue
    t=dt.datetime.fromtimestamp(int(a[0])/1000,UTC)
    if t.date()!=d or t.minute or t.second: raise ValueError(f"bad hourly timestamp {t}")
    out.append(dict(symbol=s,open_time=t.isoformat(),open=float(a[1]),high=float(a[2]),low=float(a[3]),close=float(a[4]),quote_volume=float(a[7]),trades=int(a[8]),taker_buy_quote=float(a[10])))
 if len(out)<20: raise ValueError(f"short daily archive {s} {d} rows={len(out)}")
 return out,len(zbytes),hashlib.sha256(zbytes).hexdigest()
def read(p,fields):
 if not p.exists(): return []
 with p.open(newline="") as f:return list(csv.DictReader(f))
def write(p,fields,rows):
 p.parent.mkdir(parents=True,exist_ok=True); t=p.with_suffix(".tmp")
 with t.open("w",newline="") as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
 t.replace(p)
def allcsv(kind,fields):
 return [r for p in sorted((ROOT/kind).glob("*.csv")) for r in read(p,fields)]
def feat(rows):
 rows=sorted(rows,key=lambda x:x["open_time"])
 for r in rows:
  for k in ("high","close","quote_volume"):r[k]=float(r[k])
 ts=[dt.datetime.fromisoformat(r["open_time"]) for r in rows]
 n=len(rows);q=[None]*n;p=[None]*n;d=[None]*n;r6=[None]*n
 for i in range(n):
  # Never bridge a missing hourly bar: all short/long features require contiguous timestamps.
  if i>=5 and all(ts[j]-ts[j-1]==dt.timedelta(hours=1) for j in range(i-4,i+1)):
   q[i]=sum(x["quote_volume"] for x in rows[i-5:i+1])
  if i>=6 and all(ts[j]-ts[j-1]==dt.timedelta(hours=1) for j in range(i-5,i+1)):
   r6[i]=rows[i]["close"]/rows[i-6]["close"]-1
  if i>=167 and all(ts[j]-ts[j-1]==dt.timedelta(hours=1) for j in range(i-166,i+1)):
   d[i]=rows[i]["close"]/max(x["high"] for x in rows[i-167:i+1])-1
  cutoff=ts[i]-dt.timedelta(hours=720)
  prev=[q[j] for j in range(i) if q[j] is not None and cutoff<=ts[j]<ts[i]]
  if len(prev)>=240:
   prev.sort();v=.95*(len(prev)-1);lo=int(v);hi=min(lo+1,len(prev)-1);p[i]=prev[lo]+(prev[hi]-prev[lo])*(v-lo)
 return rows,q,p,d,r6
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--dry-run",action="store_true");ap.add_argument("--source-smoke",action="store_true");ap.add_argument("--warmup-smoke",action="store_true");args=ap.parse_args()
 today=dt.datetime.now(UTC).date()
 if args.warmup_smoke:
  d=START-dt.timedelta(days=32);stop=START;count=0;total=0;rowsum=0;missing=[];by_symbol={s:[] for s in SYMS}
  while d<stop:
   for s in SYMS:
    try:
     rows,size,sha=getday(s,d);count+=1;total+=size;rowsum+=len(rows);by_symbol[s]+=rows
    except Exception as e:missing.append({"symbol":s,"date":d.isoformat(),"error":str(e)})
   d+=dt.timedelta(days=1)
  usable={};days_by_symbol={};latest_by_symbol={}
  for s,rs in by_symbol.items():
   _,q,_,_,_=feat(rs);usable[s]=sum(v is not None for v in q)
   dates=sorted({dt.datetime.fromisoformat(r["open_time"]).date().isoformat() for r in rs})
   days_by_symbol[s]=len(dates);latest_by_symbol[s]=dates[-1] if dates else None
  last_warmup_day=(START-dt.timedelta(days=1)).isoformat()
  last_day_missing=any(x["date"]==last_warmup_day for x in missing)
  mode="31-day-fallback" if last_day_missing else "partial-32-day-warmup"
  print(json.dumps({"mode":"warmup-archive-smoke","warmup_policy":mode,"last_warmup_day":last_warmup_day,"archive_count":count,"expected_archives":128,"minute_hour_rows":rowsum,"zip_bytes":total,"missing_or_failed":missing,"calendar_days_available_by_symbol":days_by_symbol,"latest_available_date_by_symbol":latest_by_symbol,"valid_contiguous_6h_windows_by_symbol":usable,"minimum_required_windows_per_symbol":240,"prospective_data_written":False},indent=2))
  insufficient=[s for s,n in usable.items() if n<240]
  if insufficient: raise SystemExit("insufficient usable warmup history for: "+",".join(insufficient))
  return
 if args.source_smoke:
  day=dt.date(2026,12,3);res={};total=0
  for s in SYMS:
   rows,size,sha=getday(s,day);total+=size;res[s]={"rows":len(rows),"zip_bytes":size,"sha256":sha}
  print(json.dumps({"mode":"archive-parser-smoke","date":day.isoformat(),"symbols":res,"total_zip_bytes":total,"prospective_data_written":False},indent=2));return
 if args.dry_run:
  day=today-dt.timedelta(days=2);res={}
  for s in SYMS:
   u=url_for(s,day);_,h,_=request(u,"HEAD");_,hc,_=request(u+".CHECKSUM","HEAD")
   res[s]={"zip_bytes":int(h.get("Content-Length","0")),"checksum_bytes":int(hc.get("Content-Length","0"))}
  print(json.dumps({"mode":"HEAD-only","partition_date":day.isoformat(),"symbols":res,"no_market_bodies_downloaded":True},indent=2));return
 available=min(today-dt.timedelta(days=1),DATA_END-dt.timedelta(days=1))
 if available<START:print("WAITING_FOR_START "+START.isoformat());return
 day=START
 while day<=available and (ROOT/"hourly"/(day.isoformat()+".csv")).exists():day+=dt.timedelta(days=1)
 if day>available:print("NO_MISSING_OBSERVATION_DAY");return
 dp=ROOT/"hourly"/(day.isoformat()+".csv")
 warmp=ROOT/"warmup.csv";warm=read(warmp,BF)
 if not warm:
  d=START-dt.timedelta(days=32);warm=[];man=[];missing=[];total=0
  while d<START:
   for s in SYMS:
    try:
     rows,size,sha=getday(s,d);warm+=rows;total+=size;man.append({"symbol":s,"date":d.isoformat(),"bytes":size,"sha256":sha})
    except Exception as e:missing.append({"symbol":s,"date":d.isoformat(),"error":str(e)})
   d+=dt.timedelta(days=1)
  usable={};days_by_symbol={};latest_by_symbol={}
  for s in SYMS:
   sr=[r for r in warm if r["symbol"]==s]
   _,q,_,_,_=feat(sr);usable[s]=sum(v is not None for v in q)
   dates=sorted({dt.datetime.fromisoformat(r["open_time"]).date().isoformat() for r in sr})
   days_by_symbol[s]=len(dates);latest_by_symbol[s]=dates[-1] if dates else None
  last_warmup_day=(START-dt.timedelta(days=1)).isoformat()
  last_day_missing=any(x["date"]==last_warmup_day for x in missing)
  mode="31-day-fallback" if last_day_missing else "partial-32-day-warmup"
  insufficient=[s for s,n in usable.items() if n<240]
  if insufficient: raise RuntimeError("insufficient usable warmup history for: "+",".join(insufficient))
  write(warmp,BF,warm);(ROOT/"warmup_manifest.json").write_text(json.dumps({"archive_count":len(man),"expected_archives":128,"planned_warmup_days":32,"warmup_policy":mode,"last_warmup_day":last_warmup_day,"zip_bytes":total,"missing_or_failed":missing,"calendar_days_available_by_symbol":days_by_symbol,"latest_available_date_by_symbol":latest_by_symbol,"valid_contiguous_6h_windows_by_symbol":usable,"partial_warmup_allowed":True,"files":man},indent=2)+"\\n")
 daily=[];man=[];total=0
 for s in SYMS:
  rows,size,sha=getday(s,day);daily+=rows;total+=size;man.append({"symbol":s,"date":day.isoformat(),"bytes":size,"sha256":sha})
 write(dp,BF,daily)
 old=allcsv("hourly",BF);alerts=allcsv("alerts",AF);last={}
 for a in alerts:
  k=(a["symbol"],a["rule"]);t=dt.datetime.fromisoformat(a["signal_time"])
  if k not in last or t>last[k]:last[k]=t
 add=[]
 for s in SYMS:
  hist=[x for x in warm if x["symbol"]==s]+[x for x in old if x["symbol"]==s]+[x for x in daily if x["symbol"]==s]
  hist=list({x["open_time"]:x for x in hist}.values()) # de-duplicate; daily rows overwrite any duplicate\n  hist,q,p,d,r6=feat(hist)
  for i,x in enumerate(hist):
   if dt.datetime.fromisoformat(x["open_time"]).date()!=day or day>=END or any(v is None for v in (q[i],p[i],d[i],r6[i])):continue
   a=d[i]<=-.15 and q[i]>=p[i];b=a and -.02<=r6[i]<=.05;t=dt.datetime.fromisoformat(x["open_time"])
   for rule,on in (("decline15_volume_p95",a),("decline15_recovery_volume",b)):
    k=(s,rule)
    if on and (k not in last or t-last[k]>=dt.timedelta(hours=24)):
     add.append(dict(symbol=s,rule=rule,signal_time=t.isoformat(),close=x["close"],drawdown_7d=d[i],ret_6h=r6[i],qv_6h=q[i],qv_6h_p95=p[i],cooldown_hours=24));last[k]=t
 if add:
  pth=ROOT/"alerts"/(day.isoformat()+".csv");write(pth,AF,read(pth,AF)+add)
 (ROOT/"daily_manifest").mkdir(parents=True,exist_ok=True);(ROOT/"daily_manifest"/(day.isoformat()+".json")).write_text(json.dumps(man,indent=2)+"\\n")
 status={"processed_day_utc":day.isoformat(),"hourly_bars":len(daily),"alerts":len(add),"archives_verified":len(man),"daily_zip_bytes":total,"source":"Binance Vision USD-M Futures daily 1h klines","delayed_reconstruction":True,"orders_enabled":False}
 (ROOT/"collector_status.json").write_text(json.dumps(status,indent=2)+"\\n");print("PUMP12 "+json.dumps(status))
if __name__=="__main__":main()
