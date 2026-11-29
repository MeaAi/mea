#!/usr/bin/env python3
"""Audit Binance Vision USD-M historical symbol inventory without survivorship filtering."""
from __future__ import annotations
import concurrent.futures
import datetime as dt
import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
ROOT = "data/futures/um/monthly/klines/"
FUNDING_ROOT = "data/futures/um/monthly/fundingRate/"
OUT = Path("research-results/exp065_universe_audit.json")
NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}

def get_xml(params):
    url = BASE + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "MEAFLOW-EXP065-data-audit/1.0"})
    with urllib.request.urlopen(req, timeout=45) as response:
        return ET.fromstring(response.read())

def list_prefixes(prefix):
    token = None
    values = []
    while True:
        params = {"list-type": "2", "prefix": prefix, "delimiter": "/", "max-keys": "1000"}
        if token:
            params["continuation-token"] = token
        root = get_xml(params)
        values.extend(x.text for x in root.findall("s3:CommonPrefixes/s3:Prefix", NS) if x.text)
        more = root.findtext("s3:IsTruncated", default="false", namespaces=NS) == "true"
        token = root.findtext("s3:NextContinuationToken", namespaces=NS)
        if not more:
            break
    return values

def list_month_files(prefix):
    token = None
    keys = []
    while True:
        params = {"list-type": "2", "prefix": prefix, "max-keys": "1000"}
        if token:
            params["continuation-token"] = token
        root = get_xml(params)
        keys.extend(x.findtext("s3:Key", namespaces=NS) for x in root.findall("s3:Contents", NS))
        more = root.findtext("s3:IsTruncated", default="false", namespaces=NS) == "true"
        token = root.findtext("s3:NextContinuationToken", namespaces=NS)
        if not more:
            break
    return [k for k in keys if k and k.endswith(".zip")]

def inspect_symbol(symbol):
    daily_prefix = f"{ROOT}{symbol}/1d/"
    hourly_prefix = f"{ROOT}{symbol}/1h/"
    funding_prefix = f"{FUNDING_ROOT}{symbol}/"
    daily = list_month_files(daily_prefix)
    hourly = list_month_files(hourly_prefix)
    funding = list_month_files(funding_prefix)
    month_re = re.compile(r"-(\\d{4})-(\\d{2})\\.zip$")
    def months(keys):
        vals = []
        for key in keys:
            m = month_re.search(key)
            if m:
                vals.append(f"{m.group(1)}-{m.group(2)}")
        return sorted(set(vals))
    dm, hm, fm = months(daily), months(hourly), months(funding)
    return {
        "symbol": symbol, "daily_month_files": len(daily), "hourly_month_files": len(hourly),
        "funding_month_files": len(funding), "daily_first_month": dm[0] if dm else None,
        "daily_last_month": dm[-1] if dm else None, "hourly_first_month": hm[0] if hm else None,
        "hourly_last_month": hm[-1] if hm else None, "funding_first_month": fm[0] if fm else None,
        "funding_last_month": fm[-1] if fm else None,
        "has_daily": bool(daily), "has_hourly": bool(hourly), "has_funding": bool(funding),
    }

def main():
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    prefixes = list_prefixes(ROOT)
    symbols = sorted({p[len(ROOT):].strip("/") for p in prefixes
                      if p.startswith(ROOT) and p[len(ROOT):].strip("/")})
    # USDⓈ-M USDT quote contracts only; dated delivery symbols are excluded.
    symbols = [s for s in symbols if s.endswith("USDT") and "_" not in s]
    results = []
    errors = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        futures = {pool.submit(inspect_symbol, s): s for s in symbols}
        for future in concurrent.futures.as_completed(futures):
            sym = futures[future]
            try:
                results.append(future.result())
            except Exception as exc:
                errors.append({"symbol": sym, "error": repr(exc)})
    results.sort(key=lambda x: x["symbol"])
    usable = [x for x in results if x["has_daily"] and x["has_hourly"] and x["has_funding"]]
    payload = {
        "experiment": "EXP-065", "audit_only": True, "performance_simulation_run": False,
        "source": BASE, "archive_root": ROOT, "started_utc": started,
        "finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "symbol_prefix_count": len(symbols), "inspected_symbol_count": len(results),
        "complete_daily_hourly_funding_count": len(usable),
        "symbols": results, "errors": errors,
        "limitations": [
            "Archive presence is not a complete exchangeInfo contract-status timeline.",
            "Monthly archive inventory does not itself prove continuous intraday data coverage.",
            "Only USDT-suffixed symbols without dated-delivery suffixes are included; contract type must be validated before trading simulation.",
            "No portfolio performance simulation was run in this audit."
        ]
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({k: payload[k] for k in ["symbol_prefix_count","inspected_symbol_count","complete_daily_hourly_funding_count"]}, indent=2))
    print(f"wrote {OUT}; errors={len(errors)}")
    if len(results) < max(1, int(len(symbols) * 0.95)):
        raise SystemExit("Universe audit incomplete: fewer than 95% of symbol prefixes inspected")

if __name__ == "__main__":
    main()
