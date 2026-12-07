#!/usr/bin/env python3
"""Deduplicated message-level CryptoHFTData Binance L2 sequence audit."""
import argparse,io,json
from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq
import zstandard as zstd

def read_file(path):
    with path.open("rb") as f: raw=zstd.ZstdDecompressor().stream_reader(f).read()
    return pq.read_table(io.BytesIO(raw)).to_pandas()

def extract_messages(df,kind):
    x=df[df.event_type.astype(str).str.lower()==kind].copy()
    if x.empty:return []
    # Price-level rows belonging to one exchange update can have different
    # collector receive timestamps. Update IDs, not receive_time, define a message.
    keys=["first_update_id","final_update_id","prev_final_update_id"]
    g=x.groupby(keys,dropna=False,sort=False).agg(
        receive_min=("received_time","min"),receive_max=("received_time","max"),
        row_count=("received_time","size")).reset_index()
    g=g.sort_values(["final_update_id","first_update_id"],kind="stable")
    out=[]
    for r in g.to_dict("records"):
        out.append({"type":kind,"first":None if pd.isna(r["first_update_id"]) else int(r["first_update_id"]),
            "final":None if pd.isna(r["final_update_id"]) else int(r["final_update_id"]),
            "prev":None if pd.isna(r["prev_final_update_id"]) else int(r["prev_final_update_id"]),
            "receive_min":int(r["receive_min"]),"receive_max":int(r["receive_max"]),
            "rows":int(r["row_count"])})
    return out

def audit_file(path):
    df=read_file(path); snaps=extract_messages(df,"snapshot"); updates=extract_messages(df,"update")
    # A snapshot supersedes all earlier state. Continue sequence checks from the
    # latest checkpoint and ignore updates whose final ID is at/before it.
    snap= max(snaps,key=lambda m:(m["final"] if m["final"] is not None else -1,m["receive_max"])) if snaps else None
    active=[m for m in updates if snap is None or m["final"] is None or m["final"]>snap["final"]]
    mismatches=[]; prev=snap["final"] if snap else None
    for m in active:
        if prev is not None and m["prev"]!=prev:
            mismatches.append({"expected_prev_final":prev,"actual_prev_final":m["prev"],
                "first_update_id":m["first"],"final_update_id":m["final"],
                "receive_min":m["receive_min"]})
        prev=m["final"]
    first_update=updates[0] if updates else None
    last_update=updates[-1] if updates else None
    first_snap=min(snaps,key=lambda m:m["receive_min"]) if snaps else None
    first_message_is_snapshot=bool(first_snap and first_update and first_snap["receive_min"]<=first_update["receive_min"])
    return {"rows":len(df),"snapshot_rows":int((df.event_type.astype(str).str.lower()=="snapshot").sum()),
        "update_rows":int((df.event_type.astype(str).str.lower()=="update").sum()),
        "snapshot_messages_raw":len(snaps),"update_messages_raw":len(updates),
        "snapshot_messages_unique":len(snaps),"update_messages_unique":len(updates),
        "first_snapshot":first_snap,"latest_snapshot":snap,
        "first_update":first_update,"last_update":last_update,
        "first_message_is_snapshot":first_message_is_snapshot,
        "sequence_mismatches_after_latest_snapshot":len(mismatches),
        "mismatch_examples":mismatches[:20]}

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--input-dir",default="source-artifact");ap.add_argument("--output",default="l2_sequence_audit.json");a=ap.parse_args()
    root=Path(a.input_dir);rp=root/"report.json"
    if not rp.exists():
        found=list(root.rglob("report.json"))
        if len(found)!=1:raise SystemExit(f"expected one report.json, found {len(found)}")
        rp=found[0];root=rp.parent
    src=json.loads(rp.read_text(encoding="utf-8"));results=[]
    for case in src["cases"]:
        fs=[]
        for fr in case["file_reports"]:
            if fr["status"]!="ok":continue
            dt=pd.Timestamp(fr["hour"]);p=root/case["case"]/f"{dt.strftime('%Y-%m-%d_%H')}.parquet.zst"
            if not p.exists():raise SystemExit(f"missing {p}")
            q=audit_file(p);q.update({"hour":fr["hour"],"file_bytes":p.stat().st_size});fs.append(q)
        boundaries=[]
        for i in range(1,len(fs)):
            prev,cur=fs[i-1],fs[i]
            if cur["first_message_is_snapshot"]:status="reanchored_by_snapshot"
            elif prev["last_update"] and cur["first_update"]:
                status="continuous" if cur["first_update"]["prev"]==prev["last_update"]["final"] else "gap"
            else:status="unverifiable"
            boundaries.append({"hour":cur["hour"],"status":status,
                "expected_prev":prev["last_update"]["final"] if prev["last_update"] else None,
                "actual_prev":cur["first_update"]["prev"] if cur["first_update"] else None})
        sh=[f["hour"] for f in fs if f["snapshot_messages_unique"]]
        results.append({"case":case["case"],"symbol":case["symbol"],"anchor":case["anchor"],
            "files_checked":len(fs),"snapshot_hours":sh,"snapshot_hours_count":len(sh),
            "first_snapshot_hour":sh[0] if sh else None,"last_snapshot_hour":sh[-1] if sh else None,
            "sequence_mismatches_after_latest_snapshot":sum(f["sequence_mismatches_after_latest_snapshot"] for f in fs),
            "hour_boundary_gaps":sum(x["status"]=="gap" for x in boundaries),
            "reanchored_hours":sum(x["status"]=="reanchored_by_snapshot" for x in boundaries),
            "files":fs,"hour_boundaries":boundaries})
    out={"source_artifact_run_id":47705506120,
        "audit_method":"deduplicate price-level rows by (first_update_id, final_update_id, prev_final_update_id); latest snapshot reanchors; validate Binance pu==previous u",
        "cases":results}
    Path(a.output).write_text(json.dumps(out,indent=2),encoding="utf-8")
    print(json.dumps([{k:v for k,v in c.items() if k not in ("files","hour_boundaries")} for c in results],indent=2))
if __name__=="__main__":main()
