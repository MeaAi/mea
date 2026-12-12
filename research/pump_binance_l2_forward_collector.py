#!/usr/bin/env python3
"""Read-only Binance USD-M Futures L2 top-20 depth snapshot collector.

Subscribes to partial depth streams and stores one synchronized top-20 snapshot
per symbol per second, with book-pressure, spread, depth and wall features.
No API key and no order placement. This is not a full diff-depth reconstruction.
"""
from __future__ import annotations
import argparse, asyncio, json, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import websockets

BASES = ("https://fapi.binance.com", "https://fapi1.binance.com", "https://fapi2.binance.com", "https://fapi3.binance.com", "https://fapi4.binance.com")
WS_BASE = "wss://fstream.binance.com/stream"

def utc(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).isoformat(timespec="milliseconds")

def api(path, params=None):
    last_error = None
    for base in BASES:
        url = base + path + (("?" + urlencode(params)) if params else "")
        req = Request(url, headers={"User-Agent":"PUMP-L2-forward-collector/1.0"})
        try:
            with urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as exc:
            last_error = exc
    raise RuntimeError(f"all Binance USD-M REST hosts failed for {path}: {last_error!r}")

def universe(max_symbols):
    info=api("/fapi/v1/exchangeInfo")
    tradable={x["symbol"] for x in info["symbols"] if x.get("quoteAsset")=="USDT" and x.get("contractType")=="PERPETUAL" and x.get("status")=="TRADING"}
    tickers=api("/fapi/v1/ticker/24hr")
    ranked=sorted((x for x in tickers if x.get("symbol") in tradable),key=lambda x:float(x.get("quoteVolume",0)),reverse=True)
    return [x["symbol"] for x in ranked[:max_symbols]]

def features(symbol, data, received_ms):
    bids=[(float(p),float(q)) for p,q in data.get("b",[]) if float(p)>0 and float(q)>0]
    asks=[(float(p),float(q)) for p,q in data.get("a",[]) if float(p)>0 and float(q)>0]
    if not bids or not asks: return None
    bids.sort(reverse=True); asks.sort()
    bb,ba=bids[0][0],asks[0][0]
    if ba<=bb: return None
    mid=(bb+ba)/2
    def notionals(levels):
        return [p*q for p,q in levels]
    bn,an=notionals(bids),notionals(asks)
    def total(xs,n): return sum(xs[:n])
    def imbalance(b,a): return (b-a)/(b+a) if b+a else 0.0
    row={
      "ts_utc":utc(int(data.get("E",received_ms))),"received_ts_utc":utc(received_ms),
      "symbol":symbol,"event_time_ms":int(data.get("E",received_ms)),
      "last_update_id":data.get("lastUpdateId"),
      "depth_bids":bids,"depth_asks":asks,
      "best_bid":bb,"best_ask":ba,"mid":mid,"spread_bps":(ba-bb)/mid*10000,
      "bid_notional_top5":total(bn,5),"ask_notional_top5":total(an,5),
      "bid_notional_top10":total(bn,10),"ask_notional_top10":total(an,10),
      "bid_notional_top20":sum(bn),"ask_notional_top20":sum(an),
      "obi_top5":imbalance(total(bn,5),total(an,5)),
      "obi_top10":imbalance(total(bn,10),total(an,10)),
      "obi_top20":imbalance(sum(bn),sum(an))
    }
    for band in (0.001,0.0025,0.005,0.008):
        tag=str(band).replace(".","p")
        b=sum(p*q for p,q in bids if p>=mid*(1-band))
        a=sum(p*q for p,q in asks if p<=mid*(1+band))
        row["bid_depth_"+tag]=b; row["ask_depth_"+tag]=a
        row["depth_imbalance_"+tag]=imbalance(b,a)
    # Wall strength is relative to median visible level notional; distance is signed from mid.
    for side,levels,ns in (("bid",bids,bn),("ask",asks,an)):
        if levels and ns:
            j=max(range(len(ns)),key=lambda i:ns[i])
            med=sorted(ns)[len(ns)//2]
            row[side+"_largest_wall_notional"]=ns[j]
            row[side+"_largest_wall_ratio_to_median"]=ns[j]/med if med>0 else None
            row[side+"_largest_wall_distance_bps"]=(levels[j][0]/mid-1)*10000
    return row

async def collect(symbols, minutes, out_path):
    streams="/".join(s.lower()+"@depth20@100ms" for s in symbols)
    url=WS_BASE+"?streams="+streams
    deadline=time.monotonic()+minutes*60
    last_sec={}
    out_path.parent.mkdir(parents=True,exist_ok=True)
    count=0; reconnects=0
    with out_path.open("a",encoding="utf-8",buffering=1) as f:
      while time.monotonic()<deadline:
        try:
          async with websockets.connect(url,ping_interval=20,ping_timeout=20,close_timeout=5,max_size=8*1024*1024) as ws:
            print(json.dumps({"event":"connected","symbols":symbols,"at":utc(int(time.time()*1000))}),flush=True)
            while time.monotonic()<deadline:
              timeout=max(1,min(30,deadline-time.monotonic()))
              try: raw=await asyncio.wait_for(ws.recv(),timeout=timeout)
              except asyncio.TimeoutError: continue
              received=int(time.time()*1000)
              msg=json.loads(raw); stream=msg.get("stream","")
              data=msg.get("data",{})
              symbol=str(data.get("s") or stream.split("@",1)[0].upper())
              if symbol not in symbols: continue
              sec=int(data.get("E",received))//1000
              if last_sec.get(symbol)==sec: continue
              row=features(symbol,data,received)
              if row is None: continue
              row["collector"]="binance_usdm_partial_depth20_100ms_sampled_1s"
              f.write(json.dumps(row,separators=(",",":"),sort_keys=True)+"\n")
              last_sec[symbol]=sec; count+=1
        except Exception as e:
          reconnects+=1
          print(json.dumps({"event":"reconnect","error":repr(e),"count":reconnects,"at":utc(int(time.time()*1000))}),flush=True)
          await asyncio.sleep(min(10,max(1,deadline-time.monotonic())))
    print(json.dumps({"event":"finished","symbols":symbols,"records":count,"reconnects":reconnects,"file":str(out_path)}),flush=True)
    return count

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--minutes",type=int,default=60)
    p.add_argument("--max-symbols",type=int,default=20)
    p.add_argument("--output",default="paper-results/pump_live_l2_1s.jsonl")
    a=p.parse_args()
    if not 1<=a.minutes<=360 or a.max_symbols<1: p.error("minutes must be 1..360 and max-symbols >=1")
    symbols=universe(a.max_symbols)
    print(json.dumps({"event":"universe","count":len(symbols),"symbols":symbols}),flush=True)
    records=asyncio.run(collect(symbols,a.minutes,Path(a.output)))
    if records < 1:
        raise SystemExit("L2 collector received zero valid depth snapshots")

if __name__=="__main__": main()
