import csv,io,json,os,time,urllib.parse,zipfile,xml.etree.ElementTree as ET
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor,as_completed
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
import numpy as np,pandas as pd

BASE="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/"
PREFIX="data/futures/um/monthly/klines/"
MONTHS=pd.period_range("2024-01","2026-10",freq="M").astype(str).tolist()
HORIZONS={"1h":1,"6h":6,"12h":12,"24h":24,"48h":48,"168h":168}
THRESHOLDS=(.2,.5,1.,2.)
def get(url,timeout=60):
    err=None
    for attempt in range(6):
        try:
            with urlopen(Request(url,headers={"User-Agent":"MEAFLOW-PUMP02-MAE/1.0","Connection":"close"}),timeout=timeout) as r:return r.read()
        except HTTPError as e:
            if e.code==404:return None
            err=e
        except (OSError,URLError,TimeoutError) as e:err=e
        time.sleep(min(20,2**attempt))
    raise RuntimeError(f"GET failed: {url}: {err}")
def inventory():
    token=None; found=defaultdict(dict); ns={"s":"http://s3.amazonaws.com/doc/2006-03-01/"}
    while True:
        q={"list-type":"2","prefix":PREFIX,"max-keys":"1000"}
        if token:q["continuation-token"]=token
        root=ET.fromstring(get(BASE+"?"+urllib.parse.urlencode(q),90))
        for obj in root.findall("s:Contents",ns):
            key=obj.findtext("s:Key",default="",namespaces=ns); p=key.split("/")
            if len(p)!=8 or p[6]!="1h" or not key.endswith(".zip"):continue
            st=p[7][:-4]
            if "-1h-" not in st:continue
            sym,month=st.rsplit("-1h-",1)
            if sym.endswith("USDT") and month in MONTHS:found[sym][month]=key
        if root.findtext("s:IsTruncated",default="false",namespaces=ns).lower()!="true":break
        token=root.findtext("s:NextContinuationToken",default="",namespaces=ns)
        if not token:raise RuntimeError("Truncated S3 listing without continuation token")
    return found
def fetch(task):
    sym,month,key=task; raw=get(BASE+urllib.parse.quote(key,safe="/-_."))
    if raw is None:return sym,month,None
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        name=next((x for x in z.namelist() if x.endswith(".csv")),None)
        if not name:return sym,month,None
        rows=list(csv.reader(io.TextIOWrapper(z.open(name),encoding="utf-8")))
    if rows and rows[0][0].lower() in ("open_time","opentime"):rows=rows[1:]
    out=[]
    for r in rows:
        try:out.append((int(r[0]),float(r[2]),float(r[3]),float(r[4]),float(r[5]),float(r[7]),float(r[9])))
        except (ValueError,IndexError):pass
    return sym,month,out
def build_frame(months):
    rows=[r for m in MONTHS if m in months for r in months[m]]
    if not rows:return None
    a=np.asarray(rows,dtype=float);a=a[np.argsort(a[:,0])]
    a=a[np.r_[True,np.diff(a[:,0])>0]]
    ix=pd.to_datetime(a[:,0].astype("int64"),unit="ms",utc=True)
    d=pd.DataFrame({"high":a[:,1],"low":a[:,2],"close":a[:,3],"vol":a[:,4],"qv":a[:,5],"taker":a[:,6]},index=ix)
    d["dd30"]=d.close/d.close.rolling(720,min_periods=480).max()-1
    d["dd60"]=d.close/d.close.rolling(1440,min_periods=960).max()-1
    lr=np.log(d.close/d.close.shift())
    d["rv7pct"]=(lr.rolling(168).std()*np.sqrt(8760)).rolling(4320,min_periods=720).rank(pct=True)
    d["vr"]=d.qv/d.qv.rolling(168).median()
    d["tb"]=d.taker/d.vol.replace(0,np.nan)
    d["r24"]=d.close/d.close.shift(24)-1
    cols=["dd30","dd60","rv7pct","vr","tb","r24"]
    d["watch"]=d[cols].notna().all(axis=1)&(d[["dd30","dd60"]].min(axis=1)<=-.3)&(d.rv7pct<=.25)&(d.vr>=1.25)&(d.tb>=.53)&(d.r24<.15)
    return d
def analyze(sym,months):
    d=build_frame(months)
    if d is None:return []
    w=d.watch.to_numpy(dtype=bool); low=d.low.to_numpy(); close=d.close.to_numpy(); high=d.high.to_numpy()
    idx=d.index; n=len(d); starts=np.flatnonzero(w & ~np.r_[False,w[:-1]])
    # Each contiguous watch run is one signal episode; entry is its first hourly close.
    signals=[]
    for i in starts:
        entry=close[i]
        if not np.isfinite(entry) or entry<=0:continue
        row={"symbol":sym,"ts":int(idx[i].value//1_000_000),"entry":float(entry)}
        for label,h in HORIZONS.items():
            end=min(n,i+h+1)
            if i+1>=end: row[label]=None
            else:
                trough=float(np.min(low[i+1:end]))
                row[label]=(trough/entry-1)*100
        signals.append(row)
    # Mark whether signal onset occurred in the 48h immediately before each pump threshold event.
    linked=set()
    for h in (24,168):
        for th in THRESHOLDS:
            nxt=0
            for i in range(h,n):
                if i<nxt or not np.isfinite(close[i-h]) or high[i] < close[i-h]*(1+th):continue
                left=max(0,i-48)
                linked.update(int(idx[j].value//1_000_000) for j in starts if left<=j<i)
                nxt=i+168
    for row in signals:row["pre_event_48h"]=row["ts"] in linked
    return signals
def stats(rows,split):
    out={}
    for label in HORIZONS:
        vals=np.array([r[label] for r in rows if r[label] is not None and r[label]>=-100],dtype=float)
        if len(vals):
            out[label]={"n":int(len(vals)),"median_mae_pct":round(float(np.median(vals)),4),
                "p75_mae_pct":round(float(np.percentile(vals,75)),4),
                "p90_mae_pct":round(float(np.percentile(vals,90)),4),
                "worst_mae_pct":round(float(np.min(vals)),4),
                "loss_gt_1pct":round(float(np.mean(vals<=-1)*100),2),
                "loss_gt_2pct":round(float(np.mean(vals<=-2)*100),2),
                "loss_gt_3pct":round(float(np.mean(vals<=-3)*100),2),
                "loss_gt_5pct":round(float(np.mean(vals<=-5)*100),2),
                "loss_gt_10pct":round(float(np.mean(vals<=-10)*100),2)}
        else:out[label]={"n":0}
    return out
def main():
    os.makedirs("research-results",exist_ok=True)
    universe=inventory(); symbols=sorted(universe)
    tasks=[(s,m,universe[s][m]) for s in symbols for m in MONTHS if m in universe[s]]
    all_signals=[]; failures=[]; processed=0
    for start in range(0,len(symbols),16):
        batch=symbols[start:start+16]; chosen=set(batch); data=defaultdict(dict)
        batch_tasks=[t for t in tasks if t[0] in chosen]
        with ThreadPoolExecutor(max_workers=12) as pool:
            futures=[pool.submit(fetch,t) for t in batch_tasks]
            for f in as_completed(futures):
                try:
                    s,m,rows=f.result()
                    if rows:data[s][m]=rows
                    else:failures.append([s,m,"empty/404"])
                except Exception as e:failures.append([str(e)])
        for s in batch:
            if s in data:all_signals.extend(analyze(s,data[s]))
        processed+=len(batch)
        print(f"processed {processed}/{len(symbols)} symbols; signals={len(all_signals)}",flush=True)
    oos=[r for r in all_signals if "2026-01-01"<=pd.to_datetime(r["ts"],unit="ms",utc=True).strftime("%Y-%m-%d")<"2026-11-01"]
    dev=[r for r in all_signals if pd.to_datetime(r["ts"],unit="ms",utc=True).strftime("%Y-%m-%d")<"2026-01-01"]
    event=[r for r in all_signals if r["pre_event_48h"]]
    event_oos=[r for r in event if r in oos]
    result={"study":"PUMP-01 signal-episode forward adverse excursion","status":"descriptive_signal_path_not_trade_backtest",
      "signal_definition":"A signal episode starts on the first hourly candle where the unchanged PUMP-01 watch rule turns true; repeated true hours are one episode.",
      "entry_assumption":"Entry at signal candle close; forward trough is minimum low on subsequent hourly candles, excluding entry candle.",
      "universe_symbols":len(symbols),"symbols_processed":processed,"monthly_objects":len(tasks),"failed_files":len(failures),
      "signal_episodes":len(all_signals),"linked_to_pump_event_within_prior_48h":len(event),
      "all":stats(all_signals,"all"),"development_2024_2025":stats(dev,"dev"),
      "oos_2026_01_to_10":stats(oos,"oos"),"event_linked_all":stats(event,"event"),
      "event_linked_oos_2026_01_to_10":stats(event_oos,"event_oos"),
      "signals":all_signals,"failures":failures,
      "limitations":["Descriptive forward low analysis, not a trade backtest.","Signal episodes defined as false-to-true transitions; overlapping distinct episodes are retained.","Entry assumed at hourly close; actual execution may be worse.","No fees, funding, spread, slippage, liquidation, TP/SL path ordering or position sizing.","MAE is price excursion, not leveraged account drawdown. A 3x linear notional approximation is roughly three times the price percentage before costs, but margin mode and liquidation rules matter."]}
    with open("research-results/pump02_signal_mae.json","w") as f:json.dump(result,f)
    print(json.dumps({k:v for k,v in result.items() if k not in ("signals","failures")},indent=2),flush=True)
if __name__=="__main__":main()

# Reproducibility note: this script rebuilds the Binance Vision monthly 1h archive universe.
