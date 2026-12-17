#!/usr/bin/env python3
"""Probe independent sources for exact Binance USD-M 1m history bootstrap."""
import json, time, urllib.parse, urllib.request, urllib.error, zipfile, io
from datetime import datetime, timezone, timedelta

NOW=int(time.time()*1000)
START=NOW-1081*60_000
END=NOW-60_000
SYMBOL="BTCUSDT"
results={"checked_utc":datetime.now(timezone.utc).isoformat(),"symbol":SYMBOL,
         "window_start_ms":START,"window_end_ms":END,"sources":[]}

def get(url, timeout=25):
    req=urllib.request.Request(url,headers={"User-Agent":"PUMP32-history-source-probe/1.1"})
    with urllib.request.urlopen(req,timeout=timeout) as r:
        return r.status,r.headers, r.read()

# Primary test: exact USD-M futures candles through alternate Binance hosts.
for host in ["https://fapi.binance.com","https://fapi1.binance.com",
             "https://fapi2.binance.com","https://fapi3.binance.com"]:
    item={"source":"binance_usdm_rest","host":host}
    try:
        q=urllib.parse.urlencode({"symbol":SYMBOL,"interval":"1m","startTime":START,"endTime":END,"limit":1080})
        status,headers,body=get(host+"/fapi/v1/klines?"+q)
        rows=json.loads(body)
        opens=[int(x[0]) for x in rows]
        contiguous=len(opens)>=1080 and all(opens[i]-opens[i-1]==60000 for i in range(1,len(opens)))
        latest_age=(NOW-(opens[-1]+60_000)) if opens else None
        item.update(http_status=status,rows=len(rows),contiguous=contiguous,
                    first_open_ms=opens[0] if opens else None,last_open_ms=opens[-1] if opens else None,
                    latest_closed_age_ms=latest_age,
                    usable_seed=bool(len(rows)>=1080 and contiguous and latest_age is not None and latest_age<=180_000))
    except Exception as e:
        item["error"]=repr(e)
    results["sources"].append(item)

# Binance official bulk archive: confirms an independent historical archive is reachable.
day=(datetime.now(timezone.utc)-timedelta(days=1)).strftime("%Y-%m-%d")
url=f"https://data.binance.vision/data/futures/um/daily/klines/{SYMBOL}/1m/{SYMBOL}-1m-{day}.zip"
item={"source":"binance_vision_usdm_daily","url":url}
try:
    status,headers,body=get(url,timeout=40)
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        names=z.namelist()
        csv_name=next((n for n in names if n.endswith(".csv")),None)
        row_count=sum(1 for _ in z.open(csv_name)) if csv_name else 0
    item.update(http_status=status,bytes=len(body),csv_rows=row_count,archive_valid=bool(csv_name and row_count>=1400))
except Exception as e:
    item["error"]=repr(e)
results["sources"].append(item)

# CryptoHFTData: same-venue Binance Futures trade archive, normally published after hour close.
hour=datetime.now(timezone.utc).replace(minute=0,second=0,microsecond=0)-timedelta(hours=2)
path=f"binance_futures/{hour:%Y-%m-%d}/{hour:%H}/{SYMBOL}_trades.parquet"
url="https://api.cryptohftdata.com/v1/download?"+urllib.parse.urlencode({"file":path})
item={"source":"cryptohftdata_binance_futures_trades","file":path}
try:
    status,headers,body=get(url,timeout=40)
    item.update(http_status=status,bytes=len(body),parquet_magic=(body[:4]==b"PAR1" and body[-4:]==b"PAR1"))
except Exception as e:
    item["error"]=repr(e)
results["sources"].append(item)

# Independent venue fallback: Bybit linear perpetual 1m candles, fetched in two pages.
bybit={"source":"bybit_linear_rest","symbol":SYMBOL}
try:
    start=(NOW//60_000)*60_000-1080*60_000
    end=(NOW//60_000)*60_000-60_000
    rows=[]
    for lo,hi in [(start,start+999*60_000),(start+1000*60_000,end)]:
        q=urllib.parse.urlencode({"category":"linear","symbol":SYMBOL,"interval":"1",
                                  "start":lo,"end":hi,"limit":1000})
        status,headers,body=get("https://api.bybit.com/v5/market/kline?"+q)
        payload=json.loads(body)
        if payload.get("retCode")!=0:
            raise RuntimeError(f"Bybit retCode={payload.get('retCode')} retMsg={payload.get('retMsg')}")
        rows.extend(payload.get("result",{}).get("list",[]))
    dedup={int(x[0]):x for x in rows}
    ordered=sorted(dedup.values(),key=lambda x:int(x[0]))
    opens=[int(x[0]) for x in ordered]
    contiguous=len(opens)==1080 and all(opens[i]-opens[i-1]==60000 for i in range(1,len(opens)))
    latest_age=(NOW-(opens[-1]+60_000)) if opens else None
    bybit.update(rows=len(ordered),contiguous=contiguous,
                 first_open_ms=opens[0] if opens else None,last_open_ms=opens[-1] if opens else None,
                 latest_closed_age_ms=latest_age,
                 usable_seed=bool(contiguous and latest_age is not None and latest_age<=180_000))
except Exception as e:
    bybit["error"]=repr(e)
results["sources"].append(bybit)

results["usable_exact_binance_seed"]=any(x.get("usable_seed") for x in results["sources"])
results["note"]="No source is accepted unless 1080 consecutive Binance USD-M 1m candles end within 3 minutes of now. Archive/trade-file access alone does not prove a gap-free live handoff."
print(json.dumps(results,indent=2,sort_keys=True))
