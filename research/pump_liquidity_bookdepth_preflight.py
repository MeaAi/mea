#!/usr/bin/env python3
"""HEAD-only feasibility audit for PUMP53 liquidity-band breakout study.

No market archive bodies are downloaded. The frozen PUMP32 sample is reused
without resampling; each anchor is measured over the 48h preceding its
pre-registered decision time (anchor - 360 minutes).
"""
import concurrent.futures as cf
import datetime as dt
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "PUMP32_SAMPLE_MANIFEST_2026-12-06.json"
OUT = Path("pump_liquidity_bookdepth_preflight.json")
BASE = "https://data.binance.vision/data/futures/um/daily/bookDepth"

def utc_day(ms):
    return dt.datetime.fromtimestamp(ms / 1000, tz=dt.timezone.utc).date()

def main():
    m = json.loads(MANIFEST.read_text())
    anchors = []
    for item in m["events"]:
        anchors.append((item["symbol"], item["event_ts"], "event"))
        anchors.extend((item["symbol"], t, "control") for t in item["controls"])
    jobs = set()
    for symbol, anchor, _ in anchors:
        decision = anchor - int(m.get("lead_minutes", 360)) * 60_000
        # 48h lookback, including the decision-time UTC day.
        first = utc_day(decision - 48 * 60 * 60_000)
        last = utc_day(decision)
        day = first
        while day <= last:
            jobs.add((symbol, day.isoformat()))
            day += dt.timedelta(days=1)

    def probe(job):
        symbol, day = job
        url = f"{BASE}/{symbol}/{symbol}-bookDepth-{day}.zip"
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent":"PUMP-research-preflight"})
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return {"symbol":symbol,"date":day,"status":r.status,
                        "bytes":int(r.headers.get("Content-Length", "0")),
                        "url":url}
        except Exception as e:
            return {"symbol":symbol,"date":day,"status":getattr(e,"code",None),
                    "bytes":0,"error":str(e),"url":url}

    with cf.ThreadPoolExecutor(max_workers=12) as pool:
        rows = list(pool.map(probe, sorted(jobs)))
    rows.sort(key=lambda x:(x["symbol"],x["date"]))
    ok = [r for r in rows if r["status"] == 200 and r["bytes"] > 0]
    bad = [r for r in rows if r not in ok]
    result = {
        "protocol":"PUMP liquidity wall depletion / ask-depth breakout feasibility",
        "manifest":"PUMP32_SAMPLE_MANIFEST_2026-12-06.json",
        "anchors":len(anchors),"events":sum(x[2]=="event" for x in anchors),
        "controls":sum(x[2]=="control" for x in anchors),
        "lookback_hours":48,"decision_offset_minutes":m.get("lead_minutes",360),
        "unique_symbol_days":len(rows),"available":len(ok),"unavailable_or_unmeasured":len(bad),
        "compressed_bytes_estimate":sum(r["bytes"] for r in ok),
        "rows":rows
    }
    OUT.write_text(json.dumps(result,indent=2))
    print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2))
    if bad:
        print("Unavailable sample:", json.dumps(bad[:20],indent=2))
    # Preflight succeeds only if every requested partition is measurable.
    if bad:
        raise SystemExit(2)

if __name__ == "__main__":
    main()
