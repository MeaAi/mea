#!/usr/bin/env python3
"""Short read-only Binance USD-M connectivity preflight for GitHub Actions."""
from __future__ import annotations
import asyncio, json, time
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import websockets

def rest_probe():
    url="https://fapi.binance.com/fapi/v1/exchangeInfo"
    req=Request(url,headers={"User-Agent":"PUMP-connectivity-probe/1.0"})
    try:
        with urlopen(req,timeout=12) as r:
            body=r.read(256)
            result={"endpoint":"USD-M REST exchangeInfo","ok":r.status==200,"status":r.status,"sample_bytes":len(body)}
    except HTTPError as e:
        result={"endpoint":"USD-M REST exchangeInfo","ok":False,"status":e.code,"reason":str(e.reason),"retry_after":e.headers.get("Retry-After")}
    except Exception as e:
        result={"endpoint":"USD-M REST exchangeInfo","ok":False,"error":repr(e)}
    print(json.dumps(result,sort_keys=True),flush=True)
    return result

async def ws_probe(name,url):
    try:
        async with websockets.connect(url,open_timeout=10,close_timeout=3,ping_interval=20,ping_timeout=10,max_size=2*1024*1024) as ws:
            raw=await asyncio.wait_for(ws.recv(),timeout=12)
            msg=json.loads(raw)
            data=msg.get("data",msg)
            if name=="USD-M market ticker stream":
                ok=isinstance(data,list) and len(data)>0
                count=len(data) if isinstance(data,list) else 0
            else:
                ok=isinstance(data,dict) and bool(data.get("b")) and bool(data.get("a"))
                count=len(data.get("b",[]))+len(data.get("a",[])) if isinstance(data,dict) else 0
            result={"endpoint":name,"ok":ok,"records_or_levels":count,"sample_keys":list(data)[:8] if isinstance(data,dict) else None}
    except Exception as e:
        result={"endpoint":name,"ok":False,"error":repr(e)}
    print(json.dumps(result,sort_keys=True),flush=True)
    return result

async def main():
    rest=rest_probe()
    market,depth=await asyncio.gather(
        ws_probe("USD-M market ticker stream","wss://fstream.binance.com/market/stream?streams=!ticker@arr"),
        ws_probe("USD-M public depth stream","wss://fstream.binance.com/public/stream?streams=btcusdt@depth20@100ms")
    )
    summary={"probe":"BINANCE_USDM_GITHUB_RUNNER_CONNECTIVITY","utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"rest":rest,"market_ws":market,"depth_ws":depth}
    print(json.dumps(summary,sort_keys=True),flush=True)
    # This is a diagnostic only. A failed REST test must not be misreported as a scan.
    if not market.get("ok") and not depth.get("ok"):
        raise SystemExit("Both Binance USD-M WebSocket routes are unreachable from this runner.")
    if not rest.get("ok"):
        print("REST unavailable; do not start REST-dependent signal scanner. WebSocket-only redesign may be possible.",flush=True)

if __name__=="__main__":
    asyncio.run(main())
