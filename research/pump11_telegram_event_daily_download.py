#!/usr/bin/env python3
"""PUMP-11 daily Binance archive download + SHA256 verification. Raw ZIPs are preserved."""
import csv, hashlib, io, json, os, time, zipfile
from collections import defaultdict
from datetime import date, timedelta, datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

SOURCE = "https://raw.githubusercontent.com/SystemsLab-Sapienza/pump-and-dump-dataset/master/pump_telegram.csv"
BASE = "https://data.binance.vision/data/spot/daily/klines"
OUT = Path("out/pump11_daily")
RAW = OUT / "raw"
RAW.mkdir(parents=True, exist_ok=True)

def get(url, timeout=60):
    req = Request(url, headers={"User-Agent": "PUMP11-daily-download/1.0"})
    with urlopen(req, timeout=timeout) as resp:
        return resp.read()

def fetch_with_retry(url, attempts=4):
    last = None
    for n in range(attempts):
        try:
            return get(url)
        except HTTPError as exc:
            if exc.code == 404:
                raise
            last = f"HTTP {exc.code}"
            time.sleep(1.5 * (n + 1))
        except Exception as exc:
            last = str(exc)
            time.sleep(1.5 * (n + 1))
    raise RuntimeError(last)

def main():
    rows = list(csv.DictReader(io.StringIO(fetch_with_retry(SOURCE).decode("utf-8-sig"))))
    anchors = {}
    for r in rows:
        if r.get("exchange", "").strip().lower() != "binance":
            continue
        symbol = r["symbol"].strip().upper()
        day = date.fromisoformat(r["date"].strip())
        anchors.setdefault((symbol, day, r["hour"].strip()), r)

    event_days = sorted({(r["symbol"].strip().upper() + "BTC", date.fromisoformat(r["date"].strip()))
                         for r in anchors.values()})
    requests = sorted({(pair, day + timedelta(days=off))
                       for pair, day in event_days for off in (-2, -1, 0, 1)})

    rows_out, total_bytes, verified_bytes = [], 0, 0
    verified, failed, missing = 0, [], []
    for i, (pair, day) in enumerate(requests, 1):
        ds = day.isoformat()
        fn = f"{pair}-1m-{ds}.zip"
        url = f"{BASE}/{pair}/1m/{fn}"
        try:
            blob = fetch_with_retry(url)
            checksum_text = fetch_with_retry(url + ".CHECKSUM").decode("ascii", "replace").strip()
            expected = checksum_text.split()[0].lower()
            actual = hashlib.sha256(blob).hexdigest()
            if actual != expected:
                raise ValueError(f"SHA256 mismatch expected={expected} actual={actual}")
            # Structural validation: ZIP must open and contain at least one CSV member.
            with zipfile.ZipFile(io.BytesIO(blob)) as zf:
                members = [n for n in zf.namelist() if n.lower().endswith(".csv")]
                if not members:
                    raise ValueError("ZIP contains no CSV member")
                bad_member = zf.testzip()
                if bad_member:
                    raise ValueError(f"ZIP CRC failure: {bad_member}")
            target = RAW / pair / f"{fn}"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(blob)
            verified += 1
            verified_bytes += len(blob)
            rows_out.append({"pair": pair, "date": ds, "status": "verified",
                             "bytes": len(blob), "sha256": actual, "archive": str(target)})
        except HTTPError as exc:
            if exc.code == 404:
                missing.append({"pair": pair, "date": ds, "status": "404"})
                rows_out.append({"pair": pair, "date": ds, "status": "missing_404", "bytes": 0})
            else:
                failed.append({"pair": pair, "date": ds, "error": f"HTTP {exc.code}"})
                rows_out.append({"pair": pair, "date": ds, "status": "failed", "bytes": 0})
        except Exception as exc:
            failed.append({"pair": pair, "date": ds, "error": str(exc)})
            rows_out.append({"pair": pair, "date": ds, "status": "failed", "bytes": 0})
        if i % 25 == 0:
            print(f"downloaded and verified {i}/{len(requests)} partitions; valid={verified}; failed={len(failed)}", flush=True)
        time.sleep(0.03)

    with (OUT / "partition_manifest.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=sorted({k for r in rows_out for k in r}))
        w.writeheader(); w.writerows(rows_out)
    summary = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "source_rows": len(rows),
        "binance_unique_event_anchors": len(anchors),
        "unique_symbol_event_dates": len(event_days),
        "requested_daily_partitions": len(requests),
        "verified_archives": verified,
        "verified_zip_bytes": verified_bytes,
        "verified_zip_mb_decimal": round(verified_bytes / 1e6, 3),
        "missing_404": len(missing),
        "failed_or_checksum_errors": len(failed),
        "raw_zip_preservation": "All verified ZIPs are preserved under out/pump11_daily/raw/ and uploaded as a workflow artifact.",
        "missing_partitions": missing,
        "failures": failed,
        "scope_note": "Binance spot 1m klines, SYMBOLBTC pairs; event UTC date -2,-1,0,+1. This is a coordinated Telegram event benchmark, not natural-pump ground truth."
    }
    (OUT / "download_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("PUMP11_DOWNLOAD_SUMMARY " + json.dumps(summary, separators=(",", ":")), flush=True)
    if failed:
        raise SystemExit(f"{len(failed)} partitions failed download/checksum/ZIP validation; see manifest")
if __name__ == "__main__":
    main()
