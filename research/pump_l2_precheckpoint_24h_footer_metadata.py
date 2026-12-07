#!/usr/bin/env python3
"""Inspect Parquet footer metadata for pre-window L2 checkpoint evidence using HTTP byte ranges only."""
import json, urllib.parse, urllib.request, urllib.error, time, io
from datetime import datetime, timezone, timedelta
from pathlib import Path
import pyarrow.parquet as pq

MANIFEST = json.loads(Path("research/PUMP32_SAMPLE_MANIFEST_2026-12-06.json").read_text())
BASE = "https://api.cryptohftdata.com/download?"
SOURCE = datetime(2025, 6, 28, tzinfo=timezone.utc)

def dt(ms): return datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
def hour_key(sym, t):
    t = t.replace(minute=0, second=0, microsecond=0)
    return (sym, t.strftime("%Y-%m-%d"), t.hour)

class HttpRangeFile:
    def __init__(self, key):
        self.url = BASE + urllib.parse.urlencode({"file": key})
        self.pos = 0
        self.size = None
        self.bytes_read = 0
    def _range(self, start, end):
        req = urllib.request.Request(self.url, headers={
            "User-Agent": "PUMP-L2-parquet-footer-audit/1.0",
            "Range": f"bytes={start}-{end}",
        })
        with urllib.request.urlopen(req, timeout=45) as r:
            data = r.read()
            self.bytes_read += len(data)
            cr = r.headers.get("Content-Range", "")
            if r.status != 206 or not cr:
                raise RuntimeError(f"range_not_honored status={r.status} content_range={cr!r}")
            total = int(cr.rsplit("/", 1)[1])
            if self.size is not None and total != self.size:
                raise RuntimeError("object_size_changed_during_scan")
            self.size = total
            return data
    def _discover_size(self):
        if self.size is None:
            self._range(0, 0)
    def read(self, n=-1):
        if n is None or n < 0:
            raise RuntimeError("unbounded_read_blocked_to_prevent_full_download")
        if n == 0:
            return b""
        self._discover_size()
        if self.pos >= self.size:
            return b""
        data = self._range(self.pos, min(self.pos + n - 1, self.size - 1))
        self.pos += len(data)
        return data
    def seek(self, offset, whence=0):
        if whence == 0: new = offset
        elif whence == 1: new = self.pos + offset
        elif whence == 2:
            self._discover_size()
            new = self.size + offset
        else: raise ValueError("invalid whence")
        if new < 0: raise ValueError("negative seek")
        self.pos = new
        return new
    def tell(self): return self.pos
    def readable(self): return True
    def seekable(self): return True
    def close(self): pass

def main():
    symbols = {}
    for e in MANIFEST["events"]:
        anchors = [e["event_ts"], *e["controls"]]
        if any(dt(x) - timedelta(hours=54) < SOURCE for x in anchors):
            continue
        symbols[e["symbol"]] = min(dt(x) - timedelta(hours=54) for x in anchors)
    keys = set()
    for sym, earliest in symbols.items():
        for n in range(24, 0, -1):
            keys.add(hour_key(sym, earliest - timedelta(hours=n)))
    rows, total_range_bytes = [], 0
    for i, (sym, day, hour) in enumerate(sorted(keys), 1):
        key = f"binance_futures/{day}/{hour:02d}/{sym}_orderbook.parquet"
        item = {"symbol": sym, "date": day, "hour": hour, "key": key}
        try:
            f = HttpRangeFile(key)
            pf = pq.ParquetFile(f)
            md = pf.metadata
            names = [str(pf.schema.column(j).name) for j in range(len(pf.schema))]
            event_idx = next((j for j, name in enumerate(names) if name == "event_type"), None)
            stats = []
            if event_idx is not None:
                for rg_i in range(md.num_row_groups):
                    col = md.row_group(rg_i).column(event_idx)
                    st = col.statistics
                    stats.append({
                        "row_group": rg_i, "rows": md.row_group(rg_i).num_rows,
                        "min": str(st.min) if st and st.has_min_max else None,
                        "max": str(st.max) if st and st.has_min_max else None,
                        "null_count": st.null_count if st and st.has_null_count else None,
                    })
            item.update(status="ok", object_bytes=f.size, footer_range_bytes=f.bytes_read,
                        rows=md.num_rows, row_groups=md.num_row_groups,
                        schema=names, event_type_stats=stats)
            total_range_bytes += f.bytes_read
        except urllib.error.HTTPError as ex:
            item.update(status=f"http_{ex.code}", error=str(ex))
        except Exception as ex:
            item.update(status="error", error=repr(ex))
        rows.append(item)
        if i % 25 == 0:
            print(f"metadata {i}/{len(keys)} range_bytes={total_range_bytes}", flush=True)
        if i < len(keys): time.sleep(0.2)
    out = {
        "method": "Parquet footer metadata via HTTP Range requests; unbounded/full-object reads blocked",
        "scan_hours_before_earliest_window": 24, "symbols": len(symbols),
        "unique_files": len(keys), "metadata_ok": sum(x["status"] == "ok" for x in rows),
        "errors": sum(x["status"] != "ok" for x in rows),
        "total_range_bytes_read": total_range_bytes, "files": rows,
    }
    Path("pump_l2_precheckpoint_24h_footer_metadata.json").write_text(json.dumps(out, indent=2))
    print(json.dumps({k:v for k,v in out.items() if k != "files"}, indent=2))

if __name__ == "__main__":
    main()
