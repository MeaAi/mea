#!/usr/bin/env python3
"""EXP-074: deterministic Binance USD-M archive universe and monthly continuity audit.

Archive-first-observed month is a conservative proxy, not an official listing date.
Monthly continuity is not proof of intramonth candle continuity.
"""
from __future__ import annotations
import concurrent.futures
import datetime as dt
import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

BASE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
ROOTS = {
    "daily": "data/futures/um/monthly/klines/",
    "hourly": "data/futures/um/monthly/klines/",
    "funding": "data/futures/um/monthly/fundingRate/",
}
OUT = Path("research-results/exp074_point_in_time_universe_audit.json")
NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
MONTH_RE = re.compile(r"-(\d{4})-(\d{2})\.zip$")
SYMBOL_RE = re.compile(r"^[A-Z0-9]+USDT$")


def get_xml(params):
    url = BASE + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "MEAFLOW-EXP074-audit/1.0"})
    with urllib.request.urlopen(req, timeout=45) as response:
        return ET.fromstring(response.read())


def list_prefixes(prefix):
    token, values = None, []
    while True:
        params = {"list-type": "2", "prefix": prefix, "delimiter": "/", "max-keys": "1000"}
        if token:
            params["continuation-token"] = token
        root = get_xml(params)
        values.extend(x.text for x in root.findall("s3:CommonPrefixes/s3:Prefix", NS) if x.text)
        if root.findtext("s3:IsTruncated", default="false", namespaces=NS) != "true":
            return values
        token = root.findtext("s3:NextContinuationToken", namespaces=NS)


def list_zip_keys(prefix):
    token, keys = None, []
    while True:
        params = {"list-type": "2", "prefix": prefix, "max-keys": "1000"}
        if token:
            params["continuation-token"] = token
        root = get_xml(params)
        keys.extend(x.findtext("s3:Key", namespaces=NS) for x in root.findall("s3:Contents", NS))
        if root.findtext("s3:IsTruncated", default="false", namespaces=NS) != "true":
            return sorted(k for k in keys if k and k.endswith(".zip"))
        token = root.findtext("s3:NextContinuationToken", namespaces=NS)


def month_from_key(key):
    match = MONTH_RE.search(key)
    if not match:
        return None
    year, month = map(int, match.groups())
    if not 1 <= month <= 12:
        return None
    return f"{year:04d}-{month:02d}"


def missing_months(months):
    if not months:
        return []
    start = dt.date.fromisoformat(months[0] + "-01")
    end = dt.date.fromisoformat(months[-1] + "-01")
    expected, cursor = [], start
    while cursor <= end:
        expected.append(f"{cursor.year:04d}-{cursor.month:02d}")
        cursor = dt.date(cursor.year + (cursor.month == 12), 1 if cursor.month == 12 else cursor.month + 1, 1)
    present = set(months)
    return [m for m in expected if m not in present]


def inspect_symbol(symbol):
    result = {"symbol": symbol, "datasets": {}}
    for kind, root in ROOTS.items():
        if kind == "hourly":
            prefix = f"{root}{symbol}/1h/"
        elif kind == "daily":
            prefix = f"{root}{symbol}/1d/"
        else:
            prefix = f"{root}{symbol}/"
        keys = list_zip_keys(prefix)
        months = sorted(set(m for m in (month_from_key(k) for k in keys) if m))
        result["datasets"][kind] = {
            "archive_count": len(keys),
            "months": months,
            "first_month": months[0] if months else None,
            "last_month": months[-1] if months else None,
            "missing_months_between_first_and_last": missing_months(months),
        }
    firsts = [result["datasets"][k]["first_month"] for k in ("daily", "hourly", "funding")]
    nonempty = [m for m in firsts if m]
    result["archive_first_observed_month"] = max(nonempty) if len(nonempty) == 3 else None
    result["all_three_have_archive"] = len(nonempty) == 3
    result["all_three_monthly_contiguous"] = all(
        not result["datasets"][k]["missing_months_between_first_and_last"]
        for k in ("daily", "hourly", "funding")
    ) and len(nonempty) == 3
    return result


def main():
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    prefixes = list_prefixes(ROOTS["daily"])
    symbols = sorted({
        p[len(ROOTS["daily"]):].strip("/")
        for p in prefixes
        if p.startswith(ROOTS["daily"]) and p[len(ROOTS["daily"]):].strip("/")
    })
    symbols = [s for s in symbols if SYMBOL_RE.fullmatch(s)]
    results, errors = [], []
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        futures = {pool.submit(inspect_symbol, symbol): symbol for symbol in symbols}
        for future in concurrent.futures.as_completed(futures):
            symbol = futures[future]
            try:
                results.append(future.result())
            except Exception as exc:
                errors.append({"symbol": symbol, "error": repr(exc)})
    results.sort(key=lambda row: row["symbol"])
    month_counts = Counter()
    for row in results:
        for kind in ("daily", "hourly", "funding"):
            for month in row["datasets"][kind]["months"]:
                month_counts[f"{kind}:{month}"] += 1
    complete = [r for r in results if r["all_three_have_archive"]]
    contiguous = [r for r in results if r["all_three_monthly_contiguous"]]
    payload = {
        "experiment": "EXP-074",
        "audit_only": True,
        "performance_simulation_run": False,
        "source": BASE,
        "started_utc": started,
        "finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "symbol_prefix_count": len(symbols),
        "inspected_symbol_count": len(results),
        "inspection_error_count": len(errors),
        "all_three_dataset_archive_count": len(complete),
        "all_three_monthly_contiguous_count": len(contiguous),
        "monthly_symbol_coverage": dict(sorted(month_counts.items())),
        "symbols": results,
        "errors": sorted(errors, key=lambda row: row["symbol"]),
        "limitations": [
            "Archive-first-observed month is not an official listing timestamp or exchangeInfo status history.",
            "Monthly archive continuity does not prove intramonth candle continuity or OHLCV validity.",
            "USDT suffix is a directory-name filter, not a full historical contract metadata validation.",
            "Missing archive months do not prove the contract was not tradable.",
            "No strategy performance simulation was run."
        ]
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({k: payload[k] for k in (
        "symbol_prefix_count", "inspected_symbol_count", "inspection_error_count",
        "all_three_dataset_archive_count", "all_three_monthly_contiguous_count"
    )}, indent=2))
    print(f"wrote {OUT}")
    if len(results) < max(1, int(len(symbols) * 0.95)):
        raise SystemExit("Audit incomplete: fewer than 95% of symbol prefixes inspected")


if __name__ == "__main__":
    main()
