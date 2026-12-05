#!/usr/bin/env python3
"""PUMP28 frozen KITEUSDT archive audit, bounded download, and analysis."""
import csv
import hashlib
import subprocess
import sys
import time
import urllib.error
import urllib.request
from urllib.parse import quote
import zipfile
from datetime import date, timedelta
from pathlib import Path

ROOT = Path("pump28_results")
RAW = ROOT / "raw"
OUT = ROOT / "analysis"
CAP = 50_000_000
SYMBOL = "\u6211\u8e0f\u9a6c\u6765\u4e86USDT"
PAIRS = [
    ("2026-03-29T07:00:00Z", "2026-03-05T16:00:00Z"),
    ("2026-03-29T07:00:00Z", "2026-03-18T03:00:00Z"),
    ("2026-03-29T07:00:00Z", "2026-03-18T11:00:00Z"),
    ("2026-03-29T07:00:00Z", "2026-03-12T09:00:00Z"),
    ("2026-03-29T07:00:00Z", "2026-03-18T10:00:00Z"),
]

def day_of(ts):
    return date.fromisoformat(ts[:10])

def archive_url(symbol, day):
    symbol_path = quote(symbol, safe="")
    return ("https://data.binance.vision/data/futures/um/daily/aggTrades/"
            + symbol_path + "/" + symbol_path + "-aggTrades-" + day + ".zip")

def request(url, method):
    req = urllib.request.Request(url, method=method, headers={"User-Agent": "PUMP28-research"})
    with urllib.request.urlopen(req, timeout=45) as response:
        return response.status, response.headers, response.read() if method == "GET" else b""

def main():
    RAW.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    pairs_path = ROOT / "pairs.csv"
    with pairs_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["symbol", "event_anchor_utc", "control_anchor_utc"])
        for event, control in PAIRS:
            w.writerow([SYMBOL, event, control])

    days = set()
    for event, control in PAIRS:
        for ts in (event, control):
            d = day_of(ts)
            for offset in (-1, 0, 1):
                days.add((SYMBOL, (d + timedelta(days=offset)).isoformat()))

    manifest = []
    for symbol, day in sorted(days):
        url = archive_url(symbol, day)
        try:
            status, headers, _ = request(url, "HEAD")
            size = int(headers.get("Content-Length", ""))
            manifest.append([symbol, day, status, size, url])
        except Exception as exc:
            manifest.append([symbol, day, "ERROR", "", url])
            print("HEAD_FAILED", symbol, day, repr(exc))

    audit_path = ROOT / "head_audit.csv"
    with audit_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["symbol", "date", "status", "bytes", "url"])
        w.writerows(manifest)

    good = [row for row in manifest if row[2] == 200 and isinstance(row[3], int) and row[3] >= 0]
    total = sum(row[3] for row in good)
    print("unique_archives=" + str(len(days)))
    print("head_success=" + str(len(good)) + "/" + str(len(days)))
    print("compressed_bytes=" + str(total))
    print("compressed_MB=" + format(total / 1_000_000, ".3f"))
    if len(good) != len(days):
        raise RuntimeError("HEAD audit incomplete; download stopped")
    if total > CAP:
        raise RuntimeError("Archive cap exceeded; download stopped before GET")

    sums = []
    for symbol, day, status, expected, url in manifest:
        target = RAW / (symbol + "-" + day + ".zip")
        _, _, data = request(url, "GET")
        if len(data) != expected:
            raise RuntimeError("SIZE_MISMATCH " + day + " expected=" + str(expected) + " actual=" + str(len(data)))
        target.write_bytes(data)
        with zipfile.ZipFile(target) as zf:
            bad = zf.testzip()
            if bad:
                raise RuntimeError("ZIP_CRC_FAILURE " + target.name + " " + bad)
        sums.append(hashlib.sha256(data).hexdigest() + "  " + str(target))
        print("DOWNLOADED", day, len(data))
        time.sleep(0.15)

    (ROOT / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")
    cmd = [
        sys.executable, "research/pump14_forward24h_analyze.py",
        "--pairs", str(pairs_path), "--archives", str(RAW), "--output", str(OUT)
    ]
    print("ANALYZER_COMMAND", " ".join(cmd))
    subprocess.run(cmd, check=True)
    rule_cmd = [
        sys.executable, "research/pump28_evaluate_frozen_rule.py",
        "--diagnostics", str(OUT / "paired_diagnostics.csv"),
        "--validation", str(OUT / "pair_validation.csv"),
        "--output", str(OUT)
    ]
    print("FROZEN_RULE_COMMAND", " ".join(rule_cmd))
    subprocess.run(rule_cmd, check=True)
    print("PUMP28_KITE_BATCH_ANALYSIS_COMPLETED")

if __name__ == "__main__":
    main()
