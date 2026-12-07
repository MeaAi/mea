#!/usr/bin/env python3
"""Message-level CryptoHFTData Binance L2 sequence audit from retained Actions artifact."""
import argparse, io, json
from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq
import zstandard as zstd

def read_parquet_zst(path: Path):
    with path.open("rb") as f:
        raw = zstd.ZstdDecompressor().stream_reader(f).read()
    return pq.read_table(io.BytesIO(raw)).to_pandas()

def messages(df, kind):
    x=df[df["event_type"].astype(str).str.lower()==kind].copy()
    if x.empty: return []
    cols=["received_time","first_update_id","final_update_id","prev_final_update_id"]
    g=x.groupby(cols,dropna=False,sort=False).size().reset_index(name="rows")
    g=g.sort_values(["received_time","first_update_id","final_update_id"],kind="stable")
    out=[]
    for r in g.to_dict("records"):
        out.append({"type":kind,"received_time":int(r["received_time"]),
            "first":None if pd.isna(r["first_update_id"]) else int(r["first_update_id"]),
            "final":None if pd.isna(r["final_update_id"]) else int(r["final_update_id"]),
            "prev":None if pd.isna(r["prev_final_update_id"]) else int(r["prev_final_update_id"]),
            "rows":int(r["rows"])})
    return out

def audit_file(path):
    df=read_parquet_zst(path)
    snap=messages(df,"snapshot"); upd=messages(df,"update")
    stream=sorted(snap+upd,key=lambda m:(m["received_time"],0 if m["type"]=="snapshot" else 1,
                                          m["first"] or -1,m["final"] or -1))
    mismatches=[]; prev_final=None; anchored=False
    for m in stream:
        if m["type"]=="snapshot":
            # Snapshot is a checkpoint: it replaces the prior state.
            prev_final=m["final"]; anchored=prev_final is not None
            continue
        if anchored and m["prev"]!=prev_final:
            mismatches.append({"received_time":m["received_time"],
                "expected_prev_final":prev_final,"actual_prev_final":m["prev"],
                "first_update_id":m["first"],"final_update_id":m["final"]})
        prev_final=m["final"]
        if prev_final is not None: anchored=True
    first=stream[0] if stream else None
    last_update=upd[-1] if upd else None
    return {"rows":len(df),
        "snapshot_rows":int((df["event_type"].astype(str).str.lower()=="snapshot").sum()),
        "update_rows":int((df["event_type"].astype(str).str.lower()=="update").sum()),
        "snapshot_messages":len(snap),"update_messages":len(upd),
        "first_message":first,"first_snapshot":snap[0] if snap else None,
        "last_snapshot":snap[-1] if snap else None,
        "first_update":upd[0] if upd else None,"last_update":last_update,
        "within_file_sequence_mismatches":len(mismatches),
        "mismatch_examples":mismatches[:20]}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input-dir",default="source-artifact")
    ap.add_argument("--output",default="l2_sequence_audit.json")
    args=ap.parse_args()
    root=Path(args.input_dir); rp=root/"report.json"
    if not rp.exists():
        found=list(root.rglob("report.json"))
        if len(found)!=1: raise SystemExit(f"expected exactly one report.json, found {len(found)}")
        rp=found[0]; root=rp.parent
    source=json.loads(rp.read_text(encoding="utf-8")); results=[]
    for case in source["cases"]:
        files=[]
        for fr in case["file_reports"]:
            if fr["status"]!="ok": continue
            dt=pd.Timestamp(fr["hour"]); p=root/case["case"]/f"{dt.strftime('%Y-%m-%d_%H')}.parquet.zst"
            if not p.exists(): raise SystemExit(f"missing artifact file: {p}")
            qa=audit_file(p); qa.update({"hour":fr["hour"],"file_bytes":p.stat().st_size}); files.append(qa)
        cross=[]
        for i in range(1,len(files)):
            prev,cur=files[i-1],files[i]; first=cur["first_message"]
            if first and first["type"]=="snapshot":
                status="reanchored_by_snapshot"
            elif prev["last_update"] and cur["first_update"]:
                status="continuous" if cur["first_update"]["prev"]==prev["last_update"]["final"] else "gap"
            else: status="unverifiable"
            cross.append({"hour":cur["hour"],"status":status,
                "expected_prev":prev["last_update"]["final"] if prev["last_update"] else None,
                "actual_prev":cur["first_update"]["prev"] if cur["first_update"] else None})
        sh=[f["hour"] for f in files if f["snapshot_messages"]]
        results.append({"case":case["case"],"symbol":case["symbol"],"anchor":case["anchor"],
            "files_checked":len(files),"snapshot_hours":sh,"snapshot_hours_count":len(sh),
            "first_snapshot_hour":sh[0] if sh else None,"last_snapshot_hour":sh[-1] if sh else None,
            "within_file_sequence_mismatches":sum(f["within_file_sequence_mismatches"] for f in files),
            "hour_boundary_gaps":sum(x["status"]=="gap" for x in cross),
            "reanchored_hours":sum(x["status"]=="reanchored_by_snapshot" for x in cross),
            "files":files,"hour_boundaries":cross})
    out={"source_artifact_run_id":47705506120,
        "audit_method":"message identity groups by received_time + first/final/prev update IDs; snapshot resets sequence state; updates checked after checkpoint",
        "cases":results}
    Path(args.output).write_text(json.dumps(out,indent=2),encoding="utf-8")
    print(json.dumps([{k:v for k,v in c.items() if k not in ("files","hour_boundaries")} for c in results],indent=2))
if __name__=="__main__": main()
