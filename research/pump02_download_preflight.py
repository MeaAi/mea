#!/usr/bin/env python3
"""PUMP-02B preflight: estimate Binance Vision archive download volume.

Uses a deterministic, evenly spaced sample of archive object keys from the
verified PUMP-02A manifest. HEAD only; no candle data is downloaded.
"""
import json
import os
import statistics
import time
import urllib.error
import urllib.parse
import urllib.request

ENDPOINT = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/"
INPUT = "research-results/pump02_universe_audit.json"
OUTPUT = "research-results/pump02_download_preflight.json"
SAMPLE_SIZE = 60
ATTEMPTS = 5
TIMEOUT = 45


def head_size(key):
    url = ENDPOINT + urllib.parse.quote(key, safe="/-_.")
    last = None
    for attempt in range(1, ATTEMPTS + 1):
        req = urllib.request.Request(url, method="HEAD", headers={
            "User-Agent": "MEAFLOW-PUMP02-download-preflight/1.0",
            "Connection": "close",
        })
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                value = resp.headers.get("Content-Length")
                if value is None:
                    raise RuntimeError("HEAD response has no Content-Length")
                return int(value)
        except (TimeoutError, OSError, urllib.error.URLError) as exc:
            last = exc
            if attempt < ATTEMPTS:
                time.sleep(min(20, 2 ** (attempt - 1)))
    raise RuntimeError(f"HEAD failed for {key}: {last}")


def main():
    with open(INPUT, encoding="utf-8") as f:
        audit = json.load(f)
    keys = sorted(k for row in audit["symbols"] for k in row["archive_keys"])
    if not keys:
        raise RuntimeError("No archive keys in audit manifest")
    n = min(SAMPLE_SIZE, len(keys))
    # Deterministic, evenly spaced sample across sorted symbol/month keys.
    indices = sorted({round(i * (len(keys) - 1) / max(1, n - 1)) for i in range(n)})
    selected = [keys[i] for i in indices]
    sizes = []
    errors = []
    for i, key in enumerate(selected, 1):
        try:
            size = head_size(key)
            sizes.append(size)
            print(f"HEAD {i}/{len(selected)}: {size} bytes", flush=True)
        except Exception as exc:
            errors.append({"key": key, "error": str(exc)})
            print(f"HEAD {i}/{len(selected)} FAILED: {exc}", flush=True)
    if len(sizes) < max(20, int(0.8 * len(selected))):
        raise RuntimeError(f"Insufficient successful HEAD samples: {len(sizes)}/{len(selected)}")
    mean_size = statistics.mean(sizes)
    result = {
        "study": "PUMP-02B Binance Vision archive download preflight",
        "sample_method": "deterministic evenly spaced keys from sorted USDT archive manifest",
        "manifest_objects": len(keys),
        "sample_requested": len(selected),
        "sample_successful": len(sizes),
        "sample_failed": len(errors),
        "sample_bytes_min": min(sizes),
        "sample_bytes_median": statistics.median(sizes),
        "sample_bytes_mean": mean_size,
        "sample_bytes_max": max(sizes),
        "estimated_total_compressed_bytes": round(mean_size * len(keys)),
        "estimated_total_compressed_mib": round(mean_size * len(keys) / (1024 ** 2), 2),
        "errors": errors,
        "limitations": [
            "Estimate is based on sampled compressed ZIP Content-Length, not a full download.",
            "Object size varies by symbol and month; estimate is approximate.",
            "No kline files were downloaded and no event/control analysis was run."
        ]
    }
    os.makedirs("research-results", exist_ok=True)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
