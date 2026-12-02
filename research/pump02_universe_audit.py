#!/usr/bin/env python3
"""PUMP-02A: audit the point-in-time Binance USD-M 1h monthly-kline universe.

Enumerates archive objects only. It does not infer listings from today's active
symbols and does not claim event/control results.
"""
import json
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict

ENDPOINT = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/"
PREFIX = "data/futures/um/monthly/klines/"
START_MONTH = "2024-01"
END_MONTH = "2026-10"
USER_AGENT = "MEAFLOW-PUMP02-universe-audit/1.1"
MAX_ATTEMPTS = 7
REQUEST_TIMEOUT = 90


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


def fetch_page(url):
    last_error = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/xml,text/xml,*/*",
                "Connection": "close",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as response:
                return response.read()
        except (TimeoutError, OSError, urllib.error.URLError) as exc:
            last_error = exc
            if attempt == MAX_ATTEMPTS:
                break
            delay = min(60, 2 ** (attempt - 1))
            print(f"Transient S3 request error ({attempt}/{MAX_ATTEMPTS}): {exc}; retrying in {delay}s", flush=True)
            time.sleep(delay)
    raise RuntimeError(f"S3 listing failed after {MAX_ATTEMPTS} attempts: {last_error}")


def list_objects():
    token = None
    page = 0
    while True:
        params = {"list-type": "2", "prefix": PREFIX, "max-keys": "1000"}
        if token:
            params["continuation-token"] = token
        url = ENDPOINT + "?" + urllib.parse.urlencode(params)
        body = fetch_page(url)
        root = ET.fromstring(body)
        ns = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
        page += 1
        count = 0
        for item in root.findall("s3:Contents", ns):
            key = item.findtext("s3:Key", default="", namespaces=ns)
            if not key.endswith(".zip"):
                continue
            # data/futures/um/monthly/klines/SYMBOL/1h/SYMBOL-1h-YYYY-MM.zip
            parts = key.split("/")
            if len(parts) != 8 or parts[6] != "1h":
                continue
            stem = parts[7][:-4]
            bits = stem.rsplit("-1h-", 1)
            if len(bits) != 2 or len(bits[1]) != 7:
                continue
            symbol, month = bits
            if month[4:5] == "-" and month[:4].isdigit() and month[5:7].isdigit():
                count += 1
                yield symbol, month, key
        print(f"S3 listing page {page} parsed ({count} matching 1h monthly files)", flush=True)
        truncated = root.findtext("s3:IsTruncated", default="false", namespaces=ns).lower() == "true"
        if not truncated:
            break
        token = root.findtext("s3:NextContinuationToken", default="", namespaces=ns)
        if not token:
            raise RuntimeError("S3 said listing was truncated but supplied no continuation token")
        time.sleep(0.2)


def main():
    months = month_range(START_MONTH, END_MONTH)
    expected = set(months)
    coverage = defaultdict(dict)
    all_quote_symbols = set()
    all_quote_objects = 0
    usdt_object_count = 0
    for symbol, month, key in list_objects():
        if month in expected:
            all_quote_symbols.add(symbol)
            all_quote_objects += 1
            # PUMP-02 targets USDT-margined contracts only. Exclude USDC,
            # coin-margined and index/ratio contracts from the study universe.
            if not symbol.endswith("USDT"):
                continue
            coverage[symbol][month] = key
            usdt_object_count += 1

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
        "all_quote_symbols_with_any_archive": len(all_quote_symbols),
        "all_quote_archive_objects_in_window": all_quote_objects,
        "usdt_symbols_with_any_archive": len(rows),
        "usdt_symbols_with_at_least_12_months": len(eligible),
        "usdt_symbols_with_full_window": sum(r["continuous_months"] for r in rows),
        "usdt_monthly_archive_objects_in_window": usdt_object_count,
        "symbols": rows,
        "limitations": [
            "The raw archive listing includes quote types beyond USDT; the study rows are explicitly filtered to symbols ending in USDT.",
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
