#!/usr/bin/env python3
"""PUMP-11 matched non-event control archive HEAD audit; never downloads ZIP bodies."""
import csv, io, json, time
from collections import defaultdict
from datetime import date, datetime, timedelta
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from pathlib import Path

SOURCE = "https://raw.githubusercontent.com/SystemsLab-Sapienza/pump-and-dump-dataset/master/pump_telegram.csv"
BASE = "https://data.binance.vision/data/spot/daily/klines"
OUT = Path("out/pump11_controls")
OFFSETS = [v for n in range(2, 14) for v in (-7*n, 7*n)]  # +/-14 through +/-91 days

def request(url):
    req = Request(url, method="HEAD", headers={"User-Agent": "PUMP11-control-head-audit/1.0"})
    try:
        with urlopen(req, timeout=30) as r:
            return r.status, int(r.headers.get("Content-Length") or 0), ""
    except HTTPError as e:
        return e.code, 0, f"HTTP {e.code}"
    except Exception as e:
        return 0, 0, str(e)

def main():
    req = Request(SOURCE, headers={"User-Agent": "PUMP11-control-head-audit/1.0"})
    with urlopen(req, timeout=60) as r:
        source = list(csv.DictReader(io.StringIO(r.read().decode("utf-8-sig"))))

    anchors = {}
    for r in source:
        if r.get("exchange", "").strip().lower() != "binance":
            continue
        key = (r["symbol"].strip().upper(), r["date"].strip(), r["hour"].strip())
        anchors.setdefault(key, r)

    units = defaultdict(list)
    for (symbol, day, hour), r in anchors.items():
        units[(symbol + "BTC", date.fromisoformat(day))].append(hour)
    sorted_units = sorted(units.items(), key=lambda x: (x[0][0], x[0][1]))
    event_dates = defaultdict(set)
    for (pair, day), _ in sorted_units:
        event_dates[pair].add(day)

    chosen = defaultdict(list)
    manifest, selected = [], []
    for idx, ((pair, event_day), hours) in enumerate(sorted_units):
        side_first = -1 if idx % 2 == 0 else 1
        offsets = sorted(OFFSETS, key=lambda x: (abs(x), 0 if (1 if x > 0 else -1) == side_first else 1))
        picked = None
        attempts = []
        for off in offsets:
            cand = event_day + timedelta(days=off)
            # Avoid known announcement windows and previously selected controls for this symbol.
            if any(abs((cand - d).days) <= 7 for d in event_dates[pair]):
                continue
            if any(abs((cand - d).days) < 7 for d in chosen[pair]):
                continue
            day_rows = []
            all_ok = True
            for delta in (-2, -1, 0, 1):
                d = cand + timedelta(days=delta)
                fn = f"{pair}-1m-{d.isoformat()}.zip"
                url = f"{BASE}/{pair}/1m/{fn}"
                status, size, err = request(url)
                cstatus, _, cerr = request(url + ".CHECKSUM")
                row = {"pair": pair, "event_date": event_day.isoformat(),
                       "control_date": cand.isoformat(), "offset_days": off,
                       "archive_date": d.isoformat(), "archive_status": status,
                       "archive_bytes": size, "checksum_status": cstatus,
                       "error": err or cerr}
                day_rows.append(row)
                if status != 200 or cstatus != 200:
                    all_ok = False
                time.sleep(0.025)
            attempts.extend(day_rows)
            if all_ok:
                picked = (cand, off, day_rows)
                break
        if picked:
            cand, off, day_rows = picked
            chosen[pair].append(cand)
            selected.append({"pair": pair, "event_date": event_day.isoformat(),
                             "control_date": cand.isoformat(), "offset_days": off,
                             "hours": ";".join(sorted(set(hours))), "status": "matched"})
            manifest.extend(day_rows)
        else:
            selected.append({"pair": pair, "event_date": event_day.isoformat(),
                             "control_date": "", "offset_days": "", "hours": ";".join(sorted(set(hours))),
                             "status": "no_complete_candidate"})
            # Preserve metadata of attempted candidates for diagnosis.
            manifest.extend(attempts)

        if (idx + 1) % 25 == 0:
            print(f"processed {idx+1}/{len(sorted_units)} event units; matched={sum(x['status']=='matched' for x in selected)}", flush=True)

    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "control_selection.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(selected[0]))
        w.writeheader(); w.writerows(selected)
    with (OUT / "control_head_manifest.csv").open("w", newline="", encoding="utf-8") as f:
        fields = ["pair","event_date","control_date","offset_days","archive_date","archive_status","archive_bytes","checksum_status","error"]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(manifest)

    matched = [x for x in selected if x["status"] == "matched"]
    matched_keys = {(x["pair"], x["control_date"]) for x in matched}
    chosen_rows = [x for x in manifest if (x["pair"], x["control_date"]) in matched_keys]
    summary = {
        "binance_unique_anchors": len(anchors),
        "event_symbol_dates": len(sorted_units),
        "matched_event_units": len(matched),
        "unmatched_event_units": len(selected) - len(matched),
        "unique_control_symbol_dates": len(matched_keys),
        "selected_control_partitions": len(chosen_rows),
        "available_control_partitions": sum(1 for x in chosen_rows if x["archive_status"] == 200 and x["checksum_status"] == 200),
        "estimated_control_zip_bytes": sum(x["archive_bytes"] for x in chosen_rows if x["archive_status"] == 200 and x["checksum_status"] == 200),
        "estimated_control_zip_mb_decimal": round(sum(x["archive_bytes"] for x in chosen_rows if x["archive_status"] == 200 and x["checksum_status"] == 200) / 1e6, 3),
        "candidate_offsets_days": OFFSETS,
        "selection_rule": "same weekday; same event UTC hour(s); offsets +/-14..91 days; exclude any symbol announcement within 7d; no reused control date or controls <7d apart; metadata-only fallback",
        "market_zip_bodies_downloaded": 0
    }
    (OUT / "control_head_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("PUMP11_CONTROL_HEAD_SUMMARY " + json.dumps(summary, separators=(",", ":")), flush=True)

if __name__ == "__main__":
    main()
