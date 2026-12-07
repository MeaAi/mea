#!/usr/bin/env python3
"""Re-audit CryptoHFTData L2 sequence continuity from an existing Actions artifact."""
import argparse, io, json, zipfile
from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq
import zstandard as zstd

def read_parquet_zst(path: Path):
    with path.open("rb") as f:
        raw = zstd.ZstdDecompressor().stream_reader(f).read()
    return pq.read_table(io.BytesIO(raw)).to_pandas()

def groups(df, kind):
    x = df[df["event_type"].astype(str).str.lower() == kind].copy()
    if x.empty:
        return []
    cols = ["received_time", "first_update_id", "final_update_id", "prev_final_update_id"]
    # One exchange message can update many price levels. Group by message identity,
    # not received_time alone: several messages may share one receive timestamp.
    g = x.groupby(cols, dropna=False, sort=False).size().reset_index(name="rows")
    g = g.sort_values(["received_time", "first_update_id", "final_update_id"], kind="stable")
    out=[]
    for r in g.to_dict("records"):
        out.append({
            "received_time": int(r["received_time"]),
            "first": None if pd.isna(r["first_update_id"]) else int(r["first_update_id"]),
            "final": None if pd.isna(r["final_update_id"]) else int(r["final_update_id"]),
            "prev": None if pd.isna(r["prev_final_update_id"]) else int(r["prev_final_update_id"]),
            "rows": int(r["rows"]),
        })
    return out

def audit_file(path):
    df=read_parquet_zst(path)
    snaps=groups(df,"snapshot")
    updates=groups(df,"update")
    mismatches=[]
    # Check update-to-update sequence. A snapshot is a re-anchor; do not compare
    # update IDs across the snapshot reset. Within the file, update messages are
    # ordered by receive time and Binance update IDs.
    prev=None
    for m in updates:
        if prev is not None and m["prev"] != prev["final"]:
            mismatches.append({
                "received_time":m["received_time"],
                "expected_prev_final":prev["final"],
                "actual_prev_final":m["prev"],
                "previous_final":prev["final"],
                "first_update_id":m["first"],
                "final_update_id":m["final"],
            })
        prev=m
    return {
        "rows":len(df),
        "snapshot_rows":int((df["event_type"].astype(str).str.lower()=="snapshot").sum()),
        "update_rows":int((df["event_type"].astype(str).str.lower()=="update").sum()),
        "snapshot_messages":len(snaps),
        "update_messages":len(updates),
        "first_snapshot":snaps[0] if snaps else None,
        "last_snapshot":snaps[-1] if snaps else None,
        "first_update":updates[0] if updates else None,
        "last_update":updates[-1] if updates else None,
        "within_file_sequence_mismatches":len(mismatches),
        "mismatch_examples":mismatches[:20],
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input-dir",default="source-artifact")
    ap.add_argument("--output",default="l2_sequence_audit.json")
    args=ap.parse_args()
    root=Path(args.input_dir)
    report_path=root/"report.json"
    if not report_path.exists():
        # GitHub download-artifact may place files under a nested directory.
        found=list(root.rglob("report.json"))
        if len(found)!=1: raise SystemExit(f"expected exactly one report.json, found {len(found)}")
        report_path=found[0]
        root=report_path.parent
    source=json.loads(report_path.read_text(encoding="utf-8"))
    results=[]
    for case in source["cases"]:
        case_dir=root/case["case"]
        files=[]
        for fr in case["file_reports"]:
            if fr["status"]!="ok": continue
            dt=pd.Timestamp(fr["hour"])
            filename=f"{dt.strftime('%Y-%m-%d_%H')}.parquet.zst"
            p=case_dir/filename
            if not p.exists(): raise SystemExit(f"missing artifact file: {p}")
            qa=audit_file(p)
            qa.update({"hour":fr["hour"],"file_bytes":p.stat().st_size})
            files.append(qa)
        # Hour-boundary check: if the next hour begins with a snapshot, it is
        # a valid checkpoint; otherwise its first update must continue previous.
        cross=[]
        for i in range(1,len(files)):
            prev=files[i-1]; cur=files[i]
            first_snap=cur["first_snapshot"]
            first_update=cur["first_update"]
            if first_snap is not None:
                cross.append({"hour":cur["hour"],"status":"reanchored_by_snapshot"})
            elif prev["last_update"] and first_update:
                ok=first_update["prev"]==prev["last_update"]["final"]
                cross.append({"hour":cur["hour"],"status":"continuous" if ok else "gap",
                              "expected_prev":prev["last_update"]["final"],
                              "actual_prev":first_update["prev"]})
            else:
                cross.append({"hour":cur["hour"],"status":"unverifiable"})
        snap_hours=[f["hour"] for f in files if f["snapshot_messages"]]
        mismatches=sum(f["within_file_sequence_mismatches"] for f in files)
        gaps=sum(x["status"]=="gap" for x in cross)
        results.append({
            "case":case["case"],"symbol":case["symbol"],"anchor":case["anchor"],
            "files_checked":len(files),"snapshot_hours":snap_hours,
            "snapshot_hours_count":len(snap_hours),
            "first_snapshot_hour":snap_hours[0] if snap_hours else None,
            "last_snapshot_hour":snap_hours[-1] if snap_hours else None,
            "within_file_sequence_mismatches":mismatches,
            "hour_boundary_gaps":gaps,
            "reanchored_hours":sum(x["status"]=="reanchored_by_snapshot" for x in cross),
            "files":files,"hour_boundaries":cross,
        })
    output={"source_artifact_run_id":47705506120,"audit_method":"message identity = received_time + first/final/prev update IDs; snapshot resets treated as checkpoints","cases":results}
    Path(args.output).write_text(json.dumps(output,indent=2),encoding="utf-8")
    print(json.dumps([{k:v for k,v in c.items() if k not in ("files","hour_boundaries")} for c in results],indent=2))
if __name__=="__main__": main()
