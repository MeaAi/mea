#!/usr/bin/env python3
"""
PUMP32 live candidate scanner with an explicit +20% event-threshold price.
IMPORTANT: target_price_20pct is the PUMP event-label threshold, NOT a learned
price forecast, expected value, or probability. No orders are placed.
"""
import argparse, csv, json, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

BASE_URL = "https://fapi.binance.com"
OUT = Path("pump_live_output")
SIGNALS = OUT / "pump_live_signals.csv"
SCANS = OUT / "pump_live_scans.csv"
SIGNAL_FIELDS = [
    "scan_time_utc","symbol","signal_time_utc","current_price",
    "target_price_20pct","target_kind","target_horizon_hours",
    "return_12h_pct","return_3h_pct","recovery_18h_pct",
    "rule","data_quality"
]
SCAN_FIELDS = ["scan_time_utc","symbols_scanned","signals_found","errors"]

def api_json(path, params=None, timeout=20):
    from urllib.parse import urlencode
    url = BASE_URL + path
    if params: url += "?" + urlencode(params)
    req = Request(url, headers={"User-Agent":"PUMP32-live-scanner/1.0"})
    with urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))

def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def evaluate_klines(symbol, rows):
    # Binance kline fields: open time, open, high, low, close, volume, close time...
    if len(rows) < 1081:
        return None, "insufficient_klines"
    # Ignore the currently forming candle.
    now_ms = int(time.time() * 1000)
    closed = [r for r in rows if int(r[6]) < now_ms]
    if len(closed) < 1080:
        return None, "insufficient_closed_klines"
    w = closed[-1080:]  # 18 completed hours
    times = [int(r[0]) for r in w]
    if any(times[i] - times[i-1] != 60_000 for i in range(1, len(times))):
        return None, "non_contiguous_1m_data"
    closes = [float(r[4]) for r in w]
    lows = [float(r[3]) for r in w]
    if min(closes) <= 0 or min(lows) <= 0:
        return None, "invalid_price"
    current = closes[-1]
    p12 = closes[-1-720]
    p3 = closes[-1-180]
    r12 = current / p12 - 1.0
    r3 = current / p3 - 1.0
    recovery = current / min(lows) - 1.0
    if r12 >= 0.0115 and r3 < 0.5 * r12 and recovery >= 0.03:
        return {
            "symbol": symbol,
            "signal_time_utc": datetime.fromtimestamp(int(w[-1][6])/1000, timezone.utc).isoformat(timespec="seconds"),
            "current_price": current,
            "target_price_20pct": current * 1.20,
            "target_kind": "event_threshold_not_forecast",
            "target_horizon_hours": 48,
            "return_12h_pct": r12 * 100,
            "return_3h_pct": r3 * 100,
            "recovery_18h_pct": recovery * 100,
            "rule": "PUMP32: r12>=1.15%; r3<0.5*r12; recovery18>=3%",
            "data_quality": "PASS"
        }, "signal"
    return None, "no_signal"

def append_csv(path, fields, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        if not exists: writer.writeheader()
        writer.writerow(row)

def run_scan(max_symbols=20, verbose=False):
    started = utc_now()
    exchange = api_json("/fapi/v1/exchangeInfo")
    symbols = sorted(
        s["symbol"] for s in exchange["symbols"]
        if s.get("quoteAsset") == "USDT"
        and s.get("contractType") == "PERPETUAL"
        and s.get("status") == "TRADING"
    )[:max_symbols]
    found, errors = [], 0
    for symbol in symbols:
        try:
            rows = api_json("/fapi/v1/klines", {"symbol":symbol,"interval":"1m","limit":1081})
            result, status = evaluate_klines(symbol, rows)
            if result:
                result["scan_time_utc"] = started
                append_csv(SIGNALS, SIGNAL_FIELDS, result)
                found.append(result)
                if verbose: print(f"{symbol}: {result['current_price']} -> +20% threshold {result['target_price_20pct']}")
        except Exception as exc:
            errors += 1
            if verbose: print(f"{symbol}: ERROR {type(exc).__name__}: {exc}")
    append_csv(SCANS, SCAN_FIELDS, {
        "scan_time_utc":started,"symbols_scanned":len(symbols),
        "signals_found":len(found),"errors":errors
    })
    print(f"{started} | scanned={len(symbols)} | signals={len(found)} | errors={errors}")
    return found, errors

def main():
    p = argparse.ArgumentParser(description="PUMP32 scanner; no trading/orders.")
    p.add_argument("--max-symbols", type=int, default=20)
    p.add_argument("--interval", type=int, default=60, help="seconds between scans")
    p.add_argument("--once", action="store_true")
    p.add_argument("--verbose", action="store_true")
    a = p.parse_args()
    if a.max_symbols < 1 or a.interval < 5:
        p.error("--max-symbols must be >=1 and --interval >=5")
    while True:
        run_scan(a.max_symbols, a.verbose)
        if a.once: break
        time.sleep(a.interval)

if __name__ == "__main__":
    main()
