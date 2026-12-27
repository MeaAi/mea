#!/usr/bin/env python3
"""Read-only PUMP32 live scanner using Binance USD-M market WebSocket streams.

The candle buffer is checkpointed to disk during the run and restored on the next
run. A restored buffer is accepted only as a candidate: the first newly closed
candle must be exactly one minute after the last stored candle, otherwise that
symbol's buffer is cleared. No missing candle is synthesized or bridged.
"""
from __future__ import annotations
import argparse, asyncio, gzip, json, os, re, time
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
import websockets

MARKET = "wss://fstream.binance.com/market/stream"
RULE = "PUMP32: return_12h>=1.15%; return_3h<0.5*return_12h; recovery_from_18h_low>=3%"
HORIZON = 1080
CHECKPOINT_SECONDS = 30

def utc(ms=None):
    return datetime.fromtimestamp((ms if ms is not None else time.time()*1000)/1000, timezone.utc).isoformat(timespec="seconds")

def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row,sort_keys=True,separators=(",",":"))+"\n")
        f.flush()
        os.fsync(f.fileno())

def choose_symbols(tickers, limit):
    rows=[]
    for t in tickers:
        s=str(t.get("s",""))
        if not re.fullmatch(r"[A-Z0-9]+USDT",s):
            continue
        try:
            q=float(t.get("q",0))
        except (TypeError,ValueError):
            continue
        if q>0:
            rows.append((q,s))
    rows.sort(reverse=True)
    chosen=[s for _,s in rows[:limit]]
    if "BTCUSDT" not in chosen:
        chosen.append("BTCUSDT")
    return chosen[:limit]

async def get_universe(limit):
    url=MARKET+"?streams=!ticker@arr"
    async with websockets.connect(url,open_timeout=15,close_timeout=3,ping_interval=20,ping_timeout=20,max_size=8*1024*1024) as ws:
        while True:
            msg=json.loads(await asyncio.wait_for(ws.recv(),timeout=20))
            data=msg.get("data",msg)
            if isinstance(data,list) and data:
                return choose_symbols(data,limit)

def save_state(path, symbols, buffers, last_open, gap_events):
    path.parent.mkdir(parents=True,exist_ok=True)
    payload={"created_utc":utc(),"symbols":symbols,
             "buffers":{s:list(buffers[s]) for s in symbols},
             "last_open":last_open,"gap_events":gap_events[-500:]}
    tmp=path.with_suffix(path.suffix+".tmp")
    with gzip.open(tmp,"wt",encoding="utf-8") as f:
        json.dump(payload,f,separators=(",",":"))
    os.replace(tmp,path)

def load_state(path):
    if not path.exists():
        return None
    try:
        with gzip.open(path,"rt",encoding="utf-8") as f:
            obj=json.load(f)
        symbols=obj.get("symbols")
        raw=obj.get("buffers")
        last=obj.get("last_open")
        if not isinstance(symbols,list) or not symbols or not isinstance(raw,dict) or not isinstance(last,dict):
            return None
        buffers={}
        for sym in symbols:
            rows=raw.get(sym,[])
            if not isinstance(rows,list) or len(rows)>HORIZON+2:
                return None
            opens=[int(r[0]) for r in rows]
            if any(opens[i]-opens[i-1]!=60000 for i in range(1,len(opens))):
                return None
            if rows and last.get(sym) is not None and int(last[sym])!=opens[-1]:
                return None
            buffers[sym]=deque(rows,maxlen=HORIZON+2)
            last[sym]=int(last[sym]) if last.get(sym) is not None else (opens[-1] if opens else None)
        return symbols,buffers,last,list(obj.get("gap_events",[]))
    except Exception as exc:
        print(json.dumps({"event":"STATE_REJECTED","utc":utc(),"reason":str(exc)},sort_keys=True),flush=True)
        return None

def fetch_rest_history(symbol):
    """Fetch real, closed Binance USD-M 1m candles; never synthesize missing bars."""
    url=("https://fapi.binance.com/fapi/v1/klines?symbol="+symbol
         +"&interval=1m&limit=1081")
    req=Request(url,headers={"User-Agent":"PUMP32-readonly-research/1.0"})
    with urlopen(req,timeout=20) as response:
        rows=json.loads(response.read().decode("utf-8"))
    now_ms=int(time.time()*1000)
    closed=[r for r in rows if int(r[6]) < now_ms]
    closed=closed[-HORIZON:]
    if len(closed)!=HORIZON:
        raise RuntimeError(f"{symbol}: expected {HORIZON} closed REST candles, got {len(closed)}")
    opens=[int(r[0]) for r in closed]
    if any(opens[i]-opens[i-1]!=60000 for i in range(1,len(opens))):
        raise RuntimeError(f"{symbol}: REST history contains a 1m gap")
    packed=[]
    for r in closed:
        packed.append([int(r[0]),str(r[1]),str(r[2]),str(r[3]),str(r[4]),str(r[5]),
                       int(r[6]),str(r[7]),int(r[8]),str(r[9]),str(r[10]),str(r[11])])
    return packed, opens[-1]

async def bootstrap_rest(symbols):
    """Parallel REST bootstrap so the 18h rule does not require waiting 18h live."""
    semaphore=asyncio.Semaphore(5)
    async def one(sym):
        async with semaphore:
            return await asyncio.to_thread(fetch_rest_history,sym)
    results=await asyncio.gather(*(one(s) for s in symbols),return_exceptions=True)
    buffers={s:deque(maxlen=HORIZON+2) for s in symbols}
    last_open={s:None for s in symbols}
    failed=[]
    for sym,result in zip(symbols,results):
        if isinstance(result,Exception):
            failed.append({"symbol":sym,"error":str(result)})
            continue
        rows,last=result
        buffers[sym].extend(rows)
        last_open[sym]=last
    print(json.dumps({"event":"REST_BOOTSTRAP","utc":utc(),
                      "ready_symbols":sum(len(b)>=HORIZON for b in buffers.values()),
                      "buffer_lengths":{s:len(b) for s,b in buffers.items()},
                      "failed_symbols":failed},sort_keys=True),flush=True)
    return buffers,last_open,failed

async def scan(args):
    signal_path=Path(args.signals); scan_path=Path(args.scans)
    candle_path=Path(args.candles)
    # Start with a fresh top-volume universe and real REST history. A prior
    # checkpoint is retained for audit only; it is never trusted as the live
    # starting point, avoiding stale/overlapping handoff state.
    symbols=await get_universe(args.max_symbols)
    gap_events=[]
    streams="/".join(f"{s.lower()}@kline_1m" for s in symbols)
    url=MARKET+"?streams="+quote(streams,safe="@/")
    deadline=time.time()+args.minutes*60
    messages=0; closed_total=0; signals=set()
    last_checkpoint=0; last_report=0; scans=0
    try:
        async with websockets.connect(url,open_timeout=20,close_timeout=5,ping_interval=20,ping_timeout=20,max_size=8*1024*1024) as ws:
            # Subscribe first, then fetch REST history while the socket buffers
            # incoming closed candles. This minimizes the REST-to-WS handoff gap.
            buffers,last_open,bootstrap_failures=await bootstrap_rest(symbols)
            ready_after_bootstrap=sum(len(b)>=HORIZON for b in buffers.values())
            if ready_after_bootstrap == 0:
                # Do not waste a six-hour runner when the host cannot reach
                # Binance REST; publish a clear failed-bootstrap summary.
                print(json.dumps({"event":"BOOTSTRAP_ABORT","reason":"no symbol has 1080 verified REST candles",
                                  "failed_symbols":len(bootstrap_failures),"utc":utc()},sort_keys=True),flush=True)
                deadline=time.time()
            while time.time()<deadline:
                try:
                    raw=await asyncio.wait_for(ws.recv(),timeout=35)
                except asyncio.TimeoutError:
                    print(json.dumps({"event":"WS_TIMEOUT","utc":utc(),"messages":messages},sort_keys=True),flush=True)
                    if time.time()-last_checkpoint>=CHECKPOINT_SECONDS:
                        save_state(candle_path,symbols,buffers,last_open,gap_events)
                        last_checkpoint=time.time()
                    continue
                messages+=1
                msg=json.loads(raw); data=msg.get("data",msg)
                if not isinstance(data,dict) or data.get("e")!="kline":
                    continue
                k=data.get("k",{}); sym=k.get("s") or data.get("s")
                if sym not in buffers or not k.get("x"):
                    continue
                op=int(k["t"]); close_ms=int(k["T"])
                prev=last_open[sym]
                if prev is not None and op != int(prev)+60000:
                    missing=(op-int(prev))//60000-1
                    gap_events.append({"symbol":sym,"previous_open_ms":int(prev),
                                       "current_open_ms":op,"gap_minutes":missing,
                                       "detected_utc":utc()})
                    buffers[sym].clear()
                    print(json.dumps({"event":"CANDLE_GAP_RESET","symbol":sym,
                                      "gap_minutes":missing,"utc":utc()},sort_keys=True),flush=True)
                last_open[sym]=op
                row=[op,str(k["o"]),str(k["h"]),str(k["l"]),str(k["c"]),str(k["v"]),
                     close_ms,str(k["q"]),int(k.get("n",0)),str(k.get("V",0)),str(k.get("Q",0)),"0"]
                buf=buffers[sym]
                if buf and int(buf[-1][0])==op:
                    buf[-1]=row
                else:
                    buf.append(row)
                closed_total+=1
                if len(buf)>=HORIZON:
                    rows=list(buf)[-HORIZON:]
                    if all(int(rows[i][0])-int(rows[i-1][0])==60000 for i in range(1,len(rows))):
                        c=[float(x[4]) for x in rows]; lows=[float(x[3]) for x in rows]
                        px=c[-1]
                        r12=px/c[-721]-1.0
                        r3=px/c[-181]-1.0
                        recovery=px/min(lows)-1.0
                        signal_id=f"{sym}:{close_ms}"
                        if r12>=0.0115 and r3<0.5*r12 and recovery>=0.03 and signal_id not in signals:
                            signals.add(signal_id)
                            sig={"signal_id":signal_id,"symbol":sym,"signal_time_utc":utc(close_ms),
                                 "signal_time_ms":close_ms,"entry_price":px,"target_price":px*1.20,
                                 "stop_price":px*0.90,"target_pct":20.0,"stop_pct":-10.0,
                                 "horizon_hours":48,"return_12h_pct":r12*100,
                                 "return_3h_pct":r3*100,"recovery_18h_pct":recovery*100,
                                 "rule":RULE,"status":"UNVALIDATED",
                                 "note":"Signal detected from closed 1m candles; outcome validation pending."}
                            write_jsonl(signal_path,[sig])
                            print(json.dumps({"event":"PUMP32_SIGNAL","signal":sig},sort_keys=True),flush=True)
                now=time.time()
                if now-last_report>=60:
                    scans+=1; last_report=now
                    status={"event":"SCAN_HEARTBEAT","utc":utc(),"symbols":len(symbols),
                            "messages":messages,"closed_klines":closed_total,
                            "ready_symbols":sum(len(x)>=HORIZON for x in buffers.values()),
                            "min_buffer":min((len(x) for x in buffers.values()),default=0),
                            "max_buffer":max((len(x) for x in buffers.values()),default=0),
                            "signals_session":len(signals),"gap_events":len(gap_events)}
                    write_jsonl(scan_path,[status]); print(json.dumps(status,sort_keys=True),flush=True)
                if now-last_checkpoint>=CHECKPOINT_SECONDS:
                    save_state(candle_path,symbols,buffers,last_open,gap_events)
                    last_checkpoint=now
    finally:
        save_state(candle_path,symbols,buffers,last_open,gap_events)
    summary={"mode":"BINANCE_USDM_WS_PUMP32_SIGNAL_ONLY","finished_utc":utc(),
             "requested_minutes":args.minutes,"symbols":symbols,"messages":messages,
             "closed_klines":closed_total,"ready_symbols":sum(len(x)>=HORIZON for x in buffers.values()),
             "buffer_lengths":{s:len(b) for s,b in buffers.items()},
             "signals_detected":len(signals),"gap_events":len(gap_events),
             "signals_file":str(signal_path),"scans_file":str(scan_path),
             "candles_file":str(candle_path),"rule":RULE,
             "continuity":"1080 actual closed REST 1m candles bootstrap each symbol; live WS candles must continue exactly +60,000 ms. Any real gap clears that symbol buffer; no missing bars are fabricated."}
    Path("paper-results/pump_ws_summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"event":"SESSION_SUMMARY",**summary},sort_keys=True),flush=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--minutes",type=int,default=359)
    p.add_argument("--max-symbols",type=int,default=20)
    p.add_argument("--signals",default="paper-results/pump_ws_signals.jsonl")
    p.add_argument("--scans",default="paper-results/pump_ws_scans.jsonl")
    p.add_argument("--features",default="paper-results/pump_ws_features.jsonl")
    p.add_argument("--candles",default="paper-results/pump_ws_candles.json.gz")
    a=p.parse_args()
    if not 1<=a.minutes<=359 or not 1<=a.max_symbols<=50:
        p.error("minutes must be 1..359 and max-symbols 1..50")
    asyncio.run(scan(a))
if __name__=="__main__":
    main()
