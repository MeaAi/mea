#!/usr/bin/env python3
"""HEAD-only archive size audit for the pre-registered resource-bounded PUMP-07 sample."""
import json, urllib.request, urllib.error, time
from datetime import datetime, timezone, timedelta
from pathlib import Path

MANIFEST = "research/PUMP07_RESOURCE_BOUNDED_MANIFEST.json"
manifest = json.loads(Path(MANIFEST).read_text())
base = "https://data.binance.vision/data/futures/um/monthly"

def month_range(anchor, days):
    end = datetime.fromisoformat(anchor.replace("Z", "+00:00"))
    start = end - timedelta(days=days)
    y, m = start.year, start.month
    out = []
    while (y, m) <= (end.year, end.month):
        out.append(f"{y:04d}-{m:02d}")
        if m == 12: y, m = y + 1, 1
        else: m += 1
    return out

pairs = sorted({(s["symbol"], month) for s in manifest["symbols"] for ev in s["events"]
                for anchor in (ev["event_utc"], ev["control_utc"])
                for month in month_range(anchor, manifest["lookback_days"])})

def head(url):
    req = urllib.request.Request(url, method="HEAD",
        headers={"User-Agent": "PUMP07-resource-bounded-metadata-audit/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return {"status": r.status, "bytes": int(r.headers.get("Content-Length") or 0) or None,
                    "last_modified": r.headers.get("Last-Modified"), "etag": r.headers.get("ETag")}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "bytes": None, "error": str(e)}
    except Exception as e:
        return {"status": "ERROR", "bytes": None, "error": str(e)}

results = []
for symbol, month in pairs:
    for kind, path in (("klines", f"klines/{symbol}/1m/{symbol}-1m-{month}.zip"),
                       ("aggTrades", f"aggTrades/{symbol}/{symbol}-aggTrades-{month}.zip")):
        url = f"{base}/{path}"
        row = {"symbol": symbol, "month": month, "kind": kind, "url": url}
        row.update(head(url))
        row["checksum"] = head(url + ".CHECKSUM")
        results.append(row)
        print(json.dumps(row), flush=True)
        time.sleep(.12)

ok = [r for r in results if r["status"] == 200 and r["checksum"]["status"] == 200]
bad = [r for r in results if r["status"] != 200 or r["checksum"]["status"] != 200]
total = sum(r["bytes"] or 0 for r in results if r["status"] == 200)
report = {
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "manifest": MANIFEST,
    "symbols": len(manifest["symbols"]),
    "event_anchors": sum(len(s["events"]) for s in manifest["symbols"]),
    "control_anchors": sum(len(s["events"]) for s in manifest["symbols"]),
    "lookback_days": manifest["lookback_days"],
    "unique_symbol_month_partitions": len(pairs),
    "archive_checks": len(results),
    "archive_and_checksum_pairs_ok": len(ok),
    "unavailable_or_unknown_pairs": len(bad),
    "known_archive_bytes": total,
    "known_archive_GB_decimal": round(total / 1e9, 3),
    "results": results
}
Path("pump07-resource-bounded-size-audit.json").write_text(json.dumps(report, indent=2))
print("SUMMARY " + json.dumps({k:v for k,v in report.items() if k != "results"}), flush=True)
