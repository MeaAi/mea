import csv,io,json,math,os,random,time,zipfile,urllib.parse,xml.etree.ElementTree as ET
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor,as_completed
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
import numpy as np,pandas as pd
BASE="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/"
P="data/futures/um/monthly/klines/"; MONTHS=pd.period_range("2024-01","2026-10",freq="M").astype(str).tolist()
TH=[.2,.5,1.,2.]; HS={"24h":24,"7d":168}
def get(u,t=60):
 e=None
 for n in range(6):
  try:
   with urlopen(Request(u,headers={"User-Agent":"MEAFLOW-PUMP02/1.0","Connection":"close"}),timeout=t) as r:return r.read()
  except HTTPError as x:
   if x.code==404:return None
   e=x
  except (OSError,URLError,TimeoutError) as x:e=x
  time.sleep(min(20,2**n))
 raise RuntimeError(f"GET failed {u}: {e}")
def listing():
 tok=None; ks=defaultdict(dict); ns={"s":"http://s3.amazonaws.com/doc/2006-03-01/"}
 while 1:
  q={"list-type":"2","prefix":P,"max-keys":"1000"}
  if tok:q["continuation-token"]=tok
  root=ET.fromstring(get(BASE+"?"+urllib.parse.urlencode(q),90))
  for o in root.findall("s:Contents",ns):
   k=o.findtext("s:Key",default="",namespaces=ns);p=k.split()
   p=k.split("/")
   if len(p)!=8 or p[6]!="1h" or not k.endswith(".zip"):continue
   st=p[7][:-4]
   if "-1h-" not in st:continue
   s,m=st.rsplit("-1h-",1)
   if s.endswith("USDT") and m in MONTHS:ks[s][m]=k
  if root.findtext("s:IsTruncated",default="false",namespaces=ns).lower()!="true":break
  tok=root.findtext("s:NextContinuationToken",default="",namespaces=ns)
  if not tok:raise RuntimeError("S3 truncated without token")
 return ks
def fetch(task):
 s,m,k=task; raw=get(BASE+urllib.parse.quote(k,safe="/-_."))
 if raw is None:return s,m,None
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  n=next((n for n in z.namelist() if n.endswith(".csv")),None)
  if not n:return s,m,None
  rows=list(csv.reader(io.TextIOWrapper(z.open(n),encoding="utf-8")))
 if rows and rows[0][0].lower() in ("open_time","opentime"):rows=rows[1:]
 out=[]
 for r in rows:
  try:out.append((int(r[0]),float(r[2]),float(r[3]),float(r[4]),float(r[5]),float(r[7]),float(r[9])))
  except (ValueError,IndexError):pass
 return s,m,out
def features(d):
 d["dd30"]=d.close/d.close.rolling(720,min_periods=480).max()-1
 d["dd60"]=d.close/d.close.rolling(1440,min_periods=960).max()-1
 lr=np.log(d.close/d.close.shift())
 d["rv7pct"]=(lr.rolling(168).std()*np.sqrt(8760)).rolling(4320,min_periods=720).rank(pct=True)
 d["vr"]=d.qv/d.qv.rolling(168).median();d["tb"]=d.taker/d.vol.replace(0,np.nan);d["r24"]=d.close/d.close.shift(24)-1
 cols=["dd30","dd60","rv7pct","vr","tb","r24"]
 d["watch"]=d[cols].notna().all(axis=1)&(d[["dd30","dd60"]].min(axis=1)<=-.3)&(d.rv7pct<=.25)&(d.vr>=1.25)&(d.tb>=.53)&(d.r24<.15)
 return d
def bucket(v,edges):return int(np.digitize([v],edges)[0]) if np.isfinite(v) else None
def analyze(s,months):
 rows=[r for m in MONTHS if m in months for r in months[m]]
 if not rows:return [],[],{"rows":0}
 a=np.asarray(rows,dtype=float);a=a[np.argsort(a[:,0])];a=a[np.r_[True,np.diff(a[:,0])>0]]
 ix=pd.to_datetime(a[:,0].astype("int64"),unit="ms",utc=True)
 d=pd.DataFrame({"high":a[:,1],"low":a[:,2],"close":a[:,3],"vol":a[:,4],"qv":a[:,5],"taker":a[:,6]},index=ix);d=features(d)
 ev=[]
 for hn,h in HS.items():
  ref=np.full(len(d),np.nan);ref[h:]=d.close.to_numpy()[:-h]
  for th in TH:
   nxt=0
   for i in range(h,len(d)):
    if i<nxt or not np.isfinite(ref[i]) or d.high.iloc[i]<ref[i]*(1+th):continue
    ev.append((hn,th,i,int(ix[i].value//1e6),str(ix[i].to_period("Q"))));nxt=i+168
 dd=np.minimum(d.dd30.to_numpy(),d.dd60.to_numpy());vr=d.vr.to_numpy()
 good=np.flatnonzero(d[["dd30","dd60","vr","watch"]].notna().all(axis=1).to_numpy())
 mask=np.zeros(len(d),bool)
 for _,_,i,_,_ in ev:mask[max(0,i-168):min(len(d),i+169)]=1
 pool=[j for j in good if not mask[j]];events=[];controls=[]
 for hn,th,i,ts,q in ev:
  db=bucket(dd[i],[-.6,-.45,-.3,-.15,0]);vb=bucket(np.log(max(vr[i],1e-12)),[-1,0,.5,1,2])
  same=[j for j in pool if str(ix[j].to_period("Q"))==q and bucket(dd[j],[-.6,-.45,-.3,-.15,0])==db and bucket(np.log(max(vr[j],1e-12)),[-1,0,.5,1,2])==vb]
  rng=random.Random(f"{s}:{ts}:{hn}:{th}");chosen=rng.sample(same,min(5,len(same))) if same else []
  w=bool(d.watch.iloc[max(0,i-48):i].any()) if i>=48 else False
  events.append({"symbol":s,"h":hn,"th":th,"ts":ts,"q":q,"watch":w,"nc":len(chosen)})
  for j in chosen:controls.append({"symbol":s,"h":hn,"th":th,"ts":int(ix[j].value//1e6),"event_ts":ts,"q":q,"watch":bool(d.watch.iloc[max(0,j-48):j].any()) if j>=48 else False})
 return events,controls,{"rows":len(d),"first":str(ix.min()),"last":str(ix.max()),"monthly_files":len(months)}
def main():
 os.makedirs("research-results",exist_ok=True);ks=listing();syms=sorted(ks);tasks=[(s,m,ks[s][m]) for s in syms for m in MONTHS if m in ks[s]]
 E=[];C=[];cov={};fail=[]
 for start in range(0,len(syms),16):
  batch=syms[start:start+16];bset=set(batch);data=defaultdict(dict);tsks=[t for t in tasks if t[0] in bset]
  with ThreadPoolExecutor(max_workers=12) as ex:
   fs=[ex.submit(fetch,t) for t in tsks]
   for n,f in enumerate(as_completed(fs),1):
    try:
     s,m,r=f.result()
     if r:data[s][m]=r
     else:fail.append([s,m,"empty/404"])
    except Exception as e:fail.append([str(e)])
    if n%100==0:print(f"files {start+len(batch)}/{len(syms)} symbols, {n}/{len(tsks)} batch",flush=True)
  for s in batch:
   if s in data:
    e,c,v=analyze(s,data[s]);E+=e;C+=c;cov[s]=v
  del data
  print(f"processed {min(start+16,len(syms))}/{len(syms)}; events {len(E)} controls {len(C)}",flush=True)
 summ={}
 for split,lo,hi in [("dev","2024-01-01","2026-01-01"),("oos26","2026-01-01","2026-11-01"),("all","2024-01-01","2026-11-01")]:
  for h in HS:
   for th in TH:
    e=[x for x in E if x["h"]==h and x["th"]==th and lo<=pd.to_datetime(x["ts"],unit="ms",utc=True).strftime("%Y-%m-%d")<hi]
    ids={x["ts"] for x in e};c=[x for x in C if x["h"]==h and x["th"]==th and x["event_ts"] in ids]
    ew=sum(x["watch"] for x in e);cw=sum(x["watch"] for x in c);er=ew/len(e) if e else None;cr=cw/len(c) if c else None
    summ[f"{split}_{h}_{int(th*100)}"]={"events":len(e),"event_watch48":ew,"event_rate":er,"controls":len(c),"control_watch48":cw,"control_rate":cr,"rate_ratio":er/cr if er is not None and cr else None,"unmatched":sum(x["nc"]==0 for x in e)}
 result={"study":"PUMP-02 historical USDT universe matched-control event study","status":"descriptive_not_trade_backtest","period":"2024-01..2026-10","universe_symbols":len(syms),"symbols_downloaded":len(cov),"monthly_files":len(tasks),"failed_files":len(fail),"watch_rule":"PUMP-01 unchanged; DD30 or DD60 <= -30%, 7d RV percentile <=25%, quote volume >=1.25x 168h median, taker buy ratio >=0.53, completed 24h return <15%.","event_rule":"first hourly high crossing +20/+50/+100/+200% vs close 24h/168h earlier; 168h cooldown","controls":"up to five deterministic same-symbol/same-quarter non-event controls matched by DD and quote-volume buckets; controls outside +/-168h event windows","summary":summ,"events":E,"controls_data":C,"coverage":cov,"failures":fail,"limitations":["Mechanical threshold-crossing labels, not curated pump episodes.","Observational matched rates; no clustered confidence intervals.","Prior-48h signal presence is not executable lead-time or PnL.","No fees, funding, spread, depth, fills or sizing."]}
 with open("research-results/pump02_event_controls.json","w") as f:json.dump(result,f)
 print(json.dumps({"downloaded_symbols":len(cov),"failed_files":len(fail),"summary":summ},indent=2),flush=True)
if __name__=="__main__":main()
