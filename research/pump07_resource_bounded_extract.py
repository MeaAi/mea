#!/usr/bin/env python3
"""Resource-bounded PUMP-07 extraction: chronological per-symbol processing,
30-day prior-only thresholds, compact 48h anchor windows, ephemeral raw ZIPs.
"""
from __future__ import annotations
import argparse, csv, gzip, json, sys
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from pathlib import Path
import importlib.util

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("binance_public_pipeline", HERE / "binance_public_pipeline.py")
P = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(P)
MANIFEST = HERE / "PUMP07_RESOURCE_BOUNDED_MANIFEST.json"
WINDOW_MINUTES = 48 * 60
HEADER = ["open_time_ms","open","high","low","close","base_volume","quote_volume",
          "trade_count","kline_taker_buy_base","kline_taker_buy_quote",
          "agg_taker_buy_base","agg_taker_sell_base","agg_taker_buy_quote",
          "agg_taker_sell_quote","agg_taker_buy_count","agg_taker_sell_count",
          "whale_buy_quote","whale_sell_quote","ofi_base","ofi_quote",
          "agg_sell_min_price","agg_buy_max_price","size_tail_p95_count",
          "size_tail_p95_quote","size_tail_p95_buy_quote","size_tail_p95_sell_quote",
          "size_tail_p99_count","size_tail_p99_quote","size_tail_p99_buy_quote",
          "size_tail_p99_sell_quote","size_tail_ready"]

def month_of_ms(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m")

def build_targets(symbol_record, lookback_days):
    targets = []
    for event in symbol_record["events"]:
        for role, field in (("event","event_utc"),("control","control_utc")):
            dt = datetime.fromisoformat(event[field].replace("Z","+00:00"))
            anchor_ms = int(dt.timestamp() * 1000)
            targets.append({"symbol":symbol_record["symbol"],"role":role,
                            "anchor_utc":dt.isoformat().replace("+00:00","Z"),
                            "anchor_ms":anchor_ms,"start_ms":anchor_ms-WINDOW_MINUTES*60000,
                            "history_start_ms":anchor_ms-lookback_days*86400000,
                            "rows":[]})
    return targets

def feature_row(minute, bar, flow, ready):
    f = flow.get(minute, [0.0]*18)
    base_den, quote_den = f[0]+f[1], f[2]+f[3]
    return [minute*60000,bar["open"],bar["high"],bar["low"],bar["close"],bar["volume"],
            bar["quote_volume"],bar["trades"],bar["taker_buy_base"],bar["taker_buy_quote"],
            f[0],f[1],f[2],f[3],f[4],f[5],f[6],f[7],
            (f[0]-f[1])/base_den if base_den else 0.0,
            (f[2]-f[3])/quote_den if quote_den else 0.0,
            f[8],f[9],f[10],f[11],f[12],f[13],f[14],f[15],f[16],f[17],int(ready)]

def extract_symbol(symbol_record, out_dir, whale_usdt, lookback_days):
    symbol = symbol_record["symbol"]
    targets = build_targets(symbol_record, lookback_days)
    # Process every required month in strict chronological order. State is never
    # reconstructed between months, including gaps between anchor clusters.
    required_months = set()
    for t in targets:
        required_months.update(m.strftime("%Y-%m") for m in P.months_between(
            month_of_ms(t["history_start_ms"]), month_of_ms(t["anchor_ms"])))
    months = sorted(required_months)
    if not targets or len({(t["role"], t["anchor_ms"]) for t in targets}) != len(targets):
        raise ValueError(f"{symbol}: empty or duplicate anchor set")
    state = {"days":deque(),"first_day":None,"last_day":None}
    month_qa = []
    for month in months:
        # Compute expected cache paths before calling archive(): archive() may
        # raise during checksum download/verification, before returning a path.
        raw_paths = []
        for kind, name in (("klines", f"{symbol}-1m-{month}.zip"),
                           ("aggTrades", f"{symbol}-aggTrades-{month}.zip")):
            raw_paths.append(out_dir / "cache" / symbol / kind / name)
        kp = tp = None
        try:
            kp, km = P.archive("klines", symbol, month, out_dir)
            tp, tm = P.archive("aggTrades", symbol, month, out_dir)
            bars, kunits = P.load_klines(kp)
            flow, meta = P.load_aggtrades(tp, whale_usdt, state)
            mins = sorted(bars)
            missing = sum(max(0,b-a-1) for a,b in zip(mins,mins[1:]))
            for minute in mins:
                ms = minute*60000
                ready = meta["size_tail"]["daily_thresholds"].get(
                    datetime.fromtimestamp(ms/1000,timezone.utc).date().isoformat(),{}).get("ready",False)
                row = feature_row(minute,bars[minute],flow,ready)
                for target in targets:
                    if target["start_ms"] <= ms < target["anchor_ms"]:
                        target["rows"].append(row)
            month_qa.append({"month":month,"kline_rows":len(bars),"kline_timestamp_units":kunits,
                "missing_minutes_between_rows":missing,"aggtrade_rows":meta["rows"],
                "aggtrade_timestamp_units":meta["timestamp_units"],
                "first_trade_utc":meta["first_trade_utc"],"last_trade_utc":meta["last_trade_utc"],
                "klines_archive":km,"aggtrades_archive":tm,
                "rolling_state_days_after_month":len(state["days"]),
                "rolling_state_last_day":state["last_day"].isoformat() if state["last_day"] else None})
        finally:
            # Raw archives and checksum sidecars are temporary; compact outputs
            # and QA metadata are the only retained products.
            for path in raw_paths:
                Path(path).unlink(missing_ok=True)
                Path(str(path)+".CHECKSUM").unlink(missing_ok=True)
                Path(str(path)+".part").unlink(missing_ok=True)
    anchor_qa = []
    for target in targets:
        target["rows"].sort(key=lambda r:r[0])
        expected_start = target["start_ms"]
        expected_end = target["anchor_ms"]
        actual = [r[0] for r in target["rows"]]
        contiguous = len(actual)==WINDOW_MINUTES and (not actual or
            (actual[0]==expected_start and actual[-1]==expected_end-60000 and
             all(b-a==60000 for a,b in zip(actual,actual[1:]))))
        fname = f'{symbol}-{target["role"]}-{target["anchor_utc"][:10]}-{target["anchor_ms"]}.csv.gz'
        output = out_dir / fname
        with gzip.open(output,"wt",encoding="utf-8",newline="") as gz:
            writer=csv.writer(gz); writer.writerow(HEADER); writer.writerows(target["rows"])
        anchor_qa.append({"symbol":symbol,"role":target["role"],"anchor_utc":target["anchor_utc"],
            "window_start_utc":datetime.fromtimestamp(expected_start/1000,timezone.utc).isoformat(),
            "window_end_exclusive_utc":target["anchor_utc"],"expected_minutes":WINDOW_MINUTES,
            "actual_minutes":len(actual),"contiguous_48h":contiguous,"feature_file":fname})
    return {"symbol":symbol,"months":month_qa,"anchors":anchor_qa}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--manifest",default=str(MANIFEST))
    ap.add_argument("--out",default="pump07-resource-bounded-output")
    ap.add_argument("--whale-usdt",type=float,default=100000.0)
    args=ap.parse_args()
    manifest=json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    report={"study":manifest["study"],"manifest":Path(args.manifest).name,
        "created_utc":datetime.now(timezone.utc).isoformat(),"source":"Binance Vision USD-M Futures",
        "threshold_method":"approximate log-histogram p95/p99 from previous 30 completed UTC days only",
        "window_minutes":WINDOW_MINUTES,"symbols":[],"raw_archives_retained":False}
    for record in manifest["symbols"]:
        print(f'[{record["symbol"]}] chronological extraction starting',flush=True)
        result=extract_symbol(record,out,args.whale_usdt,manifest["lookback_days"])
        report["symbols"].append(result)
        print(f'[{record["symbol"]}] extracted {len(result["anchors"])} anchor windows',flush=True)
    all_anchors=[a for s in report["symbols"] for a in s["anchors"]]
    expected_anchor_count = sum(2 * len(s["events"]) for s in manifest["symbols"])
    report["anchor_count"]=len(all_anchors)
    report["expected_anchor_count"]=expected_anchor_count
    report["anchors_with_complete_48h"]=sum(a["contiguous_48h"] for a in all_anchors)
    report["all_windows_complete"]=(report["anchor_count"]==expected_anchor_count and
        report["anchors_with_complete_48h"]==expected_anchor_count)
    report["archive_month_count"]=sum(len(s["months"]) for s in report["symbols"])
    (out/"qa_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("QA SUMMARY "+json.dumps({k:v for k,v in report.items() if k!="symbols"}),flush=True)
    if not report["all_windows_complete"]:
        raise RuntimeError("One or more anchor windows do not contain exactly 2,880 contiguous 1m bars; inspect QA report.")

if __name__=="__main__":
    try: main()
    except Exception as exc:
        print(f"FATAL: {exc}",file=sys.stderr); raise
