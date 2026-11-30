#!/usr/bin/env python3
"""EXP-075: classify Binance USD-M symbols and validate recent hourly archive rows."""
from __future__ import annotations
import concurrent.futures
import csv
import datetime as dt
import io
import json
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter

S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
PREFIX = "data/futures/um/monthly/klines/"
EXCHANGE_INFO = "https://fapi.binance.com/fapi/v1/exchangeInfo"
MONTHS = ("2026-08", "2026-09", "2026-10")
NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
STABLES = {"USDT", "USDC", "BUSD", "TUSD", "FDUSD", "USDP", "DAI", "UST", "USTC", "USDE", "USD1", "EUR"}
NON_CRYPTO_TAGS = {"STOCK", "EQUITY", "ETF", "TOKENIZED_STOCK", "TOKENIZED_EQUITY", "COMMODITY", "INDEX"}
OUT = "research-results/exp075_contract_classification_hourly_validation.json"


def request_bytes(url, attempts=3):
    last = None
    for n in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "MEAFLOW-EXP075/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as exc:
            last = exc
            time.sleep(1.0 * (n + 1))
    raise last


def list_symbols():
    token, out = None, []
    while True:
        params = {"list-type": "2", "prefix": PREFIX, "delimiter": "/", "max-keys": "1000"}
        if token:
            params["continuation-token"] = token
        url = S3 + "?" + urllib.parse.urlencode(params)
        root = ET.fromstring(request_bytes(url))
        out.extend(x.text.rstrip("/").split("/")[-1] for x in root.findall("s3:CommonPrefixes/s3:Prefix", NS) if x.text)
        if root.findtext("s3:IsTruncated", default="false", namespaces=NS) != "true":
            break
        token = root.findtext("s3:NextContinuationToken", namespaces=NS)
    return sorted({s for s in out if s.endswith("USDT") and s.replace("USDT", "").isalnum()})


def month_start_end(month):
    y, m = map(int, month.split("-"))
    start = dt.datetime(y, m, 1, tzinfo=dt.timezone.utc)
    end = dt.datetime(y + (m == 12), (m % 12) + 1, 1, tzinfo=dt.timezone.utc)
    return int(start.timestamp() * 1000), int(end.timestamp() * 1000)


def validate_month(symbol, month, onboard_ms):
    key = f"{PREFIX}{symbol}/1h/{symbol}-1h-{month}.zip"
    url = S3 + "/" + urllib.parse.quote(key, safe="/")
    try:
        payload = request_bytes(url)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return {"month": month, "archive_found": False, "error": "archive_missing"}
        return {"month": month, "archive_found": False, "error": f"http_{exc.code}"}
    except Exception as exc:
        return {"month": month, "archive_found": False, "error": repr(exc)}
    try:
        with zipfile.ZipFile(io.BytesIO(payload)) as zf:
            names = [n for n in zf.namelist() if n.endswith(".csv")]
            if len(names) != 1:
                return {"month": month, "archive_found": True, "error": f"csv_member_count_{len(names)}"}
            raw = zf.read(names[0]).decode("utf-8")
        rows = list(csv.reader(io.StringIO(raw)))
        start, end = month_start_end(month)
        times, bad_numeric, bad_shape = [], 0, 0
        header_rows = 0
        for row in rows:
            if row and row[0].strip().lower() in {"open_time", "open time"}:
                header_rows += 1
                continue
            if len(row) < 12:
                bad_shape += 1
                continue
            try:
                ts = int(row[0])
                nums = [float(row[i]) for i in (1, 2, 3, 4, 5, 7)]
                if any(v <= 0 for v in nums[:4]) or nums[4] < 0 or nums[5] < 0:
                    bad_numeric += 1
                    continue
            except Exception:
                bad_numeric += 1
                continue
            times.append(ts)
        ordered = sorted(times)
        duplicates = len(ordered) - len(set(ordered))
        off_hour = sum(1 for ts in ordered if ts % 3_600_000 != 0)
        in_month = [ts for ts in ordered if start <= ts < end and ts >= onboard_ms]
        # Without authoritative onboardDate, do not falsely count pre-listing
        # hours as missing. Coverage before the first observed row remains unknown.
        if onboard_ms > 0:
            expected_start = max(start, (onboard_ms // 3_600_000) * 3_600_000)
            expected_start_basis = "official_onboard_date"
        else:
            expected_start = min(in_month) if in_month else end
            expected_start_basis = "first_observed_archive_row_onboard_unknown"
        expected = set(range(expected_start, end, 3_600_000))
        present = set(in_month)
        missing = len(expected - present)
        extra = len(present - expected)
        return {
            "month": month, "archive_found": True, "rows": len(rows),
            "valid_timestamp_rows": len(times), "in_month_rows": len(in_month),
            "header_rows": header_rows, "bad_numeric_rows": bad_numeric, "bad_shape_rows": bad_shape,
            "duplicate_timestamps": duplicates, "off_hour_timestamps": off_hour,
            "missing_expected_hours": missing, "unexpected_hours": extra,
            "expected_start_basis": expected_start_basis,
            "leading_month_coverage_verifiable": onboard_ms > 0,
            "first_open_time_ms": min(in_month) if in_month else None,
            "last_open_time_ms": max(in_month) if in_month else None,
        }
    except Exception as exc:
        return {"month": month, "archive_found": True, "error": f"parse_error: {exc!r}"}


def classify(meta):
    base = meta.get("baseAsset", "")
    utype = str(meta.get("underlyingType", "")).upper()
    tags = {str(x).upper().replace("-", "_").replace(" ", "_") for x in (meta.get("underlyingSubType") or [])}
    if base in STABLES:
        return "stablecoin_base_excluded"
    if tags & NON_CRYPTO_TAGS or utype in {"STOCK", "EQUITY", "ETF", "COMMODITY", "INDEX"}:
        return "non_crypto_excluded"
    if utype == "COIN":
        return "crypto_candidate"
    return "unresolved_classification"


def main():
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    exchange_info_error = None
    try:
        info = json.loads(request_bytes(EXCHANGE_INFO))
        live = {x["symbol"]: x for x in info.get("symbols", [])}
    except Exception as exc:
        exchange_info_error = repr(exc)
        live = {}
    archive_symbols = list_symbols()

    # Keep metadata claims conservative. If the official endpoint is inaccessible,
    # classify every archive-only symbol as unresolved and still validate actual rows.
    rows = []
    tasks = [(symbol, month) for symbol in archive_symbols for month in MONTHS]
    month_results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        future_map = {
            pool.submit(validate_month, symbol, month, int(live.get(symbol, {}).get("onboardDate", 0) or 0)): (symbol, month)
            for symbol, month in tasks
        }
        for future in concurrent.futures.as_completed(future_map):
            symbol, month = future_map[future]
            try:
                month_results[(symbol, month)] = future.result()
            except Exception as exc:
                month_results[(symbol, month)] = {"month": month, "archive_found": False, "error": repr(exc)}

    for symbol in archive_symbols:
        meta = live.get(symbol)
        if not meta:
            rows.append({
                "symbol": symbol,
                "classification": "unresolved_exchange_info_unavailable" if exchange_info_error else "archived_absent_from_current_exchangeInfo",
                "current_exchange_info_present": False,
                "historical_contract_status": "unresolved",
                "archive_month_validation": [month_results[(symbol, m)] for m in MONTHS]
            })
            continue
        onboard = int(meta.get("onboardDate", 0) or 0)
        rows.append({
            "symbol": symbol, "classification": classify(meta),
            "current_exchange_info_present": True,
            "contract_type": meta.get("contractType"), "status": meta.get("status"),
            "base_asset": meta.get("baseAsset"), "quote_asset": meta.get("quoteAsset"),
            "underlying_type": meta.get("underlyingType"),
            "underlying_sub_type": meta.get("underlyingSubType") or [],
            "onboard_date_utc": dt.datetime.fromtimestamp(onboard / 1000, dt.timezone.utc).isoformat() if onboard else None,
            "delivery_date_utc": dt.datetime.fromtimestamp(meta["deliveryDate"] / 1000, dt.timezone.utc).isoformat() if meta.get("deliveryDate") else None,
            "historical_contract_status": "current_snapshot_only",
            "archive_month_validation": [month_results[(symbol, m)] for m in MONTHS]
        })

    counts = Counter(r["classification"] for r in rows)
    checks = [m for r in rows for m in r["archive_month_validation"]]
    present = [m for m in checks if m.get("archive_found") and not m.get("error")]
    missing_archives = [m for m in checks if not m.get("archive_found")]
    parse_errors = [m for m in checks if m.get("archive_found") and m.get("error")]
    gaps = sum(int(m.get("missing_expected_hours", 0)) for m in present)
    duplicates = sum(int(m.get("duplicate_timestamps", 0)) for m in present)
    bad_numeric = sum(int(m.get("bad_numeric_rows", 0)) for m in present)
    bad_shape = sum(int(m.get("bad_shape_rows", 0)) for m in present)
    off_hour = sum(int(m.get("off_hour_timestamps", 0)) for m in present)
    payload = {
        "experiment": "EXP-075", "audit_only": True, "performance_simulation_run": False,
        "started_utc": started, "finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source": {"exchange_info": EXCHANGE_INFO, "archive_index": S3},
        "exchange_info_access": "failed" if exchange_info_error else "success",
        "exchange_info_error": exchange_info_error,
        "archive_symbol_count": len(archive_symbols),
        "current_exchange_info_symbol_count": len(live),
        "classification_counts": dict(sorted(counts.items())),
        "hourly_months_requested": list(MONTHS),
        "hourly_month_checks": len(checks),
        "hourly_month_archives_validated": len(present),
        "hourly_month_archives_missing": len(missing_archives),
        "hourly_month_parse_errors": len(parse_errors),
        "missing_expected_hourly_candles_total": gaps,
        "duplicate_hourly_timestamps_total": duplicates,
        "off_hour_timestamps_total": off_hour,
        "header_rows_total": sum(int(m.get("header_rows", 0)) for m in present),
        "bad_numeric_rows_total": bad_numeric,
        "bad_shape_rows_total": bad_shape,
        "all_present_hourly_archives_clean": bool(present) and not parse_errors and gaps == 0 and duplicates == 0 and off_hour == 0 and bad_numeric == 0 and bad_shape == 0,
        "historical_universe_gate": "FAIL_OFFICIAL_METADATA_UNAVAILABLE" if exchange_info_error else "FAIL_UNRESOLVED_DELISTED_CONTRACT_TIMELINES",
        "limitations": [
            "The official current USD-M exchangeInfo endpoint was inaccessible from the GitHub Actions runner; no official current contract metadata or onboardDate values were asserted." if exchange_info_error else "exchangeInfo is a current snapshot, not a historical daily contract-status time series.",
            "Archived symbols absent from a current snapshot cannot be assigned exact delisting/status dates from archive presence alone.",
            "Archive first-observed month is not an official listing timestamp.",
            "Hourly validation covers Aug-Oct 2026 only; it does not establish Jan 2023-Oct 2026 continuity.",
            "Missing monthly archives may mean not listed, delisted, or unavailable; they are not interpolated.",
            "This is a data audit only; no strategy PnL, final equity, return, or drawdown was calculated."
        ],
        "symbols": rows
    }
    import os
    os.makedirs("research-results", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(json.dumps({k: payload[k] for k in (
        "exchange_info_access", "exchange_info_error", "archive_symbol_count",
        "current_exchange_info_symbol_count", "classification_counts", "hourly_month_checks",
        "hourly_month_archives_validated", "hourly_month_archives_missing",
        "hourly_month_parse_errors", "missing_expected_hourly_candles_total",
        "duplicate_hourly_timestamps_total", "off_hour_timestamps_total",
        "header_rows_total", "bad_numeric_rows_total", "bad_shape_rows_total", "historical_universe_gate"
    )}, indent=2))
    if len(archive_symbols) < 0.95 * 900:
        raise SystemExit("Archive inventory unexpectedly incomplete")


if __name__ == "__main__":
    main()
