#!/usr/bin/env python3
"""PUMP-02A: audit the point-in-time Binance USD-M 1h monthly-kline universe.

This phase enumerates archive objects only. It does not infer listings from today's
active symbols and does not claim event/control results.
"""
import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime

ENDPOINT = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/"
PREFIX = "data/futures/um/monthly/klines/"
START_MONTH = "2024-01"
END_MONTH = "2026-10"
USER_AGENT = "MEAFLOW-PUMP02-universe-audit/1.0"


def month_range(start, end):
    y, m = map(int, start.split("-"))
    ey, em = map(int, end.split("-"))
    out = []
    while (y, m) <= (ey, em):
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def list_objects():
    token = None
    while True:
        params = {"list-type": "2", "prefix": PREFIX, "max-keys": "1000"}
        if token:
            params["continuation-token"] = token
        url = ENDPOINT + "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=60) as response:
            body = response.read()
        root = ET.fromstring(body)
        ns = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
        for item in root.findall("s3:Contents", ns):
            key = item.findtext("s3:Key", default="", namespaces=ns)
            if not key.endswith(".zip"):
                continue
            # data/futures/um/monthly/klines/SYMBOL/1h/SYMBOL-1h-YYYY-MM.zip
            parts = key.split("/")
            if len(parts) != 8 or parts[6] != "1h":
                continue
            filename = parts[7]
            if not filename.endswith(".zip"):
                continue
            stem = filename[:-4]
            bits = stem.rsplit("-1h-", 1)
            if len(bits) != 2 or len(bits[1]) != 7:
                continue
            symbol, month = bits
            if month[:4].isdigit() and month[5:7].isdigit():
                yield symbol, month, key
        truncated = root.findtext("s3:IsTruncated", default="false", namespaces=ns).lower() == "true"
        if not truncated:
            break
        token = root.findtext("s3:NextContinuationToken", default="", namespaces=ns)
        if not token:
            raise RuntimeError("S3 said listing was truncated but supplied no continuation token")
        time.sleep(0.05)


def main():
    months = month_range(START_MONTH, END_MONTH)
    expected = set(months)
    coverage = defaultdict(dict)
    object_count = 0
    for symbol, month, key in list_objects():
        if month in expected:
            coverage[symbol][month] = key
            object_count += 1

    rows = []
    for symbol in sorted(coverage):
        found = sorted(coverage[symbol])
        missing = sorted(expected - set(found))
        rows.append({
            "symbol": symbol,
            "available_months": len(found),
            "first_month": found[0] if found else None,
            "last_month": found[-1] if found else None,
            "missing_months": missing,
            "continuous_months": len(found) == len(months),
            "archive_keys": [coverage[symbol][m] for m in found],
        })

    eligible = [r for r in rows if r["available_months"] >= 12]
    result = {
        "study": "PUMP-02A point-in-time universe archive audit",
        "source": "Binance Vision public USD-M monthly 1h kline archive (S3 object listing)",
        "window": {"start": START_MONTH, "end": END_MONTH, "months": len(months)},
        "symbols_with_any_archive": len(rows),
        "symbols_with_at_least_12_months": len(eligible),
        "symbols_with_full_window": sum(r["continuous_months"] for r in rows),
        "monthly_archive_objects_in_window": object_count,
        "symbols": rows,
        "limitations": [
            "Archive object existence is evidence of a published monthly kline file, not proof of continuous tradability or liquidity.",
            "Missing monthly files may reflect pre-listing, delisting, archive gaps, or symbol migrations.",
            "This is universe reconstruction only; event labels, matched controls, execution and PnL are not evaluated in this phase."
        ]
    }
    with open("research-results/pump02_universe_audit.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps({k: v for k, v in result.items() if k != "symbols"}, ensure_ascii=False, indent=2))
    print("TOP COVERAGE:")
    for r in sorted(rows, key=lambda x: (-x["available_months"], x["symbol"]))[:25]:
        print(f'{r["symbol"]}: {r["available_months"]}/{len(months)} months ({r["first_month"]}..{r["last_month"]})')


if __name__ == "__main__":
    import os
    os.makedirs("research-results", exist_ok=True)
    main()
