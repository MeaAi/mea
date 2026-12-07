#!/usr/bin/env python3
"""Read only Parquet magic/trailer/footer via HTTP byte ranges; never fetch column data."""
import io, json, struct, urllib.parse, urllib.request, urllib.error, time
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

def get_range(url, start, end):
    req = urllib.request.Request(url, headers={
        "User-Agent": "PUMP-L2-parquet-footer-audit/1.0",
        "Range": f"bytes={start}-{end}",
    })
    with urllib.request.urlopen(req, timeout=45) as r:
        data = r.read()
        cr = r.headers.get("Content-Range", "")
        if r.status != 206 or not cr:
            raise RuntimeError(f"range_not_honored status={r.status} content_range={cr!r}")
        total = int(cr.rsplit("/", 1)[1])
        expected = end - start + 1
        if len(data) != expected:
            raise RuntimeError(f"range_length_mismatch expected={expected} got={len(data)}")
        return data, total

def footer_metadata(key):
    url = BASE + urllib.parse.urlencode({"file": key})
    magic, size = get_range(url, 0, 3)
    if magic != b"PAR1":
        raise RuntimeError(f"unexpected_parquet_magic {magic!r}")
    trailer, size2 = get_range(url, size - 8, size - 1)
    if size != size2 or trailer[4:] != b"PAR1":
        raise RuntimeError("invalid_parquet_trailer")
    footer_len = struct.unpack("<I", trailer[:4])[0]
    if footer_len <= 0 or footer_len > size - 12:
        raise RuntimeError(f"invalid_footer_length {footer_len}")
    footer_start = size - 8 - footer_len
    footer, size3 = get_range(url, footer_start, size - 9)
    if size3 != size:
        raise RuntimeError("object_size_changed_during_scan")
    # Build a sparse in-memory Parquet envelope: original column chunks are zero-filled
    # and are never requested. PyArrow reads only the footer for read_metadata().
    buf = io.BytesIO()
    buf.seek(size - 1)
    buf.write(b"\\0")
    buf.seek(0)
    buf.write(magic)
    buf.seek(footer_start)
    buf.write(footer)
    buf.seek(size - 8)
    buf.write(trailer)
    buf.seek(0)
    md = pq.read_metadata(buf)
    names = [str(md.schema.column(j).name) for j in range(len(md.schema))]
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
    return {
        "object_bytes": size, "footer_bytes": footer_len,
        "range_bytes_read": 4 + 8 + footer_len,
        "rows": md.num_rows, "row_groups": md.num_row_groups,
        "schema": names, "event_type_stats": stats,
    }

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
            item.update(status="ok", **footer_metadata(key))
            total_range_bytes += item["range_bytes_read"]
        except urllib.error.HTTPError as ex:
            item.update(status=f"http_{ex.code}", error=str(ex))
        except Exception as ex:
            item.update(status="error", error=repr(ex))
        rows.append(item)
        if i % 25 == 0:
            print(f"metadata {i}/{len(keys)} range_bytes={total_range_bytes}", flush=True)
        if i < len(keys): time.sleep(0.2)
    out = {
        "method": "HTTP byte ranges for 4-byte header, 8-byte trailer, and Parquet footer only; column chunks not fetched",
        "scan_hours_before_earliest_window": 24, "symbols": len(symbols),
        "unique_files": len(keys), "metadata_ok": sum(x["status"] == "ok" for x in rows),
        "errors": sum(x["status"] != "ok" for x in rows),
        "total_range_bytes_read": total_range_bytes, "files": rows,
    }
    Path("pump_l2_precheckpoint_24h_footer_metadata.json").write_text(json.dumps(out, indent=2))
    print(json.dumps({k:v for k,v in out.items() if k != "files"}, indent=2))

if __name__ == "__main__":
    main()
