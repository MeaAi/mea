#!/usr/bin/env python3
"""PUMP-12 hourly prospective shadow collector; frozen signals, no trading."""
import argparse, csv, datetime as dt, json, pathlib, urllib.parse, urllib.request

UTC=dt.timezone.utc
START=dt.datetime(2026,12,6,0,0,tzinfo=UTC)
END=dt.datetime(2027,6,4,0,0,tzinfo=UTC) # exclusive
SYMBOLS=["FUSDT","ZEREBROUSDT","PORTALUSDT","LPTUSDT"]
BASE="https://fapi.binance.com/fapi/v1/klines"
ROOT=pathlib.Path("research/data/pump12")
BAR_FIELDS=["symbol","open_time","open","high","low","close","quote_volume","trades","taker_buy_quote"]
ALERT_FIELDS=["symbol","rule","signal_time","close","drawdown_7d","ret_6h","qv_6h","qv_6h_p95","cooldown_hours"]

def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"PUMP12-shadow/1.0"})
    with urllib.request.urlopen(req,timeout=30) as resp: return json.loads(resp.read().decode())

def fetch(symbol):
    url=BASE+"?"+urllib.parse.urlencode({"symbol":symbol,"interval":"1h","limit":1000})
    now=dt.datetime.now(UTC); out=[]
    for r in get_json(url):
        t=dt.datetime.fromtimestamp(r[0]/1000,UTC)
        close_t=dt.datetime.fromtimestamp(r[6]/1000,UTC)
        if close_t>=now: continue
        out.append({"symbol":symbol,"open_time":t.isoformat(),"open":float(r[1]),
          "high":float(r[2]),"low":float(r[3]),"close":float(r[4]),
          "quote_volume":float(r[7]),"trades":int(r[8]),"taker_buy_quote":float(r[10])})
    return out

def read_csv(path,fields):
    if not path.exists(): return []
    with path.open(newline="") as f: return list(csv.DictReader(f))

def write_csv(path,fields,rows):
    path.parent.mkdir(parents=True,exist_ok=True); tmp=path.with_suffix(".tmp")
    with tmp.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
    tmp.replace(path)

def load_all(kind,fields):
    rows=[]
    for p in sorted((ROOT/kind).glob("*.csv")): rows.extend(read_csv(p,fields))
    return rows

def features(bars):
    bars=sorted(bars,key=lambda x:x["open_time"])
    # CSV-loaded values are strings; normalize before rolling calculations.
    for r in bars:
        for k in ("high","close","quote_volume"): r[k]=float(r[k])
    n=len(bars); q6=[None]*n; p95=[None]*n; dd=[None]*n; r6=[None]*n
    for i in range(n):
        if i>=5: q6[i]=sum(x["quote_volume"] for x in bars[i-5:i+1])
        if i>=6 and bars[i-6]["close"]: r6[i]=bars[i]["close"]/bars[i-6]["close"]-1
        if i>=167:
            peak=max(x["high"] for x in bars[i-167:i+1])
            if peak: dd[i]=bars[i]["close"]/peak-1
        prior=[x for x in q6[max(0,i-720):i] if x is not None]
        if len(prior)>=240:
            prior.sort(); pos=.95*(len(prior)-1); lo=int(pos); hi=min(lo+1,len(prior)-1)
            p95[i]=prior[lo]+(prior[hi]-prior[lo])*(pos-lo)
    return q6,p95,dd,r6

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--dry-run",action="store_true"); args=ap.parse_args()
    now=dt.datetime.now(UTC)
    fetched={s:fetch(s) for s in SYMBOLS}
    if args.dry_run:
        print(json.dumps({"mode":"dry-run","utc_now":now.isoformat(),"symbols":{
          s:{"closed_hour_bars":len(v),"latest_closed_hour":v[-1]["open_time"] if v else None}
          for s,v in fetched.items()},"start_utc":START.isoformat(),"collection_due":now>=START},indent=2)); return
    if now<START: print("PUMP12_WAITING_FOR_START "+START.isoformat()); return
    if now>=END: print("PUMP12_WINDOW_CLOSED"); return

    existing=load_all("hourly",BAR_FIELDS); seen={(r["symbol"],r["open_time"]) for r in existing}
    new=[r for s in SYMBOLS for r in fetched[s] if START<=dt.datetime.fromisoformat(r["open_time"])<END and (r["symbol"],r["open_time"]) not in seen]
    new.sort(key=lambda r:(r["open_time"],r["symbol"]))
    if not new: print("PUMP12_NO_NEW_CLOSED_BARS"); return
    all_alerts=load_all("alerts",ALERT_FIELDS); last={}
    for a in all_alerts:
        key=(a["symbol"],a["rule"]); t=dt.datetime.fromisoformat(a["signal_time"])
        if key not in last or t>last[key]: last[key]=t
    newkeys={(r["symbol"],r["open_time"]) for r in new}; additions=[]
    for sym in SYMBOLS:
        saved=[r for r in existing if r["symbol"]==sym]
        merged={r["open_time"]:r for r in saved+fetched[sym]}
        ordered=sorted(merged.values(),key=lambda r:r["open_time"])
        q6,p95,dd,r6=features(ordered)
        for i,r in enumerate(ordered):
            t=dt.datetime.fromisoformat(r["open_time"])
            if (sym,r["open_time"]) not in newkeys or any(v is None for v in (q6[i],p95[i],dd[i],r6[i])): continue
            rule1=dd[i]<=-.15 and q6[i]>=p95[i]
            rule2=rule1 and -.02<=r6[i]<=.05
            for rule,active in (("decline15_volume_p95",rule1),("decline15_recovery_volume",rule2)):
                key=(sym,rule)
                if active and (key not in last or t-last[key]>=dt.timedelta(hours=24)):
                    additions.append({"symbol":sym,"rule":rule,"signal_time":t.isoformat(),"close":r["close"],
                      "drawdown_7d":dd[i],"ret_6h":r6[i],"qv_6h":q6[i],"qv_6h_p95":p95[i],"cooldown_hours":24})
                    last[key]=t
    for r in new:
        day=dt.datetime.fromisoformat(r["open_time"]).date().isoformat()
        p=ROOT/"hourly"/(day+".csv"); rows=read_csv(p,BAR_FIELDS); rows.append(r); write_csv(p,BAR_FIELDS,rows)
    for r in additions:
        day=dt.datetime.fromisoformat(r["signal_time"]).date().isoformat()
        p=ROOT/"alerts"/(day+".csv"); rows=read_csv(p,ALERT_FIELDS); rows.append(r); write_csv(p,ALERT_FIELDS,rows)
    status={"updated_utc":now.isoformat(),"new_closed_hour_bars":len(new),"new_alerts":len(additions),
      "symbols":SYMBOLS,"start_utc":START.isoformat(),"end_exclusive_utc":END.isoformat(),
      "source":"Binance USD-M Futures public hourly klines; only completed bars","orders_enabled":False}
    ROOT.mkdir(parents=True,exist_ok=True); (ROOT/"collector_status.json").write_text(json.dumps(status,indent=2)+"\\n")
    print("PUMP12_COLLECTED "+json.dumps(status,separators=(",",":")))

if __name__=="__main__": main()
