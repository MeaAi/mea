#!/usr/bin/env python3
"""PUMP51: reproduce literature-style aggTrades microstructure features on frozen PUMP24-PUMP27 anchors."""
import concurrent.futures, csv, hashlib, io, json, math, urllib.request, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import roc_auc_score, average_precision_score, precision_score, recall_score, confusion_matrix
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.pipeline import make_pipeline

ROOT=Path("/tmp/pump51")
RAW=ROOT/"raw"; RAW.mkdir(parents=True,exist_ok=True)
CAP=100_000_000
HEAD=pd.read_csv(ROOT/"head_audit.csv")
ANCH=pd.read_csv(ROOT/"anchors.csv")
assert len(ANCH)==144 and (ANCH.kind=="event").sum()==24 and (ANCH.kind=="control").sum()==120
assert len(HEAD)==128 and (HEAD.status.astype(str)=="200").all() and HEAD.bytes.notna().all()
assert int(HEAD.bytes.sum())==90_688_921 and int(HEAD.bytes.sum())<=CAP
ANCH["decision_time_utc"]=pd.to_datetime(ANCH.decision_time_utc,utc=True)
ANCH["y"]=(ANCH.kind=="event").astype(int)

def fetch_one(r):
    url=r.url
    req=urllib.request.Request(url,headers={"User-Agent":"PUMP51-microstructure-research"})
    with urllib.request.urlopen(req,timeout=90) as resp: data=resp.read()
    expected=int(r.bytes)
    if len(data)!=expected: raise RuntimeError(f"size mismatch {r.symbol} {r.date}: {len(data)} != {expected}")
    cu=urllib.request.Request(url+".CHECKSUM",headers={"User-Agent":"PUMP51-microstructure-research"})
    with urllib.request.urlopen(cu,timeout=45) as resp: checksum=resp.read().decode("utf-8","replace").strip()
    sha=hashlib.sha256(data).hexdigest()
    if not checksum or checksum.split()[0].lower()!=sha: raise RuntimeError(f"SHA256 sidecar mismatch {r.symbol} {r.date}")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        bad=z.testzip()
        if bad: raise RuntimeError(f"ZIP CRC failure {r.symbol} {r.date}: {bad}")
        member=next(n for n in z.namelist() if n.lower().endswith(".csv"))
        with z.open(member) as f:
            d=pd.read_csv(f,header=None,names=["agg_id","price","qty","first_id","last_id","transact_ms","buyer_maker"],usecols=[0,1,2,3,4,5,6])
    for c in ["price","qty","transact_ms"]: d[c]=pd.to_numeric(d[c],errors="coerce")
    d=d.dropna(subset=["price","qty","transact_ms"])
    d["transact_ms"]=d.transact_ms.astype("int64")
    d["quote"]=d.price*d.qty
    maker=d.buyer_maker.astype(str).str.lower().isin(["true","1"])
    d["side"]=np.where(maker,"sell","buy")
    return (r.symbol,r.date,d[["price","qty","transact_ms","quote","side"]],len(data),sha)

manifest=HEAD.sort_values(["symbol","date"]).itertuples(index=False)
frames={}; checks=[]; downloaded=0
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    for i,res in enumerate(pool.map(fetch_one,manifest),1):
        sym,day,d,n,sha=res
        frames.setdefault(sym,[]).append(d)
        checks.append({"symbol":sym,"date":day,"bytes":n,"sha256":sha,"sha256_sidecar":"PASS","zip_crc":"PASS"})
        downloaded+=n
        if i%16==0: print(f"verified {i}/128 archives")
symbol_data={}
for sym,parts in frames.items():
    x=pd.concat(parts,ignore_index=True).sort_values("transact_ms")
    x["time"]=pd.to_datetime(x.transact_ms,unit="ms",utc=True)
    symbol_data[sym]=x

def make_features(x, decision, chunk_ms, window_ms, prefix):
    start=decision-pd.Timedelta(milliseconds=window_ms)
    a=int(start.value//1_000_000); b=int(decision.value//1_000_000)
    w=x[(x.transact_ms>=a)&(x.transact_ms<b)].copy()
    n_chunks=window_ms//chunk_ms
    if len(w)<2: raise RuntimeError(f"insufficient trades for {prefix} at {decision}")
    w["chunk"]=((w.transact_ms-a)//chunk_ms).astype("int64")
    base=w.groupby("chunk").agg(
        trade_count=("qty","size"),trade_qty=("qty","sum"),quote_volume=("quote","sum"),
        close=("price","last"),high=("price","max"),low=("price","min"))
    base=base.reindex(range(n_chunks))
    counts=base[["trade_count","trade_qty","quote_volume"]].fillna(0)
    active=base.dropna(subset=["close"])
    # Binance aggTrades do not expose original order IDs. Same-ms + same-aggressor >=2 rows is a proxy only.
    rush=w.groupby(["transact_ms","side"]).agg(n=("quote","size"),q=("quote","sum")).reset_index()
    rush=rush[rush.n>=2]
    if len(rush):
        rush["chunk"]=((rush.transact_ms-a)//chunk_ms).astype("int64")
        rq=rush.groupby("chunk").agg(rush_quote=("q","sum"),rush_clusters=("n","size"))
        buy=rush[rush.side=="buy"].groupby("chunk").q.sum().rename("rush_buy_quote")
        sell=rush[rush.side=="sell"].groupby("chunk").q.sum().rename("rush_sell_quote")
        rq=rq.join(buy).join(sell)
    else:
        rq=pd.DataFrame(columns=["rush_quote","rush_clusters","rush_buy_quote","rush_sell_quote"])
    rq=rq.reindex(range(n_chunks)).fillna(0)
    out={}
    def add(name, series):
        out[f"{prefix}_{name}"]=float(series) if np.isfinite(series) else 0.0
    for col in ["trade_count","trade_qty","quote_volume"]:
        add(col+"_mean",counts[col].mean()); add(col+"_std",counts[col].std(ddof=0))
    for col in ["rush_quote","rush_clusters","rush_buy_quote","rush_sell_quote"]:
        add(col+"_mean",rq[col].mean()); add(col+"_std",rq[col].std(ddof=0))
    for col in ["close","high","low"]:
        add(col+"_mean",active[col].mean()); add(col+"_std",active[col].std(ddof=0))
    add("price_range_mean",(active.high-active.low).mean())
    add("active_chunk_share",len(active)/n_chunks)
    add("window_return",float(w.price.iloc[-1]/w.price.iloc[0]-1))
    add("trade_count_total",len(w))
    return out

rows=[]
for i,r in enumerate(ANCH.itertuples(index=False),1):
    x=symbol_data[r.symbol]
    dec=r.decision_time_utc
    feats={"sample":r.sample,"symbol":r.symbol,"kind":r.kind,"decision_time_utc":dec.isoformat(),"y":int(r.y)}
    # Literature configurations. 5s/35m is the separate fast variant (not merged with 25s/7h).
    feats.update(make_features(x,dec,30_000,60*60_000,"c30_w60"))
    feats.update(make_features(x,dec,25_000,7*60*60_000,"c25_w7h"))
    feats.update(make_features(x,dec,5_000,35*60_000,"c5_w35"))
    feats.update({
      "hour_sin":math.sin(2*math.pi*dec.hour/24),"hour_cos":math.cos(2*math.pi*dec.hour/24),
      "minute_sin":math.sin(2*math.pi*dec.minute/60),"minute_cos":math.cos(2*math.pi*dec.minute/60),
      "return_3h":r.return_3h,"return_12h":r.return_12h,"recovery_18h":r.recovery_18h,
      "excess_market_12h":r.excess_market_12h
    })
    rows.append(feats)
    if i%24==0: print(f"features {i}/144 anchors")
feat=pd.DataFrame(rows)
feat.to_csv(ROOT/"microstructure_features.csv",index=False)
pd.DataFrame(checks).to_csv(ROOT/"sha256_crc_manifest.csv",index=False)

price_cols=["return_3h","return_12h","recovery_18h","excess_market_12h","hour_sin","hour_cos","minute_sin","minute_cos"]
configs={
 "price_baseline":price_cols,
 "literature_30s_60m":[c for c in feat if c.startswith("c30_w60_")]+["hour_sin","hour_cos","minute_sin","minute_cos"],
 "literature_25s_7h":[c for c in feat if c.startswith("c25_w7h_")]+["hour_sin","hour_cos","minute_sin","minute_cos"],
 "literature_fast_5s_35m":[c for c in feat if c.startswith("c5_w35_")]+["hour_sin","hour_cos","minute_sin","minute_cos"],
}
for name,cols in list(configs.items()):
    if name!="price_baseline": configs[name+"_plus_price"]=cols+price_cols[:4]

y=feat.y.to_numpy(); groups=feat.symbol.to_numpy()
logo=LeaveOneGroupOut()
metrics={}
for name,cols in configs.items():
    X=feat[cols].replace([np.inf,-np.inf],np.nan).to_numpy()
    pred=np.zeros(len(feat),dtype=float)
    for train,test in logo.split(X,y,groups):
        model=make_pipeline(SimpleImputer(strategy="median"),RandomForestClassifier(
            n_estimators=200,max_depth=5,random_state=42,n_jobs=-1,class_weight=None))
        model.fit(X[train],y[train])
        pred[test]=model.predict_proba(X[test])[:,1]
    hard=pred>=0.5
    tn,fp,fn,tp=confusion_matrix(y,hard,labels=[0,1]).ravel()
    order=np.argsort(-pred)
    item={
      "roc_auc":float(roc_auc_score(y,pred)),
      "pr_auc_average_precision":float(average_precision_score(y,pred)),
      "precision_at_0_5":float(precision_score(y,hard,zero_division=0)),
      "recall_at_0_5":float(recall_score(y,hard,zero_division=0)),
      "fpr_at_0_5":float(fp/(fp+tn)) if fp+tn else 0.0,
      "false_positives":int(fp),"true_positives":int(tp),
      "top5_precision":float(y[order[:5]].mean()),
      "top10_precision":float(y[order[:10]].mean()),
      "top20_precision":float(y[order[:20]].mean()),
      "top10_event_recall":float(y[order[:10]].sum()/y.sum()),
      "predicted_probabilities":pred.round(8).tolist()
    }
    metrics[name]=item

base=(feat.return_12h>=0.0115)&(feat.return_3h<0.5*feat.return_12h)&(feat.recovery_18h>=0.03)
tn=int(((~base)&(y==0)).sum()); fp=int((base&(y==0)).sum()); fn=int(((~base)&(y==1)).sum()); tp=int((base&(y==1)).sum())
metrics["pump32_deterministic_rule"]={
 "candidates":int(base.sum()),"true_positives":tp,"false_positives":fp,
 "precision":float(tp/base.sum()) if base.sum() else 0,
 "recall":float(tp/y.sum()),"fpr":float(fp/(y==0).sum())
}
(ROOT/"metrics.json").write_text(json.dumps({
 "sample":{"anchors":len(feat),"events":int(y.sum()),"controls":int((y==0).sum()),"symbols":int(feat.symbol.nunique())},
 "data":{"archives":len(checks),"compressed_bytes":downloaded,"sha256_and_crc_pass":len(checks),"raw_zip_retained":False},
 "validation":"Leave-one-symbol-out; RF 200 trees, max_depth=5, original class imbalance; no tuning; 0.5 threshold diagnostic only",
 "metrics":metrics
},indent=2)+"\n")
(ROOT/"summary.txt").write_text(
 f"anchors={len(feat)} events={int(y.sum())} controls={int((y==0).sum())} symbols={feat.symbol.nunique()}\n"
 f"archives_downloaded={len(checks)} compressed_bytes={downloaded} MB={downloaded/1e6:.3f}\n"
 f"sha256_and_crc_pass={len(checks)}/{len(checks)} raw_zip_retained=NO\n"
 "validation=leave-one-symbol-out RF(200 trees, max_depth=5), no tuning\n"
 "threshold_0.5_is_diagnostic_only; sample prevalence is design-induced, not live prevalence\n"
)
print((ROOT/"summary.txt").read_text())
print(json.dumps({k:{kk:vv for kk,vv in v.items() if kk!="predicted_probabilities"} for k,v in metrics.items()},indent=2))
