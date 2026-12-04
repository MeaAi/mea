#!/usr/bin/env python3
"""PUMP-10: download, checksum, minute QA, and first continuous-panel diagnostics."""
import csv, hashlib, io, json, math, os, re, time, urllib.error, urllib.request, zipfile
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

BASE = "https://data.binance.vision/data/futures/um/daily/klines"
OUT = Path("pump10-output")
CACHE = Path("/tmp/pump10-zips")
SYMBOL_STARTS = {
    "FUSDT": date(2025, 6, 18),
    "ZEREBROUSDT": date(2025, 1, 2),
    "PORTALUSDT": date(2025, 1, 1),
    "LPTUSDT": date(2025, 1, 1),
}
END = date(2026, 12, 3)
COLS = ["open_time","open","high","low","close","volume","close_time",
        "quote_volume","count","taker_buy_volume","taker_buy_quote_volume","ignore"]
UA = "PUMP10-ContinuousPanel-DataQA/1.0"

def request(url, method="GET", attempts=4):
    for i in range(attempts):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=45) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            if e.code in (429,500,502,503,504) and i+1 < attempts:
                time.sleep(2**i); continue
            raise
        except Exception:
            if i+1 == attempts: raise
            time.sleep(2**i)

def parse_checksum(b):
    s=b.decode("utf-8","replace").strip()
    m=re.search(r"\b([0-9a-fA-F]{64})\b",s)
    if not m: raise ValueError("Could not parse SHA256 checksum: "+s[:200])
    return m.group(1).lower()

def get_days():
    for sym, start in SYMBOL_STARTS.items():
        d=start
        while d <= END:
            yield sym,d
            d += timedelta(days=1)

def main():
    OUT.mkdir(exist_ok=True); CACHE.mkdir(exist_ok=True)
    day_frames=defaultdict(list)
    archive_rows=[]
    total_bytes=0
    for n,(sym,d) in enumerate(get_days(),1):
        fn=f"{sym}-1m-{d.isoformat()}.zip"
        url=f"{BASE}/{sym}/1m/{fn}"
        raw=request(url)
        chk=request(url+".CHECKSUM")
        if raw is None or chk is None:
            raise RuntimeError(f"Unexpected missing post-listing archive/checksum: {sym} {d} zip={raw is not None} checksum={chk is not None}")
        expected=parse_checksum(chk)
        actual=hashlib.sha256(raw).hexdigest()
        if actual != expected:
            raise RuntimeError(f"SHA256 mismatch: {fn}")
        total_bytes += len(raw)
        zpath=CACHE/fn
        zpath.write_bytes(raw)
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            names=[x for x in z.namelist() if x.lower().endswith(".csv")]
            if len(names)!=1: raise RuntimeError(f"{fn}: expected one CSV, got {names}")
            with z.open(names[0]) as f:
                frame=pd.read_csv(f)
                if "open_time" not in frame.columns:
                    f2=z.open(names[0])
                    frame=pd.read_csv(f2,header=None,names=COLS)
                    f2.close()
                else:
                    frame=frame[COLS]
        if frame.empty: raise RuntimeError(f"{fn}: empty CSV")
        for c in ["open_time","close_time","count"]: frame[c]=pd.to_numeric(frame[c],errors="raise").astype("int64")
        for c in ["open","high","low","close","volume","quote_volume","taker_buy_volume","taker_buy_quote_volume"]:
            frame[c]=pd.to_numeric(frame[c],errors="raise")
        frame["open_dt"]=pd.to_datetime(frame.open_time,unit="ms",utc=True)
        expected_start=pd.Timestamp(d,tz="UTC")
        if (frame.open_dt.dt.date != d).any(): raise RuntimeError(f"{fn}: timestamp date mismatch")
        if not frame.open_dt.is_monotonic_increasing or frame.open_dt.duplicated().any():
            raise RuntimeError(f"{fn}: unsorted or duplicate minute timestamps")
        gaps=frame.open_dt.diff().dropna().dt.total_seconds()
        if (gaps != 60).any(): raise RuntimeError(f"{fn}: internal minute gap or non-1m interval")
        # A first listing day can begin partway through its UTC date.
        if frame.open_dt.iloc[-1] >= expected_start + pd.Timedelta(days=1):
            raise RuntimeError(f"{fn}: timestamp outside UTC day")
        day_frames[sym].append(frame)
        archive_rows.append({"symbol":sym,"date":d.isoformat(),"zip_bytes":len(raw),
                             "sha256":actual,"minute_rows":len(frame),
                             "first_minute_utc":frame.open_dt.iloc[0].isoformat(),
                             "last_minute_utc":frame.open_dt.iloc[-1].isoformat()})
        if n%100==0: print(f"download+checksum+minute QA {n} archives",flush=True)

    summaries=[]; hourly_frames=[]
    for sym, parts in day_frames.items():
        m=pd.concat(parts,ignore_index=True).sort_values("open_time")
        if m.open_time.duplicated().any(): raise RuntimeError(f"{sym}: duplicate timestamps across archives")
        delta=m.open_time.diff().dropna()
        if (delta != 60000).any():
            # Report inter-file gaps explicitly; do not impute.
            bad=m.loc[m.open_time.diff().fillna(60000)!=60000,["open_dt"]]
            raise RuntimeError(f"{sym}: inter-archive minute gaps/overlaps near {bad.head().to_dict('records')}")
        m=m.set_index("open_dt")
        h=m.resample("1h",label="right",closed="left").agg(
            open=("open","first"),high=("high","max"),low=("low","min"),close=("close","last"),
            volume=("volume","sum"),quote_volume=("quote_volume","sum"),
            trades=("count","sum"),taker_buy_quote=("taker_buy_quote_volume","sum"),
            minute_rows=("close","count"))
        h=h.dropna(subset=["open","high","low","close"])
        h["symbol"]=sym
        hourly_frames.append(h.reset_index().rename(columns={"open_dt":"time"}))
        summaries.append({"symbol":sym,"minute_rows":len(m),"hourly_bars":len(h),
                          "first_minute_utc":m.index.min().isoformat(),
                          "last_minute_utc":m.index.max().isoformat(),
                          "min_minutes_per_hour":int(h.minute_rows.min()),
                          "partial_hour_bars":int((h.minute_rows<60).sum()),
                          "missing_hour_bars":int(((h.index.to_series().diff().dt.total_seconds()/3600)>1).sum())})
    panel=pd.concat(hourly_frames,ignore_index=True)
    panel=panel.sort_values(["symbol","time"]).reset_index(drop=True)

    # Past-only features and future labels. Hourly observations are made at bar close.
    feature_frames=[]
    for sym,g in panel.groupby("symbol",sort=False):
        g=g.sort_values("time").copy().set_index("time")
        c=g.close; qv=g.quote_volume
        g["ret_1h"]=c.pct_change(1)
        g["ret_6h"]=c.pct_change(6)
        g["ret_24h"]=c.pct_change(24)
        g["ret_7d"]=c.pct_change(168)
        g["drawdown_7d"]=c/g.high.rolling(168,min_periods=120).max()-1
        g["drawdown_30d"]=c/g.high.rolling(720,min_periods=480).max()-1
        g["rv_24h"]=g.ret_1h.rolling(24,min_periods=20).std()
        g["qv_6h"]=qv.rolling(6,min_periods=6).sum()
        g["qv_6h_baseline_median"]=g.qv_6h.shift(1).rolling(720,min_periods=240).median()
        g["qv_6h_baseline_p95"]=g.qv_6h.shift(1).rolling(720,min_periods=240).quantile(.95)
        g["qv_6h_ratio"]=g.qv_6h/g.qv_6h_baseline_median.replace(0,np.nan)
        g["qv_6h_p95_ratio"]=g.qv_6h/g.qv_6h_baseline_p95.replace(0,np.nan)
        # Forward high labels: after the observation time, not including current bar.
        future_high=g.high.shift(-1)
        for horizon in (6,12,24,48):
            mx=future_high.iloc[::-1].rolling(horizon,min_periods=horizon).max().iloc[::-1]
            g[f"future_max_high_{horizon}h_pct"]=mx/c-1
            g[f"label_pump_{horizon}h_20pct"]=(g[f"future_max_high_{horizon}h_pct"]>=.20).astype("float")
            g.loc[mx.isna(),f"label_pump_{horizon}h_20pct"]=np.nan
        g["year"]=g.index.year
        feature_frames.append(g.reset_index())
    features=pd.concat(feature_frames,ignore_index=True)
    features.to_csv(OUT/"pump10_hourly_features.csv",index=False)
    pd.DataFrame(archive_rows).to_csv(OUT/"pump10_archive_manifest.csv",index=False)

    # Fixed, predeclared exploratory rules. Cooldown removes repeated hourly pings.
    rules={
      "volume_p95": lambda x: x.qv_6h >= x.qv_6h_baseline_p95,
      "decline15": lambda x: x.drawdown_7d <= -.15,
      "decline30": lambda x: x.drawdown_30d <= -.30,
      "decline15_volume_p95": lambda x: (x.drawdown_7d<=-.15)&(x.qv_6h>=x.qv_6h_baseline_p95),
      "decline30_volume_p95": lambda x: (x.drawdown_30d<=-.30)&(x.qv_6h>=x.qv_6h_baseline_p95),
      "decline15_recovery_volume": lambda x: (x.drawdown_7d<=-.15)&(x.ret_6h.between(-.02,.05))&(x.qv_6h>=x.qv_6h_baseline_p95),
    }
    metric_rows=[]
    for split,sub in [("all",features),("2025_exploratory",features[features.year==2025]),("2026_temporal_holdout",features[features.year==2026])]:
      for rule,fn in rules.items():
        for horizon in (6,12,24,48):
          detected=tp=fp=0; alerts=0; coin_days=0; positive_hours=0
          bycoin={}
          for sym,g in sub.groupby("symbol"):
            g=g.sort_values("time").copy()
            valid=g[f"label_pump_{horizon}h_20pct"].notna()
            sig=fn(g).fillna(False)&valid
            # one alert per 24h per symbol; suppress repeated pings
            kept=[]; last=None
            for t,v in zip(g.time,sig):
              if v and (last is None or (t-last).total_seconds()>=24*3600):
                kept.append(t); last=t
            s=g.set_index("time")
            for t in kept:
              y=s.loc[t,f"label_pump_{horizon}h_20pct"]
              alerts+=1
              if y==1: tp+=1
              else: fp+=1
            positive_hours+=int((g.loc[valid,f"label_pump_{horizon}h_20pct"]==1).sum())
            coin_days += valid.sum()/24
            bycoin[sym]={"alerts":len(kept)}
          precision=tp/alerts if alerts else None
          metric_rows.append({"split":split,"rule":rule,"horizon_h":horizon,
            "alerts_after_24h_cooldown":alerts,"true_alerts":tp,"false_alerts":fp,
            "precision":precision,"false_alerts_per_coin_day":fp/coin_days if coin_days else None,
            "positive_hours":positive_hours,"coin_days":round(coin_days,2),
            "coin_alerts":json.dumps(bycoin,sort_keys=True)})
    metrics=pd.DataFrame(metric_rows)
    metrics.to_csv(OUT/"pump10_rule_metrics.csv",index=False)
    qa={"created_utc":datetime.now(timezone.utc).isoformat(),
        "study":"PUMP-10 continuous coin-day panel; checksum + 1m QA + exploratory hourly rules",
        "source":"Binance Vision USD-M Futures daily 1m klines",
        "symbols":list(SYMBOL_STARTS),"end_utc":END.isoformat(),
        "archives_downloaded":len(archive_rows),"compressed_bytes_downloaded":total_bytes,
        "sha256_verified_archives":len(archive_rows),
        "minute_rows":int(sum(x["minute_rows"] for x in archive_rows)),
        "per_symbol":summaries,
        "important_limit":"Four-symbol exploratory panel; hourly bars aggregated from 1m. Rules are predeclared exploratory diagnostics, not a validated alert model. Labels are future maximum high >=20% from observation close; overlapping positive hours are not independent events.",
        "rule_definitions":{"volume_p95":"trailing 6h quote volume >= prior 720h rolling 95th percentile of 6h quote volume",
          "decline15":"close is at least 15% below trailing 7d high",
          "decline30":"close is at least 30% below trailing 30d high",
          "decline15_volume_p95":"decline15 AND volume_p95",
          "decline30_volume_p95":"decline30 AND volume_p95",
          "decline15_recovery_volume":"decline15 AND 6h return in [-2%,+5%] AND volume_p95"},
        "splits":"2025 exploratory; 2026 temporal holdout. Rolling features use past-only windows. 24h per-symbol alert cooldown.",
        "qa_status":"PASS" }
    (OUT/"pump10_qa_summary.json").write_text(json.dumps(qa,indent=2))
    print("PUMP10_RESULT "+json.dumps({"archives":len(archive_rows),"compressed_bytes":total_bytes,
      "minute_rows":qa["minute_rows"],"hourly_rows":len(features),"metrics_rows":len(metrics),
      "qa":summaries},separators=(",",":")),flush=True)
if __name__=="__main__": main()

# Trigger the PUMP-10 workflow after workflow registration.
