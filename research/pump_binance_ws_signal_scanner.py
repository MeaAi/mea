#!/usr/bin/env python3
"""Read-only PUMP32 live scanner using Binance USD-M market WebSocket streams."""
from __future__ import annotations
import argparse, asyncio, gzip, json, re, time
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
import websockets

MARKET = "wss://fstream.binance.com/market/stream"
RULE = "PUMP32: return_12h>=1.15%; return_3h<0.5*return_12h; recovery_from_18h_low>=3%"
HORIZON = 1080
def utc(ms=None):
    return datetime.fromtimestamp((ms if ms is not None else time.time()*1000)/1000, timezone.utc).isoformat(timespec="seconds")
def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        for row in rows: f.write(json.dumps(row,sort_keys=True,separators=(",",":"))+"\n")
def choose_symbols(tickers, limit):
    rows=[]
    for t in tickers:
        s=str(t.get("s",""))
        if not re.fullmatch(r"[A-Z0-9]+USDT",s): continue
        try: q=float(t.get("q",0))
        except (TypeError,ValueError): continue
        if q>0: rows.append((q,s))
    rows.sort(reverse=True)
    chosen=[s for _,s in rows[:limit]]
    if "BTCUSDT" not in chosen: chosen.append("BTCUSDT")
    return chosen[:limit]
async def get_universe(limit):
    url=MARKET+"?streams=!ticker@arr"
    async with websockets.connect(url,open_timeout=15,close_timeout=3,ping_interval=20,ping_timeout=20,max_size=8*1024*1024) as ws:
        while True:
            msg=json.loads(await asyncio.wait_for(ws.recv(),timeout=20))
            data=msg.get("data",msg)
            if isinstance(data,list) and data:
                return choose_symbols(data,limit)
async def scan(args):
    symbols=await get_universe(args.max_symbols)
    print(json.dumps({"event":"UNIVERSE_SELECTED","utc":utc(),"symbols":symbols,"count":len(symbols)},sort_keys=True),flush=True)
    streams="/".join(f"{s.lower()}@kline_1m" for s in symbols)
    url=MARKET+"?streams="+quote(streams,safe="@/")
    buffers={s:deque(maxlen=HORIZON+2) for s in symbols}
    last_open={s:None for s in symbols}
    seen=set()
    signal_path=Path(args.signals); scan_path=Path(args.scans); feature_path=Path(args.features)
    candle_path=Path(args.candles)
    deadline=time.time()+args.minutes*60
    scans=0; messages=0; closed_total=0; gap_events=[]
    last_report=0
    async with websockets.connect(url,open_timeout=20,close_timeout=5,ping_interval=20,ping_timeout=20,max_size=8*1024*1024) as ws:
        while time.time()<deadline:
            try:
                raw=await asyncio.wait_for(ws.recv(),timeout=35)
            except asyncio.TimeoutError:
                print(json.dumps({"event":"WS_TIMEOUT","utc":utc(),"messages":messages},sort_keys=True),flush=True)
                continue
            messages+=1
            msg=json.loads(raw); data=msg.get("data",msg)
            if not isinstance(data,dict) or data.get("e")!="kline": continue
            k=data.get("k",{}); sym=k.get("s") or data.get("s")
            if sym not in buffers or not k.get("x"): continue
            op=int(k["t"]); close_ms=int(k["T"])
            if last_open[sym] is not None and op != last_open[sym]+60000:
                gap_events.append({"symbol":sym,"previous_open_ms":last_open[sym],"current_open_ms":op,"gap_minutes":(op-last_open[sym])//60000-1})
                # A gap invalidates the rolling window; never bridge missing candles.
                buffers[sym].clear()
            last_open[sym]=op
            row=[op,str(k["o"]),str(k["h"]),str(k["l"]),str(k["c"]),str(k["v"]),close_ms,str(k["q"]),int(k.get("n",0)),str(k.get("V",0)),str(k.get("Q",0)), "0"]
            buf=buffers[sym]
            if buf and int(buf[-1][0])==op: buf[-1]=row
            else: buf.append(row)
            closed_total+=1
            if len(buf)<HORIZON: continue
            rows=list(buf)[-HORIZON:]
            if any(int(rows[i][0])-int(rows[i-1][0])!=60000 for i in range(1,len(rows))): continue
            c=[float(x[4]) for x in rows]; lows=[float(x[3]) for x in rows]
            px=c[-1]
            r12=px/c[-721]-1.0
            r3=px/c[-181]-1.0
            recovery=px/min(lows)-1.0
            scan_id=f"{sym}:{close_ms}"
            if r12>=0.0115 and r3<0.5*r12 and recovery>=0.03 and scan_id not in seen:
                seen.add(scan_id)
                sig={"signal_id":scan_id,"symbol":sym,"signal_time_utc":utc(close_ms),"signal_time_ms":close_ms,
                     "entry_price":px,"target_price":px*1.20,"stop_price":px*0.90,
                     "target_pct":20.0,"stop_pct":-10.0,"horizon_hours":48,
                     "return_12h_pct":r12*100,"return_3h_pct":r3*100,"recovery_18h_pct":recovery*100,
                     "rule":RULE,"status":"UNVALIDATED","note":"Signal detected from closed 1m candles; outcome validation pending."}
                write_jsonl(signal_path,[sig])
                print(json.dumps({"event":"PUMP32_SIGNAL","signal":sig},sort_keys=True),flush=True)
            now=time.time()
            if now-last_report>=60:
                scans+=1; last_report=now
                status={"event":"SCAN_HEARTBEAT","utc":utc(),"symbols":len(symbols),"messages":messages,
                        "closed_klines":closed_total,"ready_symbols":sum(len(x)>=HORIZON for x in buffers.values()),
                        "min_buffer":min((len(x) for x in buffers.values()),default=0),
                        "signals_session":len(seen),"gap_events":len(gap_events)}
                write_jsonl(scan_path,[status]); print(json.dumps(status,sort_keys=True),flush=True)
    # Preserve candle state as a compressed artifact for audit/recovery. Continuity is never assumed across runs.
    candle_path.parent.mkdir(parents=True,exist_ok=True)
    with gzip.open(candle_path,"wt",encoding="utf-8") as f:
        json.dump({"created_utc":utc(),"symbols":symbols,"buffers":{s:list(b) for s,b in buffers.items()},
                   "last_open":last_open,"gap_events":gap_events},f,separators=(",",":"))
    summary={"mode":"BINANCE_USDM_WS_PUMP32_SIGNAL_ONLY","started_utc":utc(int((deadline-args.minutes*60)*1000)),
             "finished_utc":utc(),"requested_minutes":args.minutes,"symbols":symbols,"messages":messages,
             "closed_klines":closed_total,"ready_symbols":sum(len(x)>=HORIZON for x in buffers.values()),
             "buffer_lengths":{s:len(b) for s,b in buffers.items()},"signals_detected":len(seen),
             "gap_events":len(gap_events),"signals_file":str(signal_path),"scans_file":str(scan_path),
             "candles_file":str(candle_path),"rule":RULE,
             "limitation":"Each symbol requires 1080 contiguous closed 1m candles; this session starts with an empty in-memory buffer. No signal is emitted before warm-up."}
    Path("paper-results/pump_ws_summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"event":"SESSION_SUMMARY",**summary},sort_keys=True),flush=True)
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--minutes",type=int,default=360)
    p.add_argument("--max-symbols",type=int,default=20)
    p.add_argument("--signals",default="paper-results/pump_ws_signals.jsonl")
    p.add_argument("--scans",default="paper-results/pump_ws_scans.jsonl")
    p.add_argument("--features",default="paper-results/pump_ws_features.jsonl")
    p.add_argument("--candles",default="paper-results/pump_ws_candles.json.gz")
    a=p.parse_args()
    if not 1<=a.minutes<=360 or not 1<=a.max_symbols<=50: p.error("minutes must be 1..360 and max-symbols 1..50")
    asyncio.run(scan(a))
if __name__=="__main__": main()
