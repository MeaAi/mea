#!/usr/bin/env python3
"""PUMP-11 descriptive event-window extraction; no model fitting or threshold tuning."""
import csv, io, json, math, statistics, zipfile
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path("out/pump11_daily")
RAW = ROOT / "raw"
SOURCE = "https://raw.githubusercontent.com/SystemsLab-Sapienza/pump-and-dump-dataset/master/pump_telegram.csv"
KLINE_FIELDS = 12
HOURS = (6, 12, 24, 48)

def fetch_source():
    from urllib.request import Request, urlopen
    req = Request(SOURCE, headers={"User-Agent": "PUMP11-event-study/1.0"})
    with urlopen(req, timeout=60) as r:
        return list(csv.DictReader(io.StringIO(r.read().decode("utf-8-sig"))))

def load_day(pair, day):
    fn = f"{pair}-1m-{day}.zip"
    path = RAW / pair / fn
    with zipfile.ZipFile(path) as outer:
        with zipfile.ZipFile(io.BytesIO(outer.read(f"{pair}-1m-{day}.csv"))) as inner:
            members = [n for n in inner.namelist() if n.lower().endswith(".csv")]
            if len(members) != 1:
                raise ValueError(f"{pair} {day}: expected one CSV, got {len(members)}")
            rows = []
            for raw in csv.reader(io.StringIO(inner.read(members[0]).decode("utf-8"))):
                if len(raw) != KLINE_FIELDS:
                    raise ValueError(f"{pair} {day}: expected 12 columns, got {len(raw)}")
                rows.append((int(raw[0]), float(raw[1]), float(raw[2]), float(raw[3]),
                             float(raw[4]), float(raw[7]), int(raw[8]), float(raw[10])))
            return rows

def window_metrics(rows, start_ms, end_ms):
    w = [r for r in rows if start_ms <= r[0] < end_ms]
    if not w:
        return {"n": 0, "quote": None, "trades": None, "buy_share": None,
                "ret": None, "range": None, "rv": None, "max_gap_min": None}
    w.sort(key=lambda r: r[0])
    quote = sum(r[5] for r in w)
    trades = sum(r[6] for r in w)
    buy = sum(r[7] for r in w)
    valid_returns = []
    for a, b in zip(w, w[1:]):
        if b[0] - a[0] == 60000 and a[4] > 0 and b[4] > 0:
            valid_returns.append(math.log(b[4] / a[4]))
    max_gap = max((b[0] - a[0]) // 60000 for a, b in zip(w, w[1:])) if len(w) > 1 else None
    return {
        "n": len(w), "quote": quote, "trades": trades,
        "buy_share": buy / quote if quote > 0 else None,
        "ret": w[-1][4] / w[0][1] - 1 if w[0][1] > 0 else None,
        "range": max(r[2] for r in w) / min(r[3] for r in w) - 1 if min(r[3] for r in w) > 0 else None,
        "rv": statistics.pstdev(valid_returns) * math.sqrt(len(valid_returns)) if len(valid_returns) > 1 else None,
        "max_gap_min": max_gap
    }

def safe_ratio(a, b):
    return a / b if a is not None and b is not None and b > 0 else None

def main():
    source = fetch_source()
    anchors = {}
    for r in source:
        if r.get("exchange", "").strip().lower() != "binance":
            continue
        symbol = r["symbol"].strip().upper()
        day = r["date"].strip()
        hour = r["hour"].strip()
        key = (symbol, day, hour, "binance")
        anchors.setdefault(key, r)

    by_pair_day = defaultdict(list)
    for r in anchors.values():
        pair = r["symbol"].strip().upper() + "BTC"
        day = datetime.strptime(r["date"].strip(), "%Y-%m-%d").date()
        by_pair_day[(pair, day)].append(r)

    out_rows, excluded = [], []
    for (pair, event_day), events in sorted(by_pair_day.items()):
        days = [event_day + timedelta(days=o) for o in (-2, -1, 0, 1)]
        try:
            bars = []
            for d in days:
                bars.extend(load_day(pair, d.isoformat()))
        except FileNotFoundError:
            excluded.extend({"pair": pair, "date": event_day.isoformat(),
                             "hour": e["hour"], "reason": "missing daily archive"} for e in events)
            continue
        bars.sort(key=lambda r: r[0])
        for e in sorted(events, key=lambda x: x["hour"]):
            event_dt = datetime.strptime(e["date"].strip() + " " + e["hour"].strip(),
                                         "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
            event_ms = int(event_dt.timestamp() * 1000)
            row = {"symbol": e["symbol"].strip().upper(), "pair": pair,
                   "group": e["group"].strip(), "event_utc": event_dt.isoformat(),
                   "source_exchange": "binance"}
            metrics = {}
            for h in HOURS:
                metrics[h] = window_metrics(bars, event_ms - h*3600000, event_ms)
                for k, v in metrics[h].items():
                    row[f"pre_{h}h_{k}"] = v
            # Matched adjacent pre-event segments are descriptive acceleration measures only.
            for h, earlier_start in ((6, 12), (12, 24), (24, 48)):
                recent = metrics[h]
                earlier = window_metrics(bars, event_ms - earlier_start*3600000,
                                         event_ms - h*3600000)
                row[f"quote_accel_{h}h"] = safe_ratio(recent["quote"], earlier["quote"])
                row[f"trade_accel_{h}h"] = safe_ratio(recent["trades"], earlier["trades"])
            # Post-announcement response is an outcome diagnostic, never an input feature.
            pre_close_candidates = [r for r in bars if r[0] < event_ms]
            base = pre_close_candidates[-1][4] if pre_close_candidates else None
            for h in (1, 6, 24):
                post = [r for r in bars if event_ms <= r[0] < event_ms + h*3600000]
                row[f"post_{h}h_n"] = len(post)
                row[f"post_{h}h_close_ret"] = (post[-1][4] / base - 1) if post and base and base > 0 else None
                row[f"post_{h}h_high_ret"] = (max(r[2] for r in post) / base - 1) if post and base and base > 0 else None
            out_rows.append(row)

    out_rows.sort(key=lambda r: (r["symbol"], r["event_utc"], r["group"]))
    if not out_rows:
        raise SystemExit("No complete event anchors extracted")
    ROOT.mkdir(parents=True, exist_ok=True)
    with (ROOT / "event_features.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0]))
        w.writeheader()
        w.writerows(out_rows)

    def vals(key):
        return [float(r[key]) for r in out_rows if r.get(key) not in ("", None)]
    summary = {
        "source_rows": len(source), "binance_unique_anchors": len(anchors),
        "complete_anchors": len(out_rows), "excluded_anchors": len(excluded),
        "complete_symbol_event_dates": len(by_pair_day) - len({(x["pair"], x["date"]) for x in excluded}),
        "years": {str(y): sum(1 for r in out_rows if r["event_utc"].startswith(str(y)))
                  for y in sorted({int(r["event_utc"][:4]) for r in out_rows})},
        "median_pre_6h_quote": statistics.median(vals("pre_6h_quote")) if vals("pre_6h_quote") else None,
        "median_pre_24h_quote": statistics.median(vals("pre_24h_quote")) if vals("pre_24h_quote") else None,
        "median_quote_accel_6h": statistics.median(vals("quote_accel_6h")) if vals("quote_accel_6h") else None,
        "events_quote_accel_6h_ge_2": sum(1 for x in vals("quote_accel_6h") if x >= 2),
        "events_quote_accel_6h_n": len(vals("quote_accel_6h")),
        "post_24h_high_ge_20pct": sum(1 for x in vals("post_24h_high_ret") if x >= .20),
        "post_24h_high_n": len(vals("post_24h_high_ret")),
        "median_post_24h_high_ret": statistics.median(vals("post_24h_high_ret")) if vals("post_24h_high_ret") else None,
        "excluded": excluded,
        "interpretation": "Descriptive event study only; no controls, no model, no threshold optimization, no false-alert rate estimate."
    }
    (ROOT / "event_study_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("PUMP11_EVENT_STUDY_SUMMARY " + json.dumps(summary, separators=(",", ":")), flush=True)

if __name__ == "__main__":
    main()
