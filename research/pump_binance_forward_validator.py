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

BASES = ("https://fapi.binance.com", "https://fapi1.binance.com", "https://fapi2.binance.com", "https://fapi3.binance.com", "https://fapi4.binance.com")
TARGET_PCT = 0.20
STOP_PCT = -0.10
HORIZON_MS = 48 * 60 * 60 * 1000

def utc(ms=None):
    dt = datetime.fromtimestamp((ms if ms is not None else time.time()*1000)/1000, timezone.utc)
    return dt.isoformat(timespec="seconds")

def api(path, params=None, timeout=20):
    last_error = None
    for base in BASES:
        url = base + path + (("?" + urlencode(params)) if params else "")
        req = Request(url, headers={"User-Agent":"PUMP-forward-validator/1.0"})
        try:
            with urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as exc:
            last_error = exc
    raise RuntimeError(f"all Binance USD-M REST hosts failed for {path}: {last_error!r}")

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

def append_jsonl(path, rows):
    if not rows: return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a",encoding="utf-8") as f:
        for row in rows: f.write(json.dumps(row,sort_keys=True,separators=(",",":"))+"\n")


def calculate_features(symbol, rows, scan_ms, open_interest=None, premium=None, btc_context=None):
    closed=[r for r in rows if int(r[6]) < scan_ms]
    if len(closed)<1080: return None
    w=closed[-1080:]
    c=[float(r[4]) for r in w]; h=[float(r[2]) for r in w]; lo=[float(r[3]) for r in w]
    v=[float(r[5]) for r in w]; qv=[float(r[7]) for r in w]
    taker_q=[float(r[10]) for r in w]
    if min(c)<=0 or any(x<0 for x in v): return None
    def ret(n): return (c[-1]/c[-1-n]-1)*100 if c[-1-n]>0 else None
    def rsi(n=14):
        dif=[c[i]-c[i-1] for i in range(len(c)-n,len(c))]
        gains=sum(max(x,0) for x in dif)/n; losses=sum(max(-x,0) for x in dif)/n
        return 100.0 if losses==0 and gains>0 else (50.0 if gains==losses==0 else 100-100/(1+gains/losses))
    trs=[]
    for i in range(len(w)-14,len(w)):
        prev=c[i-1]; trs.append(max(h[i]-lo[i],abs(h[i]-prev),abs(lo[i]-prev)))
    atr=sum(trs)/len(trs)
    vol5=sum(v[-5:]); vol_prev30=sum(v[-35:-5])/6 if len(v)>=35 else 0
    qv5=sum(qv[-5:]); qv_prev30=sum(qv[-35:-5])/6 if len(qv)>=35 else 0
    total_q=sum(qv[-60:]); taker_ratio=sum(taker_q[-60:])/total_q if total_q else None
    p=premium or {}
    return {
      "scan_time_utc":utc(scan_ms),"scan_time_ms":scan_ms,"bar_close_time_utc":utc(int(w[-1][6])),
      "symbol":symbol,"close":c[-1],"return_5m_pct":ret(5),"return_15m_pct":ret(15),
      "return_1h_pct":ret(60),"return_3h_pct":ret(180),"return_4h_pct":ret(240),"return_6h_pct":ret(360),
      "return_12h_pct":ret(720),"return_18h_pct":ret(1080-1),
      "rsi14":rsi(),"atr14_pct":atr/c[-1]*100,
      "realized_vol_1h_pct":(sum((c[i]/c[i-1]-1)**2 for i in range(len(c)-60,len(c)))**0.5)*100,
      "realized_vol_4h_pct":(sum((c[i]/c[i-1]-1)**2 for i in range(len(c)-240,len(c)))**0.5)*100,
      "volume_5m":vol5,"volume_5m_vs_prev30m_avg_ratio":vol5/vol_prev30 if vol_prev30 else None,
      "quote_volume_5m":qv5,"quote_volume_5m_vs_prev30m_avg_ratio":qv5/qv_prev30 if qv_prev30 else None,
      "quote_volume_1h":total_q,"taker_buy_quote_ratio_1h":taker_ratio,
      "open_interest":open_interest,"funding_rate":p.get("lastFundingRate"),
      "mark_price":p.get("markPrice"),"index_price":p.get("indexPrice"),
      "mark_index_premium_pct":((float(p["markPrice"])/float(p["indexPrice"])-1)*100 if p.get("markPrice") and p.get("indexPrice") and float(p["indexPrice"]) else None),
      "btc_context":btc_context or {}
    }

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
    p.add_argument("--features",default="paper-results/pump_live_features.jsonl")
    a=p.parse_args()
    if not (1<=a.minutes<=360 and a.interval>=15 and a.max_symbols>=1):
        p.error("minutes 1..360, interval >=15, max-symbols >=1 required")
    sig_path,scan_path,feature_path=Path(a.signals),Path(a.scans),Path(a.features)
    signals=read_jsonl(sig_path); known={x["signal_id"] for x in signals}
    deadline=time.time()+a.minutes*60
    scans=0
    feature_rows_total=len(read_jsonl(feature_path))
    while time.time()<deadline:
        cycle_start=time.time(); now_ms=int(cycle_start*1000); errors=[]
        try:
            info=api("/fapi/v1/exchangeInfo")
            tradable={x["symbol"] for x in info["symbols"] if x.get("quoteAsset")=="USDT" and x.get("contractType")=="PERPETUAL" and x.get("status")=="TRADING"}
            tickers=api("/fapi/v1/ticker/24hr")
            ranked=sorted((x for x in tickers if x.get("symbol") in tradable),key=lambda x:float(x.get("quoteVolume",0)),reverse=True)
            symbols=[x["symbol"] for x in ranked[:a.max_symbols]]
            if "BTCUSDT" in tradable and "BTCUSDT" not in symbols: symbols.append("BTCUSDT")
            premium_rows=api("/fapi/v1/premiumIndex")
            premium_map={x.get("symbol"):x for x in premium_rows if isinstance(x,dict)}
        except Exception as e:
            symbols=[]; errors.append("universe:"+repr(e))
        new=[]; per_symbol_rows=[]
        btc_context={}
        for symbol in symbols:
            try:
                rows=api("/fapi/v1/klines",{"symbol":symbol,"interval":"1m","limit":1081})
                sig,status=signal_from_klines(symbol,rows,now_ms)
                oi=None
                try: oi=float(api("/fapi/v1/openInterest",{"symbol":symbol}).get("openInterest"))
                except Exception as oe: errors.append(symbol+":open_interest:"+repr(oe))
                feat=calculate_features(symbol,rows,now_ms,oi,premium_map.get(symbol),btc_context)
                if feat:
                    per_symbol_rows.append(feat)
                    if symbol=="BTCUSDT": btc_context={"btc_return_1h_pct":feat["return_1h_pct"],"btc_return_4h_pct":feat["return_4h_pct"],"btc_rsi14":feat["rsi14"],"btc_atr14_pct":feat["atr14_pct"]}
                if sig and sig["signal_id"] not in known:
                    signals.append(sig); known.add(sig["signal_id"]); new.append(sig)
            except Exception as e: errors.append(symbol+":"+repr(e))
        # Attach BTC regime to every symbol row after BTC has been processed.
        for fr in per_symbol_rows:
            fr["btc_context"]=btc_context
            fr["signal_now"]=any(s["symbol"]==fr["symbol"] and s["signal_time_ms"]==int(fr["bar_close_time_utc"].replace("-","").replace(":","").replace("+00:00","")) for s in [])
        signal_symbols={s["symbol"] for s in new}
        for fr in per_symbol_rows: fr["signal_now"]=fr["symbol"] in signal_symbols
        append_jsonl(feature_path,per_symbol_rows)
        feature_rows_total += len(per_symbol_rows)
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
            "symbols_per_scan":a.max_symbols,"feature_rows_total":feature_rows_total,"features_file":str(feature_path),"total_signals":len(signals),
            "open_signals":sum(x["status"]=="OPEN" for x in signals),
            "closed_outcomes":counts,"signals_file":str(sig_path),"scans_file":str(scan_path),
            "note":"+20% is the historical event threshold, not a forecast. No orders placed."}
    Path("paper-results/pump_live_summary.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,sort_keys=True),flush=True)

if __name__=="__main__": main()
