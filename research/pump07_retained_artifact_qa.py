#!/usr/bin/env python3
"""Validate a previously retained PUMP-07 Binance artifact without re-downloading market data."""
import csv, gzip, hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(sys.argv[1])
reports = list(ROOT.rglob("qa_report.json"))
if len(reports) != 1:
    raise SystemExit(f"Expected exactly one qa_report.json, found {len(reports)}")
report = json.loads(reports[0].read_text(encoding="utf-8"))
checks = 0

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

for symbol, months in report["symbols"].items():
    for month, data in months.items():
        feature = ROOT / data["features"]["path"]
        if not feature.exists():
            feature = next(ROOT.rglob(data["features"]["path"]), None)
        assert feature and feature.exists(), f"Missing feature file: {symbol} {month}"
        with gzip.open(feature, "rt", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            rows = list(reader)
            fields = reader.fieldnames
        assert len(rows) == data["features"]["rows"] == data["klines"]["rows"], (symbol, month, len(rows))
        required = {"size_tail_p95_count","size_tail_p95_quote","size_tail_p95_buy_quote",
                    "size_tail_p95_sell_quote","size_tail_p99_count","size_tail_p99_quote",
                    "size_tail_p99_buy_quote","size_tail_p99_sell_quote","size_tail_ready"}
        assert required.issubset(set(fields)), f"Missing columns: {required-set(fields)}"
        thresholds = data["features"]["size_tail"]["daily_thresholds"]
        ready_days = [day for day, meta in thresholds.items() if meta["ready"]]
        warmup_days = [day for day, meta in thresholds.items() if not meta["ready"]]
        # The first month can legitimately be entirely warm-up; readiness should begin
        # only after 30 complete prior calendar days are available.
        assert all(thresholds[d]["p95_usdt"] and thresholds[d]["p99_usdt"] for d in ready_days)
        assert all(thresholds[d]["prior_days"] == 30 for d in ready_days), "Expected exactly 30 prior daily histograms"
        assert all(not thresholds[d]["p95_usdt"] and not thresholds[d]["p99_usdt"] for d in warmup_days)
        for row in rows:
            day = datetime.fromtimestamp(int(row["open_time_ms"])/1000, timezone.utc).date().isoformat()
            expected_ready = bool(thresholds.get(day, {}).get("ready", False))
            assert int(row["size_tail_ready"]) == int(expected_ready), f"ready mismatch {symbol} {month} {day}"
            if not expected_ready:
                for col in required - {"size_tail_ready"}:
                    assert float(row[col]) == 0.0, f"warmup leakage {col} {day}"
        raw_dir = ROOT / "cache" / symbol / "aggTrades"
        zip_files = list(raw_dir.glob(f"{symbol}-aggTrades-{month}.zip"))
        assert len(zip_files) == 1, f"Missing raw aggTrades archive {symbol} {month}"
        checksum = Path(str(zip_files[0]) + ".CHECKSUM")
        assert checksum.exists(), f"Missing checksum {checksum.name}"
        expected = checksum.read_text(encoding="utf-8").strip().split()[0].lower()
        assert sha256(zip_files[0]) == expected, f"Raw archive checksum mismatch {symbol} {month}"
        status = f"{len(ready_days)} ready days" if ready_days else "warm-up month (expected)"
        print(f"PASS {symbol} {month}: {len(rows):,} minute rows; {status}; raw checksum OK")
        checks += 1

print(f"RETAINED-ARTIFACT QA PASS: {checks} symbol-month partitions. Parser/feature QA only; not a predictive backtest.")
