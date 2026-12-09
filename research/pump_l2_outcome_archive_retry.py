#!/usr/bin/env python3
"""Retry forward outcome for the single archived L2 candidate using official Binance Vision USD-M monthly 1m klines.

This only repairs candle outcome availability. It does not repair L2 sequence continuity
or validate the wall signal as a profitable strategy.
"""
import csv, io, json, os, sys, time, zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE = "https://data.binance.vision/data/futures/um/monthly/klines"
RESULT_IN = Path("source-result/pump_l2_wall_breakout_results.json")
OUT = Path("pump_l2_outcome_archive_retry.json")
CACHE = Path("archive_cache")
CACHE.mkdir(exist_ok=True)

def month_iter(start_ms, end_ms):
    dt = datetime.fromtimestamp(start_ms/1000, timezone.utc).replace(day=1)
    last = datetime.fromtimestamp(end_ms/1000, timezone.utc).replace(day=1)
    while dt <= last:
        yield dt.strftime("%Y-%m")
        if dt.month == 12: dt = dt.replace(year=dt.year+1, month=1)
        else: dt = dt.replace(month=dt.month+1)

def download_month(symbol, month):
    name = f"{symbol}-1m-{month}.zip"
    path = CACHE/name
    if path.exists() and path.stat().st_size:
        return path, "cache"
    url = f"{BASE}/{symbol}/1m/{name}"
    for attempt in range(4):
        try:
            req = Request(url, headers={"User-Agent":"PUMP-L2-archive-outcome-retry/1.0"})
            with urlopen(req, timeout=60) as resp:
                data = resp.read()
            path.write_bytes(data)
            return path, "download"
        except HTTPError as e:
            if e.code == 404:
                return None, f"HTTP {e.code} archive missing"
            if e.code == 451:
                return None, f"HTTP {e.code} archive blocked"
            if attempt == 3: return None, f"HTTP {e.code}"
            time.sleep(2**attempt)
        except Exception as e:
            if attempt == 3: return None, f"{type(e).__name__}: {e}"
            time.sleep(2**attempt)
    return None, "unknown download failure"

def read_zip(path):
    candles = []
    with zipfile.ZipFile(path) as z:
        csv_name = next((n for n in z.namelist() if n.lower().endswith(".csv")), None)
        if not csv_name: return candles
        with z.open(csv_name) as f:
            for row in csv.reader(io.TextIOWrapper(f, encoding="utf-8")):
                if not row or not row[0].strip().isdigit(): continue
                try:
                    tm = int(row[0])
                    if tm > 10**15: tm //= 1000  # microseconds -> milliseconds if present
                    hi, lo = float(row[2]), float(row[3])
                    candles.append((tm, hi, lo))
                except (ValueError, IndexError):
                    continue
    return candles

def main():
    if not RESULT_IN.exists():
        raise SystemExit(f"Missing compact replay JSON: {RESULT_IN}")
    data = json.loads(RESULT_IN.read_text(encoding="utf-8"))
    signals = data.get("signal_results", [])
    candidates = [s for s in signals if s.get("symbol") == "EPTUSDT" and not s.get("available")]
    report = {
        "source": "Binance Vision official USD-M futures monthly 1m kline archives",
        "purpose": "outcome data source retry only; L2 continuity remains unverified",
        "input_replay_signals": len(signals),
        "candidates_retried": len(candidates),
        "results": [],
        "overall_decision": "OUTCOME_SOURCE_RETRY_PENDING"
    }
    for sig in candidates:
        t = int(datetime.fromisoformat(sig["timestamp"].replace("Z","+00:00")).timestamp()*1000)
        end = t + 48*3600*1000
        months = list(month_iter(t, end))
        rows, downloads = [], []
        failures = []
        for month in months:
            path, status = download_month(sig["symbol"], month)
            downloads.append({"month":month,"status":status})
            if path:
                rows.extend(read_zip(path))
            else:
                failures.append(status)
        rows = sorted({x[0]:x for x in rows}.values())
        # Require every minute in the requested 48h interval, not merely some candles.
        rows = [x for x in rows if t <= x[0] < end]
        times = [x[0] for x in rows]
        contiguous = bool(times) and len(times) >= 2880 and all(times[i]-times[i-1]==60000 for i in range(1,len(times)))
        entry = float(sig["entry_mid"])
        outcome = {"symbol":sig["symbol"],"timestamp":sig["timestamp"],"months":downloads,
                   "candles_in_48h":len(rows),"coverage_contiguous_48h":contiguous,
                   "entry_mid":entry,"target10":entry*1.10,"target20":entry*1.20,"stop10":entry*0.90}
        if contiguous:
            hit10=hit20=stop=False
            first_hit=None
            for tm, hi, lo in rows:
                h10=hi>=entry*1.10; h20=hi>=entry*1.20; sl=lo<=entry*0.90
                if sl: stop=True; first_hit={"type":"stop_-10pct","time_ms":tm}; break
                if h20: hit20=True; first_hit={"type":"target_+20pct","time_ms":tm}; break
                if h10 and not hit10: hit10=True
            outcome.update({"available":True,"hit10_48h":hit10,"hit20_48h":hit20,
                           "stop10_before_target":stop,"first_terminal_touch":first_hit})
        else:
            outcome.update({"available":False,"reason":"incomplete_or_noncontiguous_48h_archive",
                           "download_errors":failures})
        report["results"].append(outcome)
    report["overall_decision"] = "OUTCOME_CANDLE_RETRIEVAL_SUCCESS" if report["results"] and all(x.get("available") for x in report["results"]) else "OUTCOME_RETRIEVAL_STILL_INCOMPLETE"
    OUT.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__ == "__main__":
    main()
