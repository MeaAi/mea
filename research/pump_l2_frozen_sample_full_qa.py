#!/usr/bin/env python3
"""QA the downloaded frozen PUMP32 L2 windows without exporting raw data."""
import json,sys
from pathlib import Path
sys.path.insert(0,"research")
from pump_l2_sequence_audit import audit_file

root=Path("source-data")
reports=list(root.rglob("pump_l2_frozen_sample_download_report.json"))
if len(reports)!=1: raise SystemExit(f"expected one download report, found {len(reports)}")
rp=reports[0]; base=rp.parent; src=json.loads(rp.read_text())
filemap={}
for fr in src["file_results"]:
 if fr["status"]=="ok":
  p=base/fr["path"]
  if not p.exists(): raise SystemExit(f"missing downloaded file: {p}")
  filemap[(fr["symbol"],fr["date"],int(fr["hour"]))]=p
if len(filemap)!=1353 or src["downloaded_files"]!=1353 or src["error_files"]!=0:
 raise SystemExit(f"download completeness mismatch: {len(filemap)} files")
summary=[]; all_windows=[]
for w in src["anchor_windows"]:
 fs=[]
 for rel in w["files"]:
  # rel = SYMBOL/YYYY-MM-DD_HH.parquet.zst
  sym,fn=rel.split("/",1); date,h=fn.split("_"); hour=int(h.split(".")[0])
  p=filemap.get((sym,date,hour))
  if p is None: raise SystemExit(f"window file absent from map: {rel}")
  a=audit_file(p); a["path"]=rel; fs.append(a)
 boundaries=[]
 for i in range(1,len(fs)):
  prev,cur=fs[i-1],fs[i]
  if cur["first_message_is_snapshot"]: status="reanchored_by_snapshot"
  elif prev["last_update"] and cur["first_update"]:
   status="continuous" if cur["first_update"]["prev"]==prev["last_update"]["final"] else "gap"
  else: status="unverifiable"
  boundaries.append(status)
 mismatch=sum(x["sequence_mismatches_after_latest_snapshot"] for x in fs)
 snap_first=fs[0]["snapshot_messages_unique"]>0
 gaps=sum(x=="gap" for x in boundaries)
 unverify=sum(x=="unverifiable" for x in boundaries)
 # Strict replay-valid window: checkpoint in first hourly object, no internal pu mismatch,
 # and every hour boundary either chains or is independently re-snapshotted.
 valid=snap_first and mismatch==0 and gaps==0 and unverify==0
 item={"symbol":w["symbol"],"kind":w["kind"],"anchor":w["anchor"],
       "decision_time":w["decision_time"],"files":len(fs),"snapshot_in_first_hour":snap_first,
       "snapshot_hours":sum(x["snapshot_messages_unique"]>0 for x in fs),
       "sequence_mismatches":mismatch,"hour_boundary_gaps":gaps,
       "unverifiable_boundaries":unverify,"reanchored_boundaries":sum(x=="reanchored_by_snapshot" for x in boundaries),
       "strict_replay_valid":valid}
 all_windows.append(item)
# Event/control pair and overall counts
summary={"source_run_id":47934618156,"source_artifact_bytes":1043586494,
 "unique_files":len(filemap),"downloaded_files":src["downloaded_files"],
 "error_files":src["error_files"],"anchors":len(all_windows),
 "strict_replay_valid_windows":sum(x["strict_replay_valid"] for x in all_windows),
 "invalid_windows":sum(not x["strict_replay_valid"] for x in all_windows),
 "sequence_mismatch_windows":sum(x["sequence_mismatches"]>0 for x in all_windows),
 "boundary_gap_windows":sum(x["hour_boundary_gaps"]>0 for x in all_windows),
 "window_results":all_windows}
Path("pump_l2_frozen_sample_qa.json").write_text(json.dumps(summary,indent=2))
print(json.dumps({k:v for k,v in summary.items() if k!="window_results"},indent=2))
