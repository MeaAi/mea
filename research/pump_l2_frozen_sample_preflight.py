#!/usr/bin/env python3
"""HEAD-only coverage/size audit for CryptoHFTData frozen PUMP32 L2 windows."""
import json,time,urllib.parse,urllib.request
from datetime import datetime,timezone,timedelta
from pathlib import Path

MANIFEST=Path("research/PUMP32_SAMPLE_MANIFEST_2026-12-06.json")
SOURCE_START=datetime(2025,6,28,0,0,tzinfo=timezone.utc)
LEAD=timedelta(hours=6)
LOOKBACK=timedelta(hours=48)
CAP=100_000_000
BASE="https://api.cryptohftdata.com/download?file="

def dt_ms(x): return datetime.fromtimestamp(x/1000,tz=timezone.utc)
def hour_key(symbol,dt):
    dt=dt.astimezone(timezone.utc).replace(minute=0,second=0,microsecond=0)
    return (symbol,dt.strftime("%Y-%m-%d"),dt.hour)

def main():
    m=json.loads(MANIFEST.read_text(encoding="utf-8"))
    eligible=[]; excluded=[]
    for e in m["events"]:
        anchors=[e["event_ts"],*e["controls"]]
        # Availability selection is strictly date/source-based, before reading features.
        bad=[t for t in anchors if dt_ms(t)-LEAD-LOOKBACK<SOURCE_START]
        row={"symbol":e["symbol"],"event_ts":e["event_ts"],"controls":e["controls"]}
        if bad: excluded.append({"symbol":e["symbol"],"reason":"required 48h feature window begins before provider history","anchors_before_source":len(bad)})
        else: eligible.append(row)
    files=set(); anchor_rows=[]
    for e in eligible:
        anchors=[("event",e["event_ts"])]+[(f"control_{i+1}",t) for i,t in enumerate(e["controls"])]
        for label,ts in anchors:
            anchor=dt_ms(ts); decision=anchor-LEAD; start=decision-LOOKBACK
            hours=[start+timedelta(hours=i) for i in range(48)]
            anchor_rows.append({"symbol":e["symbol"],"kind":label,"anchor":anchor.isoformat(),
                "decision_time":decision.isoformat(),"window_start":start.isoformat(),"window_end":(decision-timedelta(hours=1)).isoformat()})
            for h in hours: files.add(hour_key(e["symbol"],h))
    ordered=sorted(files,key=lambda x:(x[0],x[1],x[2]))
    results=[]; total=0; unknown=0
    for i,(symbol,day,hour) in enumerate(ordered,1):
        key=f"binance_futures/{day}/{hour:02d}/{symbol}_orderbook.parquet"
        url=BASE+urllib.parse.quote(key,safe="/")
        item={"symbol":symbol,"date":day,"hour":hour,"key":key}
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"PUMP-L2-frozen-sample-preflight/1.0"},method="HEAD")
            with urllib.request.urlopen(req,timeout=30) as r:
                item["http_status"]=r.status
                length=r.headers.get("Content-Length")
                item["content_length"]=int(length) if length else None
                item["status"]="ok" if r.status==200 and length else "unknown_length"
        except Exception as e:
            item["status"]="error";item["error"]=repr(e)
            item["http_status"]=getattr(e,"code",None)
        if item.get("content_length") is not None: total+=item["content_length"]
        else: unknown+=1
        results.append(item)
        if i%25==0: print(f"HEAD progress {i}/{len(ordered)}; bytes_known={total}",flush=True)
        # No-key REST limit is 60 requests/minute per IP.
        if i<len(ordered): time.sleep(1.05)
    errors=sum(x["status"]!="ok" for x in results)
    report={"source":"CryptoHFTData Binance USD-M Futures orderbook REST HEAD only",
        "source_history_start":SOURCE_START.isoformat(),"frozen_manifest":"PUMP32_SAMPLE_MANIFEST_2026-12-06.json",
        "selection_rule":"exclude event/control pair only if any required decision-time 48h window starts before source history; no feature values used",
        "eligible_event_pairs":len(eligible),"eligible_events":[x["symbol"] for x in eligible],
        "excluded_event_pairs":excluded,"eligible_anchors":len(anchor_rows),"unique_symbol_hour_files":len(ordered),
        "http_200_and_known_length":len(results)-errors,"errors_or_unknown":errors,"unknown_lengths":unknown,
        "known_compressed_bytes":total,"cap_bytes":CAP,"under_cap":total<=CAP,
        "download_performed":False,"anchor_windows":anchor_rows,"file_results":results}
    Path("pump_l2_frozen_sample_preflight.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k not in ("anchor_windows","file_results")},indent=2))
if __name__=="__main__":main()
