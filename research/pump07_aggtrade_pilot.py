#!/usr/bin/env python3
"""Download and validate a small Binance USD-M Futures aggTrades pilot.

Example:
  python pump07_aggtrade_pilot.py --year 2024 --month 5 \
      --symbols BTCUSDT ETHUSDT SOLUSDT --out data/pump07_pilot

Uses only the Python standard library. Downloads public Binance Vision ZIP and
CHECKSUM files, verifies SHA-256, validates the seven-column USD-M aggTrades
schema, and writes a compact JSON manifest. It does not run a signal backtest.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import urllib.error
import urllib.request
import zipfile
from decimal import Decimal, InvalidOperation
from pathlib import Path


BASE = "https://data.binance.vision/data/futures/um/monthly/aggTrades"


def download(url: str, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "PUMP07-research/1.0"})
    with urllib.request.urlopen(req, timeout=90) as response, path.open("wb") as out:
        while True:
            block = response.read(1024 * 1024)
            if not block:
                break
            out.write(block)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def expected_checksum(path: Path) -> str:
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        raise ValueError(f"Empty checksum file: {path}")
    return text.split()[0].lower()


def inspect_zip(path: Path) -> dict:
    rows = 0
    first_ts = None
    last_ts = None
    aggressive_buy_count = 0
    aggressive_sell_count = 0
    aggressive_buy_quote = Decimal("0")
    aggressive_sell_quote = Decimal("0")
    bad_rows = 0
    header_skipped = False

    with zipfile.ZipFile(path) as archive:
        csv_names = [n for n in archive.namelist() if n.lower().endswith(".csv")]
        if len(csv_names) != 1:
            raise ValueError(f"Expected exactly one CSV in {path.name}; found {csv_names}")
        with archive.open(csv_names[0]) as raw:
            import io
            reader = csv.reader(io.TextIOWrapper(raw, encoding="utf-8", newline=""))
            for row in reader:
                if not row:
                    continue
                if row[0].strip().lower() in {"aggtradeid", "aggregate tradeid", "aggregate_trade_id"}:
                    header_skipped = True
                    continue
                if len(row) != 7:
                    bad_rows += 1
                    continue
                try:
                    price = Decimal(row[1])
                    qty = Decimal(row[2])
                    ts = int(row[5])
                    buyer_is_maker = row[6].strip().lower() == "true"
                    quote = price * qty
                except (InvalidOperation, ValueError, IndexError):
                    bad_rows += 1
                    continue

                rows += 1
                first_ts = ts if first_ts is None else min(first_ts, ts)
                last_ts = ts if last_ts is None else max(last_ts, ts)
                # If buyer is maker, seller was the taker (aggressive sell).
                if buyer_is_maker:
                    aggressive_sell_count += 1
                    aggressive_sell_quote += quote
                else:
                    aggressive_buy_count += 1
                    aggressive_buy_quote += quote

    if rows == 0:
        raise ValueError(f"No valid aggTrade rows found in {path.name}")
    if bad_rows:
        raise ValueError(f"{bad_rows} malformed rows found in {path.name}")

    return {
        "rows": rows,
        "first_timestamp_ms": first_ts,
        "last_timestamp_ms": last_ts,
        "header_skipped": header_skipped,
        "aggressive_buy_count": aggressive_buy_count,
        "aggressive_sell_count": aggressive_sell_count,
        "aggressive_buy_quote_notional": str(aggressive_buy_quote),
        "aggressive_sell_quote_notional": str(aggressive_sell_quote),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--year", type=int, required=True)
    parser.add_argument("--month", type=int, required=True)
    parser.add_argument("--symbols", nargs="+", default=["BTCUSDT", "ETHUSDT", "SOLUSDT"])
    parser.add_argument("--out", default="data/pump07_pilot")
    args = parser.parse_args()

    if not 1 <= args.month <= 12:
        parser.error("--month must be between 1 and 12")

    out_dir = Path(args.out)
    results = {
        "market": "Binance USD-M Futures",
        "data_type": "monthly aggTrades",
        "year": args.year,
        "month": args.month,
        "symbols": {},
        "note": "Ingestion validation only; no predictive test or trading backtest.",
    }

    for symbol in args.symbols:
        filename = f"{symbol}-aggTrades-{args.year}-{args.month:02d}.zip"
        folder = out_dir / symbol
        zip_path = folder / filename
        checksum_path = folder / f"{filename}.CHECKSUM"
        base_url = f"{BASE}/{symbol}/{filename}"

        if not zip_path.exists():
            download(base_url, zip_path)
        if not checksum_path.exists():
            download(base_url + ".CHECKSUM", checksum_path)

        actual = sha256(zip_path)
        expected = expected_checksum(checksum_path)
        if actual != expected:
            raise RuntimeError(
                f"SHA-256 mismatch for {filename}: expected {expected}, got {actual}"
            )

        summary = inspect_zip(zip_path)
        summary.update({
            "zip": str(zip_path),
            "zip_bytes": zip_path.stat().st_size,
            "sha256": actual,
            "checksum_verified": True,
        })
        results["symbols"][symbol] = summary
        print(
            f"{symbol}: rows={summary['rows']:,}, "
            f"buy_notional={summary['aggressive_buy_quote_notional']}, "
            f"sell_notional={summary['aggressive_sell_quote_notional']}"
        )

    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = out_dir / "pilot_manifest.json"
    manifest.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Manifest written: {manifest}")


if __name__ == "__main__":
    main()
