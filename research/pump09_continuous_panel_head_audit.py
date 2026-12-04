#!/usr/bin/env python3
"""PUMP-09 continuous coin-day panel feasibility: HEAD + CHECKSUM only."""
import concurrent.futures
import json
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

BASE = "https://data.binance.vision/data/futures/um/daily/klines"
SYMBOLS = ("FUSDT", "ZEREBROUSDT", "PORTALUSDT", "LPTUSDT")
START = date(2025, 1, 1)
END = date(2026, 12, 3)
WORKERS = 8
TIMEOUT = 20
USER_AGENT = "PUMP09-Continuous-Coin-Day-HEAD-Audit/1.0"


def dates():
    current = START
    while current <= END:
        yield current
        current += timedelta(days=1)


def head(url):
    for attempt in range(3):
        req = urllib.request.Request(
            url, method="HEAD", headers={"User-Agent": USER_AGENT}
        )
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
    symbol, day = item
    ds = day.isoformat()
    filename = f"{symbol}-1m-{ds}.zip"
    url = f"{BASE}/{symbol}/1m/{filename}"
    archive = head(url)
    checksum = head(url + ".CHECKSUM")
    return {
        "symbol": symbol,
        "date": ds,
        "url": url,
        "archive": archive,
        "checksum": checksum,
        "pair_ok": archive.get("status") == 200 and checksum.get("status") == 200,
    }


def summarize(symbol, rows):
    rows = sorted(rows, key=lambda x: x["date"])
    ok_dates = [date.fromisoformat(x["date"]) for x in rows if x["pair_ok"]]
    longest = 0
    best_start = best_end = None
    run_start = previous = None
    run_len = 0
    for d in ok_dates:
        if previous is not None and d == previous + timedelta(days=1):
            run_len += 1
        else:
            run_start, run_len = d, 1
        if run_len > longest:
            longest, best_start, best_end = run_len, run_start, d
        previous = d
    missing = [x["date"] for x in rows if not x["pair_ok"]]
    return {
        "symbol": symbol,
        "expected_days": len(rows),
        "available_days": len(ok_dates),
        "missing_or_unknown_days": len(missing),
        "coverage_pct": round(100 * len(ok_dates) / len(rows), 3) if rows else 0,
        "longest_contiguous_run_days": longest,
        "longest_run_start": best_start.isoformat() if best_start else None,
        "longest_run_end": best_end.isoformat() if best_end else None,
        "missing_dates": missing,
        "known_zip_bytes": sum(
            x["archive"].get("bytes") or 0
            for x in rows if x["archive"].get("status") == 200
        ),
    }


items = [(symbol, day) for symbol in SYMBOLS for day in dates()]
results = []
with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
    for index, row in enumerate(pool.map(inspect, items), start=1):
        results.append(row)
        if index % 100 == 0 or index == len(items):
            print(f"HEAD progress {index}/{len(items)}", flush=True)

by_symbol = {
    symbol: summarize(symbol, [r for r in results if r["symbol"] == symbol])
    for symbol in SYMBOLS
}
summary = {
    "expected_archive_checksum_pairs": len(items),
    "available_pairs": sum(1 for r in results if r["pair_ok"]),
    "missing_or_unknown_pairs": sum(1 for r in results if not r["pair_ok"]),
    "known_zip_bytes": sum(
        r["archive"].get("bytes") or 0
        for r in results if r["archive"].get("status") == 200
    ),
    "downloaded_market_zip_count": 0,
}
report = {
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "study": "PUMP-09 continuous coin-day panel feasibility; HEAD-only",
    "source": "Binance Vision USD-M Futures daily 1m klines",
    "symbols": list(SYMBOLS),
    "start_utc": START.isoformat(),
    "end_utc": END.isoformat(),
    "calendar_days_per_symbol": (END - START).days + 1,
    "maximum_daily_archives": len(items),
    "method": "HTTP HEAD for each ZIP and its .CHECKSUM; no response bodies requested",
    "schema_status": "NOT VERIFIED; ZIP files were not downloaded or opened",
    "summary": summary,
    "by_symbol": by_symbol,
    "results": results,
}
Path("pump09-continuous-panel-head-audit.json").write_text(
    json.dumps(report, indent=2), encoding="utf-8"
)
print("SUMMARY " + json.dumps({k: v for k, v in report.items() if k != "results"},
                               separators=(",", ":")), flush=True)
