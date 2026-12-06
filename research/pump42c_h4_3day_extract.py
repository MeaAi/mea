#!/usr/bin/env python3
"""PUMP42C 3-day H4 extraction: 3 completed UTC days for quantiles + decision-day partial archive for trailing 6h."""
import hashlib, io, urllib.request, zipfile
from pathlib import Path
import pandas as pd
import numpy as np
MANIFEST=Path("pump42c_results/head_manifest.csv")
OUT=Path("pump42c_results"); RAW=OUT/"raw"; RAW.mkdir(parents=True,exist_ok=True)
CAP=100_000_000
DAYS=3
m=pd.read_csv(MANIFEST)
if len(m)==0 or not (m.status==200).all() or (m.bytes<=0).any(): raise SystemExit("Manifest coverage/size invalid; abort")
if int(m.bytes.sum())>CAP: raise SystemExit("100MB cap exceeded; abort")
actual=0; checks=[]; frames={}
for i,r in enumerate(m.itertuples(),1):
    req=urllib.request.Request(r.url,headers={"User-Agent":"PUMP42C-H4-extractor"})
    with urllib.request.urlopen(req,timeout=60) as resp: data=resp.read()
    actual+=len(data)
    if len(data)!=int(r.bytes): raise SystemExit(f"HEAD/download size mismatch: {r.symbol} {r.date}")
    sha=hashlib.sha256(data).hexdigest()
    cu=urllib.request.Request(r.url+".CHECKSUM",headers={"User-Agent":"PUMP42C-H4-extractor"})
    with urllib.request.urlopen(cu,timeout=30) as resp: checksum=resp.read().decode("utf-8","replace").strip()
    if checksum.split()[0].lower()!=sha: raise SystemExit(f"SHA256 mismatch: {r.symbol} {r.date}")
    zpath=RAW/f"{r.symbol}-{r.date}.zip"; zpath.write_bytes(data)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        bad=z.testzip()
        if bad: raise SystemExit(f"ZIP CRC failure: {zpath.name} member={bad}")
        name=next(n for n in z.namelist() if n.lower().endswith(".csv"))
        with z.open(name) as f: df=pd.read_csv(f,header=None,names=["agg_id","price","qty","first_id","last_id","transact_ms","buyer_maker"])
    df["price"]=pd.to_numeric(df.price,errors="coerce"); df["qty"]=pd.to_numeric(df.qty,errors="coerce"); df["transact_ms"]=pd.to_numeric(df.transact_ms,errors="coerce")
    df["quote"]=df.price*df.qty; df["time"]=pd.to_datetime(df.transact_ms,unit="ms",utc=True)
    frames[(r.symbol,r.date)]=df[["time","price","qty","quote","buyer_maker"]]
    checks.append({"symbol":r.symbol,"date":r.date,"bytes":len(data),"sha256":sha,"crc":"PASS"})
    zpath.unlink()
    if i%20==0: print(f"processed {i}/{len(m)} archives")
pd.DataFrame(checks).to_csv(OUT/"sha256_manifest.csv",index=False)
a=pd.read_csv("research/PUMP35_BTC_RELATIVE_DEV_ANCHORS.csv")
a["pump32"]=(a.return_12h>=.0115)&(a.return_3h<.5*a.return_12h)&(a.recovery_18h>=.03)
a=a[a.pump32].copy()
if len(a)!=35: raise SystemExit("PUMP32 anchor count mismatch")
out=[]
for r in a.itertuples():
    decision=pd.Timestamp(r.decision_time_utc)
    parts=[df for (sym,day),df in frames.items() if sym==r.symbol]
    if not parts:
        out.append({"sample":r.sample,"symbol":r.symbol,"kind":r.kind,"decision_time_utc":decision.isoformat(),"valid":0,"reason":"no_symbol_archives"})
        continue
    x=pd.concat(parts,ignore_index=True).dropna(subset=["time","price","qty","quote"])
    hist=x[(x.time>=decision-pd.Timedelta(days=DAYS))&(x.time<decision)].sort_values("time")
    recent=x[(x.time>=decision-pd.Timedelta(hours=6))&(x.time<decision)].sort_values("time")
    if len(hist)<100 or len(recent)<20:
        out.append({"sample":r.sample,"symbol":r.symbol,"kind":r.kind,"decision_time_utc":decision.isoformat(),"valid":0,"hist_trades":len(hist),"recent_trades":len(recent),"reason":"insufficient_coverage"})
        continue
    q50,q80,q95=hist.qty.quantile([.50,.80,.95]).tolist()
    bands={"small":recent[recent.qty<=q50],"medium":recent[(recent.qty>q50)&(recent.qty<=q80)],"large":recent[(recent.qty>q80)&(recent.qty<=q95)],"extreme":recent[recent.qty>q95]}
    row={"sample":r.sample,"symbol":r.symbol,"kind":r.kind,"decision_time_utc":decision.isoformat(),"valid":1,"hist_trades":len(hist),"recent_trades":len(recent),"q50_qty":q50,"q80_qty":q80,"q95_qty":q95}
    for name,b in bands.items():
        row[f"{name}_count_6h"]=len(b); row[f"{name}_quote_share_6h"]=float(b.quote.sum()/recent.quote.sum()) if recent.quote.sum()>0 else np.nan
        row[f"{name}_count_per_hour"]=len(b)/6
        gaps=b.time.diff().dt.total_seconds().dropna()
        row[f"{name}_interarrival_cv"]=float(gaps.std(ddof=1)/gaps.mean()) if len(gaps)>1 and gaps.mean()>0 else np.nan
    row["small_medium_quote_share_6h"]=float((bands["small"].quote.sum()+bands["medium"].quote.sum())/recent.quote.sum()) if recent.quote.sum()>0 else np.nan
    out.append(row)
feat=pd.DataFrame(out); feat.to_csv(OUT/"h4_features_3day.csv",index=False)
summary=[f"archives_downloaded={len(checks)}",f"compressed_bytes_downloaded={actual}",f"sha256_and_crc_pass={len(checks)}/{len(m)}",f"anchors={len(a)}",f"valid_feature_rows={int((feat.valid==1).sum())}",f"invalid_feature_rows={int((feat.valid==0).sum())}",f"event_valid={int(((feat.kind=='event')&(feat.valid==1)).sum())}",f"control_valid={int(((feat.kind=='control')&(feat.valid==1)).sum())}", "raw_zip_retained=NO"]
(OUT/"extract_summary.txt").write_text("\n".join(summary)+"\n"); print("\n".join(summary))
