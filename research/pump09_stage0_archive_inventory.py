#!/usr/bin/env python3
"""PUMP-09 Stage 0: HEAD-only Binance Vision archive inventory; never downloads ZIPs."""
import concurrent.futures
import json
import time
import urllib.request
import urllib.error
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

SOURCE_MANIFEST = "research/PUMP08_SAMPLE_MANIFEST.json"
BASE = "https://data.binance.vision/data"
USER_AGENT = "MEAFLOW-PUMP09-Stage0-HEAD-Audit/1.0"
TIMEOUT = 20
WORKERS = 6

manifest = json.loads(Path(SOURCE_MANIFEST).read_text(encoding="utf-8"))
# One symbol from each pre-existing coverage stratum: feasibility only.
chosen = {}
for row in manifest["symbols"]:
    chosen.setdefault(str(row["coverage_stratum"]), row)
sample = [chosen[k] for k in sorted(chosen, key=int)]
if len(sample) != 4:
    raise RuntimeError(f"Expected four coverage strata; found {len(sample)}")

targets = set()

def add_daily(kind, symbol, day, market="um", interval="1m"):
    d = day.isoformat()
    if kind == "metrics":
        path = f"futures/um/daily/metrics/{symbol}/{symbol}-metrics-{d}.zip"
    elif kind == "klines":
        path = f"futures/um/daily/klines/{symbol}/1m/{symbol}-1m-{d}.zip"
    elif kind == "markPriceKlines":
        path = f"futures/um/daily/markPriceKlines/{symbol}/1m/{symbol}-1m-{d}.zip"
    elif kind == "indexPriceKlines":
        path = f"futures/um/daily/indexPriceKlines/{symbol}/1m/{symbol}-1m-{d}.zip"
    elif kind == "premiumIndexKlines":
        path = f"futures/um/daily/premiumIndexKlines/{symbol}/1m/{symbol}-1m-{d}.zip"
    elif kind == "spotKlines":
        path = f"spot/daily/klines/{symbol}/1m/{symbol}-1m-{d}.zip"
        month = day.strftime("%Y-%m")
        monthly_path = f"spot/monthly/klines/{symbol}/1m/{symbol}-1m-{month}.zip"
        targets.add(("spotKlinesMonthly", symbol, month, BASE + "/" + monthly_path))
    else:
        raise ValueError(kind)
    targets.add((kind, symbol, d, BASE + "/" + path))

def add_funding(symbol, month):
    d = month.strftime("%Y-%m")
    path = f"futures/um/monthly/fundingRate/{symbol}/{symbol}-fundingRate-{d}.zip"
    targets.add(("fundingRate", symbol, d, BASE + "/" + path))

for symbol_row in sample:
    symbol = symbol_row["symbol"]
    for ev in symbol_row["events"]:
        for anchor_name in ("event_utc", "control_utc"):
            anchor = datetime.fromisoformat(ev[anchor_name].replace("Z", "+00:00")).date()
            # 33 calendar dates: anchor date plus 32 prior dates. This covers
            # the prior-30-completed-day normalization and 48h feature window.
            day = anchor - timedelta(days=32)
            while day <= anchor:
                add_daily("metrics", symbol, day)
                day += timedelta(days=1)
            # Three calendar files around the 48h lookback boundary.
            for offset in (2, 1, 0):
                d = anchor - timedelta(days=offset)
                for kind in ("klines", "markPriceKlines", "indexPriceKlines",
                             "premiumIndexKlines", "spotKlines"):
                    add_daily(kind, symbol, d)
            month0 = anchor.replace(day=1)
            prev_month = (month0 - timedelta(days=1)).replace(day=1)
            add_funding(symbol, prev_month)
            add_funding(symbol, month0)

def head(url):
    for attempt in range(3):
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as response:
                return {
                    "status": response.status,
                    "bytes": int(response.headers.get("Content-Length") or 0) or None,
                    "last_modified": response.headers.get("Last-Modified"),
                    "etag": response.headers.get("ETag"),
                }
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(1.0 * (attempt + 1))
                continue
            return {"status": exc.code, "bytes": None, "error": str(exc)}
        except Exception as exc:
            if attempt < 2:
                time.sleep(0.5 * (attempt + 1))
                continue
            return {"status": "ERROR", "bytes": None, "error": repr(exc)}

def inspect(item):
    kind, symbol, period, url = item
    archive = head(url)
    checksum = head(url + ".CHECKSUM")
    return {
        "kind": kind, "symbol": symbol, "period": period, "url": url,
        "archive": archive, "checksum": checksum,
        "pair_ok": archive.get("status") == 200 and checksum.get("status") == 200,
    }

items = sorted(targets)
results = []
with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
    for row in pool.map(inspect, items):
        results.append(row)
        print(json.dumps(row, separators=(",", ":")), flush=True)

summary = {}
for kind in sorted({r["kind"] for r in results}):
    rows = [r for r in results if r["kind"] == kind]
    ok = [r for r in rows if r["pair_ok"]]
    summary[kind] = {
        "pairs_checked": len(rows),
        "pairs_ok": len(ok),
        "pairs_missing_or_unknown": len(rows) - len(ok),
        "known_compressed_bytes": sum(r["archive"].get("bytes") or 0 for r in rows
                                      if r["archive"].get("status") == 200),
    }

report = {
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "stage": "PUMP-09 Stage 0; HEAD-only metadata inventory",
    "source_manifest": SOURCE_MANIFEST,
    "sample_rule": "first pre-registered symbol in each of four PUMP-08 coverage strata; feasibility only",
    "sample_symbols": [{"symbol": r["symbol"], "coverage_stratum": r["coverage_stratum"]}
                       for r in sample],
    "anchors": sum(2 * len(r["events"]) for r in sample),
    "unique_archive_checksum_pairs": len(results),
    "workers": WORKERS,
    "schema_status": "NOT VERIFIED; reading ZIP members would require a separately approved download/extraction",
    "downloaded_market_zip_count": 0,
    "by_kind": summary,
    "results": results,
}
Path("pump09-stage0-inventory.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print("SUMMARY " + json.dumps({k:v for k,v in report.items() if k != "results"}, separators=(",", ":")), flush=True)
