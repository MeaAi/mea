#!/usr/bin/env python3
"""HEAD-only audit of exact daily USD-M aggTrades archives needed by PUMP-08."""
import json, time, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path

MANIFEST = "research/PUMP08_SAMPLE_MANIFEST.json"
manifest = json.loads(Path(MANIFEST).read_text())
base = "https://data.binance.vision/data/futures/um/daily/aggTrades"

# Include the anchor's UTC date because its archive may contain valid minutes
# before the anchor timestamp. The extractor must still enforce anchor exclusivity.
needed = set()
for symbol_row in manifest["symbols"]:
    symbol = symbol_row["symbol"]
    for ev in symbol_row["events"]:
        for anchor in (ev["event_utc"], ev["control_utc"]):
            end = datetime.fromisoformat(anchor.replace("Z", "+00:00")).date()
            start = end - timedelta(days=manifest["lookback_days"])
            day = start
            while day <= end:
                needed.add((symbol, day.isoformat()))
                day += timedelta(days=1)

def head(url):
    req = urllib.request.Request(url, method="HEAD",
        headers={"User-Agent": "PUMP08-P95-daily-aggTrades-audit/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return {"status": r.status,
                    "bytes": int(r.headers.get("Content-Length") or 0) or None,
                    "last_modified": r.headers.get("Last-Modified"),
                    "etag": r.headers.get("ETag")}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "bytes": None, "error": str(e)}
    except Exception as e:
        return {"status": "ERROR", "bytes": None, "error": str(e)}

results = []
for symbol, day in sorted(needed):
    filename = f"{symbol}-aggTrades-{day}.zip"
    url = f"{base}/{symbol}/{filename}"
    row = {"symbol": symbol, "date": day, "kind": "aggTrades_daily", "url": url}
    row.update(head(url))
    row["checksum"] = head(url + ".CHECKSUM")
    results.append(row)
    print(json.dumps(row), flush=True)
    time.sleep(.08)

ok = [r for r in results if r["status"] == 200 and r["checksum"]["status"] == 200]
bad = [r for r in results if r["status"] != 200 or r["checksum"]["status"] != 200]
total = sum(r["bytes"] or 0 for r in results if r["status"] == 200)
report = {
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "manifest": MANIFEST,
    "archive_type": "daily aggTrades only; monthly klines retained separately",
    "symbols": len(manifest["symbols"]),
    "anchors": sum(2 * len(s["events"]) for s in manifest["symbols"]),
    "lookback_days": manifest["lookback_days"],
    "unique_symbol_days": len(needed),
    "archive_checksum_pairs_checked": len(results),
    "archive_and_checksum_pairs_ok": len(ok),
    "unavailable_or_unknown_pairs": len(bad),
    "known_archive_bytes": total,
    "known_archive_GB_decimal": round(total / 1e9, 3),
    "results": results
}
Path("pump08-daily-aggtrades-size-audit.json").write_text(json.dumps(report, indent=2))
print("SUMMARY " + json.dumps({k:v for k,v in report.items() if k != "results"}), flush=True)
