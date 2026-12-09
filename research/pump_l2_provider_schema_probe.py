#!/usr/bin/env python3
"""Small schema/continuity probe for CryptoHFTData L2 files; no strategy thresholds."""
import json, time, urllib.parse, urllib.request, urllib.error
from pathlib import Path
import pandas as pd

BASE = "https://api.cryptohftdata.com/download?"
SAMPLES = [
    ("EPTUSDT", "2025-06-30", 7),
    ("AI16ZUSDT", "2025-06-30", 7),
    ("EPTUSDT", "2025-07-01", 8),
    ("AI16ZUSDT", "2025-07-01", 8),
    ("ACXUSDT", "2025-07-01", 8),
    ("1000WHYUSDT", "2025-07-01", 8),
]
OUT = Path("pump_l2_provider_probe")
OUT.mkdir(exist_ok=True)

def fetch(sym, day, hour):
    key = f"binance_futures/{day}/{hour:02d}/{sym}_orderbook.parquet"
    url = BASE + urllib.parse.urlencode({"file": key})
    req = urllib.request.Request(url, headers={"User-Agent":"PUMP-L2-provider-probe/1.0"})
    with urllib.request.urlopen(req, timeout=90) as r:
        body = r.read()
        if r.status != 200: raise RuntimeError(f"HTTP {r.status}")
    path = OUT / f"{sym}_{day}_{hour:02d}.parquet"
    path.write_bytes(body)
    return key, path, len(body)

def summarize(sym, day, hour):
    item = {"symbol":sym,"date":day,"hour":hour}
    try:
        key,path,nbytes = fetch(sym,day,hour)
        df = pd.read_parquet(path)
        item.update({"source_key":key,"bytes":nbytes,"rows":len(df),
                     "columns":list(df.columns),"dtypes":{c:str(df[c].dtype) for c in df.columns}})
        lower = {str(c).lower():c for c in df.columns}
        # Keep bounded value summaries to identify schema and record types.
        for token in ("type","event","action","side","is_snapshot","snapshot","update_id","lastupdateid","u","pu","timestamp","ts"):
            col = next((v for k,v in lower.items() if token in k),None)
            if col is not None:
                vals = df[col].astype(str).value_counts().head(12).to_dict()
                item.setdefault("field_value_samples",{})[str(col)] = vals
        # Detect sequence-like numeric columns and quantify continuity.
        for col in df.columns:
            name=str(col).lower()
            if name in ("u","pu","lastupdateid","last_update_id","update_id","firstupdateid","first_update_id"):
                s=pd.to_numeric(df[col],errors="coerce").dropna()
                if len(s)>1:
                    d=s.diff().dropna()
                    item.setdefault("sequence_stats",{})[str(col)]={"n":len(s),"min":float(s.min()),"max":float(s.max()),
                      "positive_steps":int((d>0).sum()),"nonpositive_steps":int((d<=0).sum()),
                      "gap_steps_gt_1":int((d>1).sum()),"max_step":float(d.max())}
        # Nested bids/asks: count populated records, without flattening or changing source.
        for col in df.columns:
            if str(col).lower() in ("bids","asks","bid","ask"):
                item.setdefault("book_payload",{})[str(col)]={"nonnull":int(df[col].notna().sum()),
                    "first_value_type":type(df[col].dropna().iloc[0]).__name__ if df[col].notna().any() else None,
                    "first_value_preview":str(df[col].dropna().iloc[0])[:240] if df[col].notna().any() else None}
        print(f"PROBE {sym} {day} {hour:02d}: rows={len(df)} cols={list(df.columns)}",flush=True)
    except Exception as e:
        item.update({"error":repr(e)})
        print(f"PROBE ERROR {sym} {day} {hour:02d}: {e!r}",flush=True)
    return item

def main():
    results=[]
    for i,x in enumerate(SAMPLES):
        results.append(summarize(*x))
        if i+1<len(SAMPLES): time.sleep(1.1)
    report={"purpose":"schema and source continuity diagnosis only; no thresholds or signal outcomes",
            "sample_count":len(SAMPLES),"results":results}
    Path("pump_l2_provider_probe_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("SUMMARY",json.dumps([{k:v for k,v in r.items() if k not in ("columns","dtypes","field_value_samples","book_payload","sequence_stats")} for r in results],indent=2),flush=True)
if __name__=="__main__": main()
