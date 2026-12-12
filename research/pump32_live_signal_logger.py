#!/usr/bin/env python3
"""PUMP32 live signal-only logger. No API key, no orders."""
from __future__ import annotations
import argparse, asyncio, gzip, json, re, time, urllib.parse, urllib.request
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
import websockets

WS="wss://fstream.binance.com/market/stream"
N, MS=1080, 60_000
RULE="PUMP32: 12h>=1.15%; 3h<half of 12h; 18h-low recovery>=3%; TP=+20%; SL=-10%"

def utc(ms=None):
    return datetime.fromtimestamp((time.time()*1000 if ms is None else ms)/1000,timezone.utc).isoformat(timespec="seconds")

def log_signal(s,jsonl,logfile):
    jsonl.parent.mkdir(parents=True,exist_ok=True); logfile.parent.mkdir(parents=True,exist_ok=True)
    with jsonl.open("a",encoding="utf-8") as f:
        f.write(json.dumps(s,ensure_ascii=False,sort_keys=True)+"\n"); f.flush()
    line=(f"{s['signal_time_utc']} | {s['symbol']} | CANLI_FIYAT={s['live_price']:.10g} | "
          f"HEDEF_FIYAT={s['target_price']:.10g} | HEDEF_ARTIS=+{s['target_pct']:.2f}% | "
          f"STOP={s['stop_price']:.10g} ({s['stop_pct']:.2f}%) | "
          f"12H={s['return_12h_pct']:.3f}% 3H={s['return_3h_pct']:.3f}% "
          f"18H_DIP_TOPARLANMA={s['recovery_18h_pct']:.3f}%")
    with logfile.open("a",encoding="utf-8") as f: f.write(line+"\n"); f.flush()
    print(line,flush=True)

def load_state(path,symbols):
    out={s:deque(maxlen=N+2) for s in symbols}
    if not path.exists(): return out
    try:
        with gzip.open(path,"rt",encoding="utf-8") as f: saved=json.load(f)
        for s in symbols:
            tail=[]
            for r in reversed(saved.get("buffers",{}).get(s,[])):
                if tail and int(tail[-1][0])-int(r[0])!=MS: break
                tail.append(r)
            out[s].extend(reversed(tail[:N+2]))
    except Exception as e: print(json.dumps({"event":"STATE_LOAD_ERROR","error":str(e)}),flush=True)
    return out

def rest_backfill(symbol):
    """Get 18h history in one USD-M kline request; omit the still-open candle."""
    q=urllib.parse.urlencode({"symbol":symbol,"interval":"1m","limit":1082})
    req=urllib.request.Request("https://fapi.binance.com/fapi/v1/klines?"+q,headers={"User-Agent":"PUMP32-signal-scanner/1.0"})
    with urllib.request.urlopen(req,timeout=15) as r: data=json.loads(r.read().decode("utf-8"))
    now=int(time.time()*1000); rows=[]
    for k in data:
        if int(k[6])>=now: continue
        rows.append([int(k[0]),str(k[1]),str(k[2]),str(k[3]),str(k[4]),str(k[5]),int(k[6]),str(k[7]),int(k[8]),str(k[9]),str(k[10]),str(k[11])])
    return rows[-N:]

def select_symbols(tickers,limit):
    ranked=[]
    for t in tickers:
        s=str(t.get("s",""))
        if re.fullmatch(r"[A-Z0-9]+USDT",s):
            try: q=float(t.get("q",0))
            except (TypeError,ValueError): continue
            if q>0: ranked.append((q,s))
    ranked.sort(reverse=True); result=[s for _,s in ranked[:limit]]
    if "BTCUSDT" not in result: result.append("BTCUSDT")
    return result[:limit]

async def universe(limit):
    async with websockets.connect(WS+"?streams=!ticker@arr",open_timeout=15,ping_interval=20,ping_timeout=20,max_size=8*1024*1024) as ws:
        while True:
            m=json.loads(await asyncio.wait_for(ws.recv(),timeout=20)); d=m.get("data",m)
            if isinstance(d,list) and d: return select_symbols(d,limit)

def make_signal(symbol,rows):
    if len(rows)<N: return None
    rows=rows[-N:]
    if any(int(rows[i][0])-int(rows[i-1][0])!=MS for i in range(1,len(rows))): return None
    c=[float(r[4]) for r in rows]; lows=[float(r[3]) for r in rows]
    px=c[-1]; r12=px/c[-721]-1; r3=px/c[-181]-1; rec=px/min(lows)-1
    if r12<.0115 or r3>=.5*r12 or rec<.03: return None
    close_ms=int(rows[-1][6])
    return {"signal_id":f"{symbol}:{close_ms}","symbol":symbol,"signal_time_utc":utc(close_ms),
      "live_price":px,"target_price":px*1.20,"target_pct":20.0,"stop_price":px*.90,"stop_pct":-10.0,
      "return_12h_pct":r12*100,"return_3h_pct":r3*100,"recovery_18h_pct":rec*100,
      "rule":RULE,"status":"UNVALIDATED","validation_horizon_hours":48}

async def run(a):
    syms=await universe(a.max_symbols); print(json.dumps({"event":"UNIVERSE","symbols":syms,"utc":utc()}),flush=True)
    buffers=load_state(Path(a.state),syms)
    # Local execution can backfill immediately. GitHub runner REST HTTP 451 is caught; saved state is fallback.
    for s in syms:
        try:
            hist=rest_backfill(s)
            if len(hist)>=N:
                buffers[s].clear(); buffers[s].extend(hist)
                print(json.dumps({"event":"REST_BACKFILL_OK","symbol":s,"candles":len(hist)}),flush=True)
        except Exception as e:
            print(json.dumps({"event":"REST_BACKFILL_UNAVAILABLE","symbol":s,"error":str(e),"saved_state_ready":len(buffers[s])>=N}),flush=True)
        time.sleep(.12)
    print(json.dumps({"event":"HISTORY_READY","ready_symbols":sum(len(b)>=N for b in buffers.values()),
      "buffer_lengths":{s:len(b) for s,b in buffers.items()}},sort_keys=True),flush=True)
    stream="/".join(f"{s.lower()}@kline_1m" for s in syms); url=WS+"?streams="+quote(stream,safe="@/")
    seen=set(); deadline=time.time()+a.minutes*60; last=0; messages=0; gaps=0
    sigpath,logpath,scanpath=Path(a.signals),Path(a.log),Path(a.scans)
    async with websockets.connect(url,open_timeout=20,ping_interval=20,ping_timeout=20,max_size=8*1024*1024) as ws:
        while time.time()<deadline:
            try: raw=await asyncio.wait_for(ws.recv(),timeout=35)
            except asyncio.TimeoutError:
                print(json.dumps({"event":"WS_TIMEOUT","utc":utc()}),flush=True); continue
            messages+=1; m=json.loads(raw); d=m.get("data",m)
            if not isinstance(d,dict) or d.get("e")!="kline": continue
            k=d.get("k",{}); s=k.get("s") or d.get("s")
            if s not in buffers or not k.get("x"): continue
            op,cl=int(k["t"]),int(k["T"]); b=buffers[s]
            row=[op,k["o"],k["h"],k["l"],k["c"],k["v"],cl,k.get("q","0"),int(k.get("n",0)),k.get("V","0"),k.get("Q","0"),"0"]
            if b and op==int(b[-1][0]): b[-1]=row
            elif b and op!=int(b[-1][0])+MS:
                gaps+=1; b.clear(); b.append(row)
                print(json.dumps({"event":"GAP_RESET","symbol":s,"utc":utc(op)}),flush=True)
            else: b.append(row)
            sig=make_signal(s,list(b))
            if sig and sig["signal_id"] not in seen:
                seen.add(sig["signal_id"]); log_signal(sig,sigpath,logpath)
            if time.time()-last>=60:
                last=time.time(); status={"event":"HEARTBEAT","utc":utc(),"messages":messages,
                  "ready_symbols":sum(len(x)>=N for x in buffers.values()),"signals":len(seen),"gap_resets":gaps}
                scanpath.parent.mkdir(parents=True,exist_ok=True)
                with scanpath.open("a",encoding="utf-8") as f: f.write(json.dumps(status)+"\n"); f.flush()
                print(json.dumps(status),flush=True)
    state=Path(a.state); state.parent.mkdir(parents=True,exist_ok=True)
    with gzip.open(state,"wt",encoding="utf-8") as f:
        json.dump({"created_utc":utc(),"symbols":syms,"buffers":{s:list(b) for s,b in buffers.items()}},f,separators=(",",":"))
    summary={"finished_utc":utc(),"symbols":syms,"messages":messages,"signals_detected":len(seen),
      "ready_symbols":sum(len(b)>=N for b in buffers.values()),"buffer_lengths":{s:len(b) for s,b in buffers.items()},
      "gap_resets":gaps,"rule":RULE}
    Path(a.summary).parent.mkdir(parents=True,exist_ok=True); Path(a.summary).write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"event":"SUMMARY",**summary}),flush=True)

def main():
    p=argparse.ArgumentParser(); p.add_argument("--minutes",type=int,default=360); p.add_argument("--max-symbols",type=int,default=20)
    p.add_argument("--signals",default="paper-results/pump_ws_signals.jsonl"); p.add_argument("--log",default="paper-results/PUMP32_LIVE_SIGNALS.log")
    p.add_argument("--scans",default="paper-results/pump_ws_scans.jsonl"); p.add_argument("--state",default="paper-results/pump_ws_candles.json.gz")
    p.add_argument("--summary",default="paper-results/pump_ws_summary.json"); a=p.parse_args()
    if not 1<=a.minutes<=360 or not 1<=a.max_symbols<=50: p.error("minutes 1..360 and max-symbols 1..50")
    asyncio.run(run(a))
if __name__=="__main__": main()
