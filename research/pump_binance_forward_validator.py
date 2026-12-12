#!/usr/bin/env python3
"""PUMP32 forward-validation on Binance USD-M public market data.

Read-only: no API key, no orders. Signals are frozen at the last closed 1m candle.
A signal is TP20_FIRST if +20% trades before -10% within 48h, SL10_FIRST if
-10% trades first, BOTH_SAME_CANDLE if both levels are touched in one candle,
or EXPIRED_NEITHER after 48h. This is validation, not a price forecast.
"""
from __future__ import annotations
import argparse, json, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = "https://fapi.binance.com"
TARGET_PCT = 0.20
STOP_PCT = -0.10
HORIZON_MS = 48 * 60 * 60 * 1000

def utc(ms=None):
    dt = datetime.fromtimestamp((ms if ms is not None else time.time()*1000)/1000, timezone.utc)
    return dt.isoformat(timespec="seconds")

def api(path, params=None, timeout=20):
    url = BASE + path + (("?" + urlencode(params)) if params else "")
    req = Request(url, headers={"User-Agent":"PUMP-forward-validator/1.0"})
    with urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))

def read_jsonl(path):
    if not path.exists(): return []
    out=[]
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try: out.append(json.loads(line))
            except json.JSONDecodeError: pass
    return out

def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp=path.with_suffix(path.suffix+".tmp")
    tmp.write_text("".join(json.dumps(x,sort_keys=True,separators=(",",":"))+"\n" for x in rows),encoding="utf-8")
    tmp.replace(path)

def signal_from_klines(symbol, rows, scan_ms):
    # Binance 1m kline: [open, open, high, low, close, volume, close_time, ...]
    now=int(scan_ms)
    closed=[r for r in rows if int(r[6]) < now]
    if len(closed)<1080: return None, "insufficient_closed_klines"
    w=closed[-1080:]
    if any(int(w[i][0])-int(w[i-1][0])!=60000 for i in range(1,len(w))):
        return None, "non_contiguous_1m_data"
    closes=[float(r[4]) for r in w]
    lows=[float(r[3]) for r in w]
    if min(closes)<=0 or min(lows)<=0: return None, "invalid_price"
    px=closes[-1]
    r12=px/closes[-721]-1.0
    r3=px/closes[-181]-1.0
    recovery=px/min(lows)-1.0
    if r12>=0.0115 and r3<0.5*r12 and recovery>=0.03:
        close_ms=int(w[-1][6])
        return {
            "signal_id":f"{symbol}:{close_ms}", "symbol":symbol,
            "signal_time_utc":utc(close_ms), "signal_time_ms":close_ms,
            "entry_price":px, "target_price":px*(1+TARGET_PCT),
            "stop_price":px*(1+STOP_PCT), "target_pct":TARGET_PCT*100,
            "stop_pct":STOP_PCT*100, "horizon_hours":48,
            "return_12h_pct":r12*100, "return_3h_pct":r3*100,
            "recovery_18h_pct":recovery*100,
            "rule":"PUMP32 r12>=1.15%; r3<0.5*r12; recovery18>=3%",
            "status":"OPEN", "last_checked_open_ms":close_ms,
            "max_high":px, "min_low":px, "outcome":None
        }, "signal"
    return None, "no_signal"

def advance_signal(sig, now_ms):
    if sig["status"]!="OPEN": return False
    start=int(sig["last_checked_open_ms"])+1
    end=min(int(now_ms),int(sig["signal_time_ms"])+HORIZON_MS)
    if end < start: return False
    rows=api("/fapi/v1/klines",{"symbol":sig["symbol"],"interval":"1m","startTime":start,"endTime":end,"limit":1000})
    changed=False
    for r in rows:
        open_ms=int(r[0])
        if open_ms<=int(sig["last_checked_open_ms"]): continue
        # Only classify outcomes on fully closed 1m candles; never use a still-forming bar.
        if int(r[6]) >= int(now_ms):
            continue
        high,low=float(r[2]),float(r[3])
        sig["max_high"]=max(float(sig["max_high"]),high)
        sig["min_low"]=min(float(sig["min_low"]),low)
        hit_tp=high>=float(sig["target_price"])
        hit_sl=low<=float(sig["stop_price"])
        sig["last_checked_open_ms"]=open_ms
        sig["last_checked_at_utc"]=utc(open_ms)
        changed=True
        if hit_tp and hit_sl:
            sig.update(status="CLOSED",outcome="BOTH_SAME_CANDLE",outcome_time_utc=utc(open_ms),outcome_note="1m candle touched both barriers; order unknown")
            break
        if hit_tp:
            sig.update(status="CLOSED",outcome="TP20_FIRST",outcome_time_utc=utc(open_ms))
            break
        if hit_sl:
            sig.update(status="CLOSED",outcome="SL10_FIRST",outcome_time_utc=utc(open_ms))
            break
    if sig["status"]=="OPEN" and int(now_ms)>=int(sig["signal_time_ms"])+HORIZON_MS:
        sig.update(status="CLOSED",outcome="EXPIRED_NEITHER",outcome_time_utc=utc(int(sig["signal_time_ms"])+HORIZON_MS))
        changed=True
    return changed

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--minutes",type=int,default=60)
    p.add_argument("--interval",type=int,default=60)
    p.add_argument("--max-symbols",type=int,default=20)
    p.add_argument("--signals",default="paper-results/pump_live_signals.jsonl")
    p.add_argument("--scans",default="paper-results/pump_live_scans.jsonl")
    a=p.parse_args()
    if not (1<=a.minutes<=360 and a.interval>=15 and a.max_symbols>=1):
        p.error("minutes 1..360, interval >=15, max-symbols >=1 required")
    sig_path,scan_path=Path(a.signals),Path(a.scans)
    signals=read_jsonl(sig_path); known={x["signal_id"] for x in signals}
    deadline=time.time()+a.minutes*60
    scans=0
    while time.time()<deadline:
        cycle_start=time.time(); now_ms=int(cycle_start*1000); errors=[]
        try:
            info=api("/fapi/v1/exchangeInfo")
            tradable={x["symbol"] for x in info["symbols"] if x.get("quoteAsset")=="USDT" and x.get("contractType")=="PERPETUAL" and x.get("status")=="TRADING"}
            tickers=api("/fapi/v1/ticker/24hr")
            ranked=sorted((x for x in tickers if x.get("symbol") in tradable),key=lambda x:float(x.get("quoteVolume",0)),reverse=True)
            symbols=[x["symbol"] for x in ranked[:a.max_symbols]]
        except Exception as e:
            symbols=[]; errors.append("universe:"+repr(e))
        new=[]
        for symbol in symbols:
            try:
                rows=api("/fapi/v1/klines",{"symbol":symbol,"interval":"1m","limit":1081})
                sig,status=signal_from_klines(symbol,rows,now_ms)
                if sig and sig["signal_id"] not in known:
                    signals.append(sig); known.add(sig["signal_id"]); new.append(sig)
            except Exception as e: errors.append(symbol+":"+repr(e))
        validations=0
        for sig in signals:
            if sig["status"]=="OPEN":
                try:
                    if advance_signal(sig,now_ms): validations+=1
                except Exception as e: errors.append("validate:"+sig["signal_id"]+":"+repr(e))
        scans+=1
        scan={"scan_time_utc":utc(now_ms),"symbols_scanned":len(symbols),"new_signals":len(new),
              "open_signals":sum(x["status"]=="OPEN" for x in signals),
              "closed_signals":sum(x["status"]=="CLOSED" for x in signals),
              "validation_updates":validations,"errors":errors}
        old=read_jsonl(scan_path); old.append(scan)
        write_jsonl(sig_path,signals); write_jsonl(scan_path,old)
        print(json.dumps(scan,sort_keys=True),flush=True)
        sleep=max(0,a.interval-(time.time()-cycle_start))
        if time.time()+sleep<deadline: time.sleep(sleep)
    write_jsonl(sig_path,signals)
    write_jsonl(scan_path,read_jsonl(scan_path))
    counts={}
    for x in signals:
        if x["status"]=="CLOSED": counts[x["outcome"]]=counts.get(x["outcome"],0)+1
    report={"mode":"BINANCE_PUBLIC_READ_ONLY_PUMP32_FORWARD_VALIDATION","started_session_utc":utc(int((deadline-a.minutes*60)*1000)),
            "finished_session_utc":utc(),"session_minutes":a.minutes,"scans":scans,
            "symbols_per_scan":a.max_symbols,"total_signals":len(signals),
            "open_signals":sum(x["status"]=="OPEN" for x in signals),
            "closed_outcomes":counts,"signals_file":str(sig_path),"scans_file":str(scan_path),
            "note":"+20% is the historical event threshold, not a forecast. No orders placed."}
    Path("paper-results/pump_live_summary.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,sort_keys=True),flush=True)

if __name__=="__main__": main()
