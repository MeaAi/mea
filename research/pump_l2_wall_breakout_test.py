#!/usr/bin/env python3
"""Strict L2 ask-wall pull/break test on the frozen PUMP32 event/control windows."""
import json, time, urllib.parse, urllib.request, urllib.error
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd
import zstandard as zstd
import pyarrow.parquet as pq
import io

ROOT=Path("source-data")
REPORT=next(ROOT.rglob("pump_l2_frozen_sample_download_report.json"))
BASE=REPORT.parent
src=json.loads(REPORT.read_text())
manifest=json.loads(Path("research/PUMP32_SAMPLE_MANIFEST_2026-12-06.json").read_text())
events={e["symbol"]:e for e in manifest["events"]}
windows={}
for w in src["anchor_windows"]:
    windows.setdefault(w["symbol"],[]).append((pd.Timestamp(w["window_start"]).timestamp(),pd.Timestamp(w["window_end"]).timestamp(),w["kind"],w["anchor"]))
filemap={}
for f in src["file_results"]:
    if f["status"]=="ok":
        filemap[(f["symbol"],f["date"],int(f["hour"]))]=BASE/f["path"]
if len(filemap)!=src["downloaded_files"] or src["error_files"]:
    raise SystemExit("Download report has missing/error files")
# Replay each symbol chronologically. State is invalidated at any sequence gap and
# becomes usable again only at an independently published snapshot/checkpoint.
signals=[]; replay={}
for sym in sorted(filemap.keys(),key=lambda k:(k[0],k[1],k[2])):
    pass
symbols=sorted({k[0] for k in filemap})
for sym in symbols:
    keys=sorted([k for k in filemap if k[0]==sym],key=lambda k:(k[1],k[2]))
    bids={}; asks={}; valid=False; last_id=None; last_recv=None; mismatches=0; snaps=0; active_signal=None; wall_candidates={}; last_signal=-1e30
    sym_windows=windows.get(sym,[])
    for key in keys:
        path=filemap[key]
        with path.open("rb") as f:
            raw=zstd.ZstdDecompressor().stream_reader(f).read()
        df=pq.read_table(io.BytesIO(raw)).to_pandas()
        if df.empty: continue
        df["event_type"]=df.event_type.astype(str).str.lower()
        # Create message groups by exchange update ID, not receive timestamp alone.
        msgs=[]
        for typ in ("snapshot","update"):
            sub=df[df.event_type==typ]
            if sub.empty: continue
            cols=["last_update_id"] if typ=="snapshot" else ["first_update_id","final_update_id","prev_final_update_id"]
            for ids,g in sub.groupby(cols,dropna=False,sort=False):
                ids=ids if isinstance(ids,tuple) else (ids,)
                recv=int(g.received_time.min())/1e9
                msgs.append((recv,0 if typ=="snapshot" else 1,typ,ids,g))
        msgs.sort(key=lambda x:(x[0],x[1]))
        for recv,_,typ,ids,g in msgs:
            ts=recv
            if typ=="snapshot":
                snap_id=ids[0]
                if pd.isna(snap_id): valid=False; bids.clear(); asks.clear(); last_id=None; continue
                bids.clear(); asks.clear()
                for r in g.itertuples():
                    side=str(r.side).lower()
                    if side not in ("bid","ask"): continue
                    price=float(r.price); qty=float(r.quantity)
                    book=bids if side=="bid" else asks
                    if qty>0: book[price]=qty
                last_id=int(snap_id); valid=True; snaps+=1; wall_candidates.clear()
            else:
                first,final,prev=ids
                if pd.isna(final) or pd.isna(prev): valid=False; bids.clear(); asks.clear(); last_id=None; wall_candidates.clear(); continue
                first=int(first) if not pd.isna(first) else None; final=int(final); prev=int(prev)
                if not valid or last_id is None: continue
                if final<=last_id: continue
                if prev!=last_id:
                    # Binance snapshot bridge rule; otherwise this is a hard gap.
                    if first is not None and first<=last_id+1<=final: pass
                    else:
                        valid=False; bids.clear(); asks.clear(); last_id=None; mismatches+=1; wall_candidates.clear(); continue
                for r in g.itertuples():
                    side=str(r.side).lower()
                    if side not in ("bid","ask"): continue
                    price=float(r.price); qty=float(r.quantity)
                    book=bids if side=="bid" else asks
                    if qty<=0: book.pop(price,None)
                    else: book[price]=qty
                last_id=final
            if not valid or not bids or not asks: continue
            best_bid=max(bids); best_ask=min(asks)
            if best_bid>=best_ask: valid=False; bids.clear(); asks.clear(); last_id=None; wall_candidates.clear(); continue
            mid=(best_bid+best_ask)/2
            # Test only within preregistered anchor feature windows.
            if not any(a<=ts<=b for a,b,_,_ in sym_windows): continue
            ask_levels=sorted(asks.items())[:20]
            notionals=[p*q for p,q in ask_levels if q>0]
            if len(notionals)<5: continue
            median=max(float(pd.Series(notionals).median()),1e-12)
            wall=None
            for p,q in ask_levels:
                dist=(p-mid)/mid
                ratio=(p*q)/median
                if 0.0015<=dist<=0.008 and ratio>=4.0 and p*q>=10000:
                    wall=(p,q,ratio); break
            # Existing wall tracked; trigger only when size pulled >=70% and
            # market mid subsequently trades through its price within 180 sec.
            for wp,st in list(wall_candidates.items()):
                if ts-st["time"]>180:
                    wall_candidates.pop(wp,None); continue
                cur=asks.get(wp,0.0)
                if cur<=0.30*st["qty"] and mid>wp:
                    if ts-last_signal>=21600:
                        kinds=[k for a,b,k,_ in sym_windows if a<=ts<=b]
                        signals.append({"symbol":sym,"timestamp":datetime.fromtimestamp(ts,timezone.utc).isoformat(),
                          "entry_mid":mid,"wall_price":wp,"wall_initial_qty":st["qty"],
                          "wall_notional":wp*st["qty"],"wall_ratio":st["ratio"],
                          "window_kind":"event" if "event" in kinds else "control"})
                        last_signal=ts
                    wall_candidates.pop(wp,None)
            if wall:
                wp,wq,wr=wall
                old=wall_candidates.get(wp)
                if old is None or wq>old["qty"]:
                    wall_candidates[wp]={"time":ts,"qty":wq,"ratio":wr}
    replay[sym]={"files":len(keys),"snapshots":snaps,"sequence_gaps":mismatches,"valid_at_end":valid}
# Forward 1m Binance USD-M candles. Two 1500-candle chunks cover 48h; cache by
# symbol and chunk start so overlapping signals do not repeat API calls.
candle_cache={}
def get_chunk(sym,start_ms):
    chunk=start_ms//(1500*60000)*(1500*60000)
    key=(sym,chunk)
    if key in candle_cache:return candle_cache[key]
    url="https://fapi.binance.com/fapi/v1/klines?"+urllib.parse.urlencode({"symbol":sym,"interval":"1m","startTime":chunk,"limit":1500})
    for attempt in range(5):
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"PUMP-L2-wall-test/1.0"})
            with urllib.request.urlopen(req,timeout=30) as r: data=json.loads(r.read())
            candles=[(int(x[0]),float(x[2]),float(x[3])) for x in data]
            candle_cache[key]=candles; time.sleep(0.12); return candles
        except Exception:
            if attempt==4: raise
            time.sleep(2**attempt)
def evaluate(sig):
    t=int(pd.Timestamp(sig["timestamp"]).timestamp()*1000); entry=sig["entry_mid"]
    allc=[]
    for offset in (0,1500,3000):
        allc.extend(get_chunk(sig["symbol"],t+offset*60000))
    allc=sorted({x[0]:x for x in allc}.values())
    allc=[x for x in allc if t<=x[0]<t+48*3600*1000]
    if not allc:return {"available":False}
    target10=entry*1.10; target20=entry*1.20; stop=entry*0.90
    hit10=hit20=stop_first=False; t10=t20=ts= None
    for tm,hi,lo in allc:
        h10=hi>=target10; h20=hi>=target20; s=lo<=stop
        if h20 and s: stop_first=True; ts=tm; break # conservative same-candle tie
        if s: stop_first=True; ts=tm; break
        if h10 and not hit10: hit10=True;t10=tm
        if h20 and not hit20: hit20=True;t20=tm
    return {"available":True,"candles":len(allc),"hit10_48h":hit10,"hit20_48h":hit20,
            "stop10pct_before_target":stop_first,"target10_time_ms":t10,"target20_time_ms":t20}
results=[]; errors=[]
for i,s in enumerate(signals,1):
    try:
        s.update(evaluate(s)); results.append(s)
    except Exception as e:
        s.update({"available":False,"error":repr(e)}); results.append(s); errors.append(repr(e))
    if i%10==0: print(f"Outcome candles {i}/{len(signals)}",flush=True)
summary={"protocol":"near ask wall (0.15%-0.8% above mid; >=4x median top-20 level notional; >=$10k) pulls >=70% within 180s and mid crosses wall; 6h cooldown",
 "outcome":"Binance USD-M 1m candles; +10%/+20% within 48h; -10% adverse before target counted stop; same-candle target/stop resolved conservatively as stop",
 "downloaded_files":len(filemap),"symbols":replay,"signals":len(results),
 "outcome_available":sum(x.get("available") is True for x in results),
 "event_window_signals":sum(x.get("window_kind")=="event" for x in results),
 "control_window_signals":sum(x.get("window_kind")=="control" for x in results),
 "true_signals_hit20":sum(x.get("available") is True and x.get("hit20_48h",False) for x in results),
 "false_signals_no20":sum(x.get("available") is True and not x.get("hit20_48h",False) for x in results),
 "precision_hit20":(sum(x.get("available") is True and x.get("hit20_48h",False) for x in results)/max(1,sum(x.get("available") is True for x in results))),
 "hit10":sum(x.get("hit10_48h",False) for x in results),
 "hit20":sum(x.get("hit20_48h",False) for x in results),
 "stop_before_target":sum(x.get("stop10pct_before_target",False) for x in results),
 "no_target20":sum(x.get("available") is True and not x.get("hit20_48h",False) for x in results),
 "errors":len(errors),"signal_results":results}
Path("pump_l2_wall_breakout_results.json").write_text(json.dumps(summary,indent=2))
print(json.dumps({k:v for k,v in summary.items() if k not in ("symbols","signal_results")},indent=2))
