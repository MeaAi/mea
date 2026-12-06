#!/usr/bin/env python3
"""Download only the exact archives listed by successful PUMP53 HEAD preflight."""
import argparse, hashlib, json, urllib.request, zipfile
from pathlib import Path

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--manifest",default="pump53_preflight.json")
    ap.add_argument("--out",default="pump53_data")
    a=ap.parse_args()
    meta=json.loads(Path(a.manifest).read_text())
    if meta.get("missing_or_unmeasured_required"): raise SystemExit("Preflight contains missing/unmeasured archives; refusing download")
    root=Path(a.out); root.mkdir(parents=True,exist_ok=True)
    records=[]; total=0
    for item in meta["files"]:
        rel=Path(item["key"])
        dest=root/rel
        dest.parent.mkdir(parents=True,exist_ok=True)
        req=urllib.request.Request(item["url"],headers={"User-Agent":"PUMP53-exact-validation/1.0"})
        h=hashlib.sha256(); n=0
        with urllib.request.urlopen(req,timeout=60) as response, dest.open("wb") as f:
            while True:
                block=response.read(1024*1024)
                if not block: break
                f.write(block); h.update(block); n+=len(block)
        if item["bytes"] and n!=item["bytes"]:
            raise SystemExit(f"Content-Length mismatch for {item['key']}: HEAD={item['bytes']} GET={n}")
        with zipfile.ZipFile(dest) as z:
            bad=z.testzip()
            if bad: raise SystemExit(f"Corrupt ZIP {item['key']}: {bad}")
            extract=root/"extracted"/rel.parent
            extract.mkdir(parents=True,exist_ok=True)
            z.extractall(extract)
        records.append({"key":item["key"],"bytes":n,"sha256":h.hexdigest()})
        total+=n
        print(f"DOWNLOADED {item['key']} {n} bytes")
    report={"archive_count":len(records),"downloaded_bytes":total,"files":records}
    (root/"download_manifest.json").write_text(json.dumps(report,indent=2))
    print(json.dumps({k:v for k,v in report.items() if k!="files"},indent=2))
if __name__=="__main__": main()
