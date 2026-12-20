#!/usr/bin/env python3
"""PUMP32: Binance live klines + independently archived Binance Futures trades.

The historical seed is rebuilt from CryptoHFTData Binance Futures public trades.
Every seeded minute must contain real trades; no candle is synthesized. The seed
is accepted only after its hourly archive overlaps and matches Binance live
kline OHLC, then the live stream continues from the next minute.
"""
from __future__ import annotations
import argparse, asyncio, csv, io, json, time, urllib.parse, urllib.request, urllib.error, zipfile
import threading
from collections import deque
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone, timedelta
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
import websockets

MARKET = "wss://fstream.binance.com/market/stream"
DATA = "https://api.cryptohftdata.com/v1/download"
RULE = "PUMP32: return_12h>=1.15%; return_3h<0.5*return_12h; recovery_from_18h_low>=3%"
HORIZON = 1080
RATE_LOCK = threading.Lock()
NEXT_REQUEST = 0.0

def utc(ms=None):
    return datetime.fromtimestamp((ms if ms is not None else time.time()*1000)/1000, timezone.utc).isoformat(timespec="seconds")

def write_jsonl(path, row):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("a",encoding="utf-8") as f:
        f.write(json.dumps(row,sort_keys=True,separators=(",",":"))+"\n")
        f.flush()

def rate_limited_get(url, timeout=45):
    global NEXT_REQUEST
    last_error=None
    for attempt in range(5):
        with RATE_LOCK:
            wait=max(0.0,NEXT_REQUEST-time.monotonic())
            if wait: time.sleep(wait)
            NEXT_REQUEST=time.monotonic()+1.05
        req=urllib.request.Request(url,headers={"User-Agent":"PUMP32-Binance-history-bootstrap/1.0"})
        try:
            with urllib.request.urlopen(req,timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            last_error=e
            if e.code==429:
                retry=int(e.headers.get("Retry-After","5"))
                time.sleep(max(2,retry))
                continue
            raise
        except Exception as e:
            last_error=e
            if attempt<4: time.sleep(2*(attempt+1))
    raise RuntimeError(f"download failed after retries: {last_error!r}")

def hour_file(symbol, hour_ms):
    dt=datetime.fromtimestamp(hour_ms/1000,timezone.utc)
    return f"binance_futures/{dt:%Y-%m-%d}/{dt:%H}/{symbol}_trades.parquet"

def download_hour(symbol, hour_ms, prefetched=None):
    key=(symbol,hour_ms)
    if prefetched and key in prefetched:
        return prefetched[key]
    path=hour_file(symbol,hour_ms)
    url=DATA+"?"+urllib.parse.urlencode({"file":path})
    return rate_limited_get(url)

def trades_to_bars(body):
    table=pq.read_table(io.BytesIO(body))
    data=table.to_pydict()
    times=np.asarray(data["trade_time"],dtype=np.int64)
    prices=np.asarray(data["price"],dtype=np.float64)
    qty=np.asarray(data["quantity"],dtype=np.float64)
    ids=np.asarray(data.get("trade_id",np.arange(len(times))),dtype=np.int64)
    kinds=np.asarray(data.get("order_type",["MARKET"]*len(times)))
    valid=(kinds!="NA") & np.isfinite(prices) & (prices>0) & np.isfinite(qty) & (qty>0)
    times=times[valid]; prices=prices[valid]; qty=qty[valid]; ids=ids[valid]
    if len(times)==0:
        return {},0
    order=np.lexsort((ids,times))
    times=times[order]; prices=prices[order]; qty=qty[order]
    minute=(times//60000)*60000
    unique,starts=np.unique(minute,return_index=True)
    ends=np.r_[starts[1:],len(minute)]
    highs=np.maximum.reduceat(prices,starts)
    lows=np.minimum.reduceat(prices,starts)
    volumes=np.add.reduceat(qty,starts)
    bars={}
    for i,m in enumerate(unique):
        a=int(starts[i]); z=int(ends[i]-1)
        bars[int(m)]={"open_time":int(m),"open":float(prices[a]),
                      "high":float(highs[i]),"low":float(lows[i]),
                      "close":float(prices[z]),"volume":float(volumes[i])}
    return bars,len(times)


def load_binance_vision_bars(symbol, start_ms, end_ms):
    """Read official Binance USD-M daily 1m klines for independent gap repair.

    Only completed UTC days are expected to be available. These are real
    exchange-published OHLC records, never interpolated or forward-filled.
    """
    start_day=datetime.fromtimestamp(start_ms/1000,timezone.utc).date()
    end_day=datetime.fromtimestamp(end_ms/1000,timezone.utc).date()
    day=start_day; bars={}; loaded_days=[]
    while day<=end_day:
        date_text=day.isoformat()
        filename=f"{symbol}-1m-{date_text}.zip"
        url=("https://data.binance.vision/data/futures/um/daily/klines/"
             f"{symbol}/1m/{filename}")
        try:
            body=rate_limited_get(url,timeout=60)
            with zipfile.ZipFile(io.BytesIO(body)) as archive:
                csv_names=[n for n in archive.namelist() if n.lower().endswith(".csv")]
                if not csv_names:
                    raise RuntimeError(f"Binance Vision archive has no CSV: {filename}")
                with archive.open(csv_names[0]) as raw:
                    reader=csv.reader(io.TextIOWrapper(raw,encoding="utf-8"))
                    for row in reader:
                        if not row or not row[0].strip().isdigit():
                            continue
                        op=int(row[0]);
                        if op<start_ms or op>end_ms or len(row)<6:
                            continue
                        bars[op]={"open_time":op,"open":float(row[1]),
                                  "high":float(row[2]),"low":float(row[3]),
                                  "close":float(row[4]),"volume":float(row[5])}
            loaded_days.append(date_text)
        except urllib.error.HTTPError as exc:
            if exc.code!=404: raise
        day+=timedelta(days=1)
    return bars,loaded_days

def load_symbol_history(symbol, target_hour_ms, prefetched):
    start_hour=target_hour_ms-17*3600_000
    bars={}; total_bytes=0; total_trades=0
    for i in range(18):
        h=start_hour+i*3600_000
        body=download_hour(symbol,h,prefetched)
        total_bytes+=len(body)
        hour_bars,n=trades_to_bars(body)
        total_trades+=n
        bars.update(hour_bars)
    # 18 hourly files contain exactly 18*60 = 1080 minute opens.
    # The final minute is target_hour_ms + 59 minutes (not +60 minutes).
    expected=list(range(start_hour,target_hour_ms+3600_000-60_000,60_000))
    missing_before=[m for m in expected if m not in bars]
    vision_days=[]; vision_added=0
    if missing_before:
        vision_bars,vision_days=load_binance_vision_bars(symbol,expected[0],expected[-1])
        # Cross-check every shared minute before using the independent source.
        common=set(bars).intersection(vision_bars)
        mismatches=[m for m in common if not same_ohlc(bars[m],vision_bars[m])]
        if mismatches:
            raise RuntimeError(f"Binance Vision OHLC mismatch on {len(mismatches)} overlapping minutes; first={mismatches[:5]}")
        for minute in missing_before:
            if minute in vision_bars:
                bars[minute]=vision_bars[minute]
                vision_added+=1
    missing=[m for m in expected if m not in bars]
    if missing:
        raise RuntimeError(f"missing real OHLC minute buckets after Binance Vision fallback: {len(missing)}; first={missing[:5]}")
    # Hourly trade exports may contain boundary spillover rows from the
    # adjacent hour. Keep only the exact 1080 requested minute opens.
    bars={m:bars[m] for m in expected}
    if len(bars)!=HORIZON:
        raise RuntimeError(f"expected exactly {HORIZON} minute bars, got {len(bars)}")
    return {"bars":[bars[m] for m in expected],"bytes":total_bytes,"trades":total_trades,
            "start_ms":start_hour,"end_ms":expected[-1],
            "binance_vision_days":vision_days,"binance_vision_fallback_minutes":vision_added}

def choose_symbols(tickers, limit):
    rows=[]
    for t in tickers:
        sym=str(t.get("s",""))
        if not sym.endswith("USDT") or not sym[:-4].isalnum(): continue
        try: q=float(t.get("q",0))
        except (TypeError,ValueError): continue
        if q>0: rows.append((q,sym))
    rows.sort(reverse=True)
    chosen=[s for _,s in rows[:limit]]
    if "BTCUSDT" not in chosen: chosen.append("BTCUSDT")
    return chosen[:limit]

async def get_universe(limit):
    async with websockets.connect(MARKET+"?streams=!ticker@arr",open_timeout=20,
            close_timeout=5,ping_interval=20,ping_timeout=20,max_size=8*1024*1024) as ws:
        while True:
            msg=json.loads(await asyncio.wait_for(ws.recv(),timeout=25))
            data=msg.get("data",msg)
            if isinstance(data,list) and data:
                return choose_symbols(data,limit)

def target_hour_for_start():
    # Select the current UTC hour as the final hour of the 18-hour seed.
    # wait_for_sentinel() deliberately waits until that hourly Parquet file
    # is published. Meanwhile the WebSocket is already buffering live 1m
    # klines, so the completed archive hour overlaps the captured live tape.
    # This provides >=5 independent overlap bars without fabricating data.
    now=datetime.now(timezone.utc)
    h=now.replace(minute=0,second=0,microsecond=0)
    return int(h.timestamp()*1000)

async def wait_for_sentinel(symbols,target_hour_ms,max_wait_minutes):
    sentinel="BTCUSDT" if "BTCUSDT" in symbols else symbols[0]
    deadline=time.time()+max_wait_minutes*60
    while time.time()<deadline:
        try:
            body=await asyncio.to_thread(download_hour,sentinel,target_hour_ms,{})
            # Validate that the file is a readable Parquet object before declaring it ready.
            table=pq.read_table(io.BytesIO(body),columns=["trade_time","price"])
            if table.num_rows>0:
                return {(sentinel,target_hour_ms):body},time.time()
        except urllib.error.HTTPError as e:
            if e.code not in (404,): raise
        except Exception:
            pass
        print(json.dumps({"event":"WAITING_FOR_HOURLY_ARCHIVE","symbol":sentinel,
                          "target_hour_utc":utc(target_hour_ms),"utc":utc()},sort_keys=True),flush=True)
        await asyncio.sleep(60)
    raise TimeoutError("CryptoHFTData current-hour Binance Futures file did not publish before timeout")

def same_ohlc(a,b):
    for k in ("open","high","low","close"):
        x=float(a[k]); y=float(b[k])
        if abs(x-y)>max(1e-9,abs(y)*1e-9): return False
    return True

def make_signal(symbol,bar,buf,signal_path,signals_seen,active_episodes):
    if len(buf)<HORIZON: return None
    rows=list(buf)
    if any(rows[i]["open_time"]-rows[i-1]["open_time"]!=60000 for i in range(1,len(rows))):
        active_episodes.discard(symbol)
        return None
    closes=[x["close"] for x in rows]; lows=[x["low"] for x in rows]
    px=closes[-1]
    r12=px/closes[-721]-1.0
    r3=px/closes[-181]-1.0
    recovery=px/min(lows)-1.0
    qualifies=(r12>=0.0115 and r3<0.5*r12 and recovery>=0.03)
    if not qualifies:
        active_episodes.discard(symbol)
        return None
    # One event per uninterrupted qualifying episode, not one alert per minute.
    if symbol in active_episodes:
        return None
    active_episodes.add(symbol)
    sid=f"{symbol}:{bar['open_time']+59999}"
    if sid in signals_seen: return None
    signals_seen.add(sid)
    sig={"signal_id":sid,"symbol":symbol,"signal_time_utc":utc(bar["open_time"]+59999),
         "signal_time_ms":bar["open_time"]+59999,"entry_price":px,
         "target_price":px*1.20,"stop_price":px*0.90,"target_pct":20.0,
         "stop_pct":-10.0,"horizon_hours":48,"return_12h_pct":r12*100,
         "return_3h_pct":r3*100,"recovery_18h_pct":recovery*100,
         "rule":RULE,"status":"UNVALIDATED",
         "history_source":"CryptoHFTData Binance Futures trades, OHLC matched against live Binance klines"}
    write_jsonl(signal_path,sig)
    print(json.dumps({"event":"PUMP32_SIGNAL","signal":sig},sort_keys=True),flush=True)
    return sig

async def scan(args):
    signals_path=Path(args.signals); scans_path=Path(args.scans); summary_path=Path(args.summary)
    symbols=await get_universe(args.max_symbols)
    target_hour=target_hour_for_start()
    live={s:{} for s in symbols}
    queue=asyncio.Queue(maxsize=20000)
    gap_events=[]; signals_seen=set(); active_episodes=set(); buffers={}; last_processed={}
    ws_streams="/".join(f"{s.lower()}@kline_1m" for s in symbols)
    ws_url=MARKET+"?streams="+urllib.parse.quote(ws_streams,safe="@/")
    stop_reader=False

    async def reader():
        while not stop_reader:
            try:
                async with websockets.connect(ws_url,open_timeout=20,close_timeout=5,
                        ping_interval=20,ping_timeout=20,max_size=8*1024*1024) as ws:
                    print(json.dumps({"event":"BINANCE_WS_CONNECTED","utc":utc(),"symbols":symbols},sort_keys=True),flush=True)
                    while not stop_reader:
                        raw=await asyncio.wait_for(ws.recv(),timeout=35)
                        msg=json.loads(raw); data=msg.get("data",msg)
                        if not isinstance(data,dict) or data.get("e")!="kline": continue
                        k=data.get("k",{}); sym=k.get("s") or data.get("s")
                        if sym not in live or not k.get("x"): continue
                        bar={"open_time":int(k["t"]),"open":float(k["o"]),"high":float(k["h"]),
                             "low":float(k["l"]),"close":float(k["c"]),"volume":float(k["v"])}
                        live[sym][bar["open_time"]]=bar
                        if len(live[sym])>1500:
                            for old in sorted(live[sym])[:-1200]: live[sym].pop(old,None)
                        await queue.put((sym,bar))
            except asyncio.TimeoutError:
                continue
            except Exception as exc:
                print(json.dumps({"event":"BINANCE_WS_RECONNECT","utc":utc(),"error":repr(exc)},sort_keys=True),flush=True)
                await asyncio.sleep(5)

    reader_task=asyncio.create_task(reader())
    started=time.time()
    ready={}; rejected={}; overlap_counts={}; total_bytes=0; total_trades=0
    fatal_error=None
    try:
        prefetched,archive_ready_time=await wait_for_sentinel(symbols,target_hour,args.archive_wait_minutes)
        print(json.dumps({"event":"HOURLY_ARCHIVE_READY","utc":utc(),
                          "target_hour_utc":utc(target_hour),"wait_seconds":round(archive_ready_time-started,1)},sort_keys=True),flush=True)
        loop=asyncio.get_running_loop()
        results={}
        with ThreadPoolExecutor(max_workers=args.download_workers) as pool:
            future_map={pool.submit(load_symbol_history,s,target_hour,prefetched):s for s in symbols}
            for fut in as_completed(future_map):
                sym=future_map[fut]
                try: results[sym]=fut.result()
                except Exception as exc: rejected[sym]=repr(exc)
        for sym in symbols:
            if sym not in results: continue
            hist=results[sym]; archive=hist["bars"]; by_open={b["open_time"]:b for b in archive}
            live_copy=dict(live[sym])
            overlap=sorted(set(by_open).intersection(live_copy))
            if len(overlap)<5:
                rejected[sym]=f"insufficient_live_overlap:{len(overlap)}"
                continue
            mismatches=[m for m in overlap if not same_ohlc(by_open[m],live_copy[m])]
            if mismatches:
                rejected[sym]=f"live_ohlc_mismatch:{len(mismatches)}/{len(overlap)}"
                continue
            overlap_counts[sym]=len(overlap)
            buf=deque(archive,maxlen=HORIZON)
            archive_end=archive[-1]["open_time"]
            post_live=[live_copy[m] for m in sorted(live_copy) if m>archive_end]
            if not post_live:
                rejected[sym]="no_live_candle_after_archive_end"
                continue
            last=archive_end
            continuity_ok=True
            for bar in post_live:
                op=bar["open_time"]
                if op==last: continue
                if op<last: continue
                if op!=last+60000:
                    continuity_ok=False
                    break
                buf.append(bar); last=op
                make_signal(sym,bar,buf,signals_path,signals_seen,active_episodes)
            if not continuity_ok:
                rejected[sym]="live_post_archive_gap"
                continue
            buffers[sym]=buf; last_processed[sym]=last
            ready[sym]={"history_minutes":HORIZON,"overlap_minutes":len(overlap),
                        "archive_bytes":hist["bytes"],"trade_rows":hist["trades"],
                        "binance_vision_days":hist.get("binance_vision_days",[]),
                        "binance_vision_fallback_minutes":hist.get("binance_vision_fallback_minutes",0),
                        "last_open_ms":last}
            total_bytes+=hist["bytes"]; total_trades+=hist["trades"]
            print(json.dumps({"event":"SYMBOL_BOOTSTRAP_READY","symbol":sym,
                              "history_minutes":HORIZON,"overlap_minutes":len(overlap),
                              "last_open_utc":utc(last)},sort_keys=True),flush=True)
        print(json.dumps({"event":"BOOTSTRAP_COMPLETE","utc":utc(),"ready_symbols":len(ready),
                          "rejected":rejected,"total_archive_bytes":total_bytes,
                          "total_trade_rows":total_trades},sort_keys=True),flush=True)
        if not ready:
            raise RuntimeError("no symbol passed 1080-minute history and live-overlap validation")

        # Drop bootstrap-era queue entries already represented by the seeded/live snapshot.
        # Keep only strictly newer events and preserve per-symbol timestamp order.
        pending=[]
        while True:
            try: pending.append(queue.get_nowait())
            except asyncio.QueueEmpty: break
        queued_count=len(pending)
        pending=[(s,b) for s,b in pending if s in last_processed and b["open_time"]>last_processed[s]]
        discarded_count=queued_count-len(pending)
        pending.sort(key=lambda item:(item[0],item[1]["open_time"]))
        for item in pending:
            try: queue.put_nowait(item)
            except asyncio.QueueFull: break
        print(json.dumps({"event":"BOOTSTRAP_QUEUE_SYNCHRONIZED","discarded":discarded_count,"retained":queue.qsize(),"utc":utc()},sort_keys=True),flush=True)

        deadline=time.time()+args.minutes*60
        last_report=0
        while time.time()<deadline:
            try:
                sym,bar=await asyncio.wait_for(queue.get(),timeout=10)
            except asyncio.TimeoutError:
                sym=None
            if sym in buffers:
                op=bar["open_time"]; prev=last_processed[sym]
                if op>prev:
                    if op==prev+60000:
                        buffers[sym].append(bar); last_processed[sym]=op
                        make_signal(sym,bar,buffers[sym],signals_path,signals_seen,active_episodes)
                    elif op>prev+60000:
                        gap_events.append({"symbol":sym,"previous_open_ms":prev,"current_open_ms":op,
                                           "gap_minutes":(op-prev)//60000-1,"utc":utc()})
                        buffers[sym].clear(); buffers[sym].append(bar); last_processed[sym]=op
                        print(json.dumps({"event":"TRUE_FORWARD_GAP_RESET","symbol":sym,
                                          "gap_minutes":(op-prev)//60000-1,"utc":utc()},sort_keys=True),flush=True)
                elif op==prev:
                    # Duplicate close event: idempotently replace the current last candle.
                    buffers[sym][-1]=bar
                # Older out-of-order events are ignored; they do not erase a valid buffer.
            now=time.time()
            if now-last_report>=60:
                last_report=now
                status={"event":"SCAN_HEARTBEAT","utc":utc(),"symbols":len(symbols),
                        "ready_symbols":sum(len(b)>=HORIZON for b in buffers.values()),
                        "signals_session":len(signals_seen),"gap_events":len(gap_events),
                        "max_buffer":max((len(b) for b in buffers.values()),default=0),
                        "min_buffer":min((len(b) for b in buffers.values()),default=0)}
                write_jsonl(scans_path,status); print(json.dumps(status,sort_keys=True),flush=True)
    except Exception as exc:
        fatal_error=repr(exc)
        print(json.dumps({"event":"SCANNER_ABORTED","utc":utc(),"error":fatal_error},sort_keys=True),flush=True)
    finally:
        stop_reader=True
        reader_task.cancel()
        try: await reader_task
        except BaseException: pass

    summary={"mode":"PUMP32_CRYPTOHFTDATA_BACKFILL_BINANCE_WS_SIGNAL_ONLY",
             "finished_utc":utc(),"requested_minutes":args.minutes,"symbols":symbols,
             "history_source":"CryptoHFTData Binance Futures public trades -> 1m OHLC",
             "live_source":"Binance USD-M Futures market WebSocket kline_1m",
             "target_archive_hour_utc":utc(target_hour),"ready_symbols":len(ready),
             "ready":ready,"rejected":rejected,"overlap_minutes":overlap_counts,
             "archive_bytes":total_bytes,"trade_rows":total_trades,
             "signals_detected":len(signals_seen),"gap_events":len(gap_events),
             "rule":RULE,"history_minutes_required":HORIZON,"fatal_error":fatal_error,
             "continuity":"No synthetic bars. Each history minute must contain real trades; archive OHLC must match overlapping Binance live kline OHLC; post-archive timestamps must be exactly +60000 ms."}
    summary_path.parent.mkdir(parents=True,exist_ok=True)
    summary_path.write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"event":"SESSION_SUMMARY",**summary},sort_keys=True),flush=True)
    if fatal_error: raise SystemExit(2)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--minutes",type=int,default=359)
    p.add_argument("--max-symbols",type=int,default=20)
    p.add_argument("--archive-wait-minutes",type=int,default=100)
    p.add_argument("--download-workers",type=int,default=8)
    p.add_argument("--signals",default="paper-results/pump32_crypto_signals.jsonl")
    p.add_argument("--scans",default="paper-results/pump32_crypto_scans.jsonl")
    p.add_argument("--summary",default="paper-results/pump32_crypto_summary.json")
    a=p.parse_args()
    if not 1<=a.minutes<=359 or not 1<=a.max_symbols<=50 or not 1<=a.archive_wait_minutes<=180:
        p.error("minutes must be 1..359, max-symbols 1..50, archive-wait-minutes 1..180")
    asyncio.run(scan(a))
if __name__=="__main__":
    main()

# History bootstrap is intentionally separate from the legacy Binance-only scanner.

# Keep one push-triggered bootstrap; workflow-dispatch handoffs overlap intentionally.
