# Run-14 tuple-unpack fix validation trigger
#!/usr/bin/env python3
import io,json,heapq,statistics,bisect,os
from pathlib import Path
from datetime import datetime
from collections import defaultdict
import pandas as pd
import zstandard as zstd

SRC=Path("source-artifact"); RAW=SRC/"pump_l2_frozen_sample_raw"
dl=json.loads((SRC/"pump_l2_frozen_sample_download_report.json").read_text())
manifest=json.loads(Path("research/PUMP32_SAMPLE_MANIFEST_2026-12-06.json").read_text())
D=zstd.ZstdDecompressor()

def to_ms(s):
    return int(datetime.fromisoformat(s.replace("Z","+00:00")).timestamp()*1000)

def load_file(path):
    try:
        df=pd.read_parquet(io.BytesIO(D.decompress(path.read_bytes())))
    except Exception as e:
        return None, {"status":"READ_FAIL","error":repr(e)}
    need=["event_type","event_time","first_update_id","final_update_id","prev_final_update_id","last_update_id","side","price","quantity"]
    if any(c not in df for c in need):
        return None, {"status":"SCHEMA_FAIL"}
    for c in ["event_time","transaction_time","received_time","first_update_id","final_update_id","prev_final_update_id","last_update_id","price","quantity"]:
        if c in df: df[c]=pd.to_numeric(df[c],errors="coerce")
    return df, {"status":"LOADED","rows":len(df)}

def snapshot_book(rows):
    book={"bid":{},"ask":{}}
    for r in rows.itertuples(index=False):
        side=str(r.side).lower(); p=float(r.price); q=float(r.quantity)
        if side in book and p>0 and q>0: book[side][p]=q
    return book

def replay_symbol(sym, paths):
    book=None; anchored=False; need_reanchor=True; anchor_id=None; anchor_type=None; warmup_until=0
    prev_u=None; prev_mid=None; segment=0; active={}; signals=[]; mids=[]
    file_diag=[]; total_msgs=0; total_snapshots=0; pu_breaks=0
    for path in paths:
        df,meta=load_file(path)
        if df is None:
            file_diag.append({"file":str(path),"status":meta["status"]}); need_reanchor=True; anchored=False; prev_mid=None; continue
        sn=df[df.event_type.astype(str)=="snapshot"].copy()
        up=df[df.event_type.astype(str)=="update"].copy()
        # Distinct parent updates retain every price-level row.
        # Group parent updates, then replay in deterministic exchange-time order.
        up=up.copy(); up["_row_order"]=up.index
        groups=[]
        for key,g in up.groupby(["first_update_id","final_update_id","prev_final_update_id"],sort=False):
            # Parent updates are ordered by exchange event/transaction/receive
            # timestamps, not parquet row position. Provider probe showed row-order
            # replay creates artificial PU breaks in this frozen sample.
            et=int(g.event_time.iloc[0])
            tx=g.transaction_time.iloc[0] if "transaction_time" in g else et
            rx=g.received_time.iloc[0] if "received_time" in g else tx
            tt=int(tx) if pd.notna(tx) else et
            rt=int(rx) if pd.notna(rx) else tt
            groups.append((et,tt,rt,0,"update",tuple(map(int,key)),int(g["_row_order"].min()),g))
        # Snapshot halves are grouped by event_time + last_update_id. On a tie,
        # process snapshot before updates, then use deterministic update IDs.
        if not sn.empty:
            sn=sn.copy(); sn["_row_order"]=sn.index
            for sid,g in sn.groupby(["event_time","last_update_id"],sort=False):
                et=int(sid[0])
                tx=g.transaction_time.iloc[0] if "transaction_time" in g else et
                rx=g.received_time.iloc[0] if "received_time" in g else tx
                tt=int(tx) if pd.notna(tx) else et
                rt=int(rx) if pd.notna(rx) else tt
                groups.append((et,tt,rt,0,"snapshot",(int(sid[1]),),int(g["_row_order"].min()),g))
        groups.sort(key=lambda x:(x[0],x[1],x[2],0 if x[4]=="snapshot" else 1,x[5],x[6]))
        file_start_msgs=total_msgs; file_breaks=0; file_anchors=0
        for t,tt,rt,_,typ,key,_,g in groups:
            if typ=="snapshot":
                total_snapshots+=1
                # Any genuine snapshot replaces an update-only reconstructed book.
                book=snapshot_book(g); anchor_id=int(key[0]); anchor_type="snapshot"
                prev_u=None; prev_mid=None
                bids=book["bid"]; asks=book["ask"]; ask_prices=sorted(asks); bh=[-p for p in bids]; ah=list(asks); heapq.heapify(bh); heapq.heapify(ah)
                anchored=True; need_reanchor=False; warmup_until=t; segment+=1; active.clear()
                file_anchors+=1
                continue
            U,u,pu=map(int,key)
            # Some hourly Binance files contain only updates. Reconstruct the touched
            # levels from an empty book, then discard a conservative 10-minute warm-up.
            if not anchored or need_reanchor:
                book={"bid":{},"ask":{}}
                bids=book["bid"]; asks=book["ask"]; ask_prices=[]; bh=[]; ah=[]
                anchor_id=None; anchor_type="empty"
                prev_u=None; prev_mid=None; anchored=True; need_reanchor=False
                warmup_until=t+600000; segment+=1; active.clear()
            if anchor_type=="snapshot" and prev_u is None:
                if not (U<=anchor_id<=u): continue
            elif prev_u is not None and pu!=prev_u:
                pu_breaks+=1; file_breaks+=1
                need_reanchor=True; anchored=False; book=None; prev_u=None; active.clear()
                continue
            # Apply every level row in the parent update.
            bids=book["bid"]; asks=book["ask"]
            for r in g.itertuples(index=False):
                side=str(r.side).lower()
                if side not in book: continue
                p=float(r.price); q=float(r.quantity)
                if p<=0: continue
                existed=p in book[side]
                if q<=0:
                    book[side].pop(p,None)
                    if side=="ask" and existed:
                        j=bisect.bisect_left(ask_prices,p)
                        if j<len(ask_prices) and ask_prices[j]==p: ask_prices.pop(j)
                else:
                    if not existed:
                        if side=="bid": heapq.heappush(bh,-p)
                        else: heapq.heappush(ah,p); bisect.insort(ask_prices,p)
                    book[side][p]=q
            prev_u=u; total_msgs+=1
            while bh and -bh[0] not in bids: heapq.heappop(bh)
            while ah and ah[0] not in asks: heapq.heappop(ah)
            if not bh or not ah: continue
            bb=-bh[0]; ba=ah[0]
            if ba<=bb: continue
            mid=(bb+ba)/2; mids.append((t,mid,segment))
            if t < warmup_until:
                prev_mid=mid
                continue
            top=heapq.nsmallest(20,asks)
            vals=[p*asks[p] for p in top if asks.get(p,0)>0]
            if not vals: continue
            threshold=max(10000,4*statistics.median(vals))
            lo=bisect.bisect_left(ask_prices,mid*1.0015); hi=bisect.bisect_right(ask_prices,mid*1.008)
            for p in ask_prices[lo:hi]:
                q=asks.get(p,0)
                if p*q>=threshold and p not in active:
                    active[p]={"q0":q,"seen":t,"pull_t":None,"pull_u":None}; 
            for p,st in list(active.items()):
                if t-st["seen"]>180000: active.pop(p,None); continue
                q=asks.get(p,0)
                if q<=.3*st["q0"]:
                    if st["pull_t"] is None: st["pull_t"]=t; st["pull_u"]=u
                else:
                    st["pull_t"]=None; st["pull_u"]=None
                if st["pull_t"] is not None and q<=.3*st["q0"] and prev_mid is not None and prev_mid<p<=mid and u>st["pull_u"]:
                    signals.append({"symbol":sym,"time_ms":t,"wall_price":p,"mid":mid,
                                    "pull_pct":100*(1-q/st["q0"]),"wall_age_sec":(t-st["seen"])/1000,
                                    "pull_to_cross_sec":(t-st["pull_t"])/1000,"segment":segment})
                    active.pop(p,None)
            prev_mid=mid
        file_diag.append({"file":str(path),"status":"OK","rows":len(df),"snapshot_messages":len(sn.groupby(["event_time","last_update_id"])) if not sn.empty else 0,
                          "update_messages":sum(1 for x in groups if x[1]=="update"),"replayed_messages":total_msgs-file_start_msgs,
                          "anchors_started":file_anchors,"pu_breaks":file_breaks,"book_carried_in":not need_reanchor and file_start_msgs>0})
    return {"signals":signals,"mids":mids,"diagnostics":file_diag,
            "summary":{"update_messages_replayed":total_msgs,"snapshot_messages_seen":total_snapshots,"pu_breaks":pu_breaks,
                       "segments_anchored":segment}}

def main():
    by_symbol=defaultdict(set)
    for w in dl.get("anchor_windows",[]):
        for f in w.get("files",[]): by_symbol[w["symbol"]].add(RAW/f)
    selected={x.strip().upper() for x in os.environ.get("PUMP_SYMBOLS","").split(",") if x.strip()}
    if selected:
        by_symbol=defaultdict(set,{k:v for k,v in by_symbol.items() if k.upper() in selected})
    if not by_symbol:
        raise SystemExit("No symbols selected; check PUMP_SYMBOLS")
    all_signals={}; all_mids={}; all_diag=[]; summaries={}
    for sym,paths in sorted(by_symbol.items()):
        ordered=sorted(paths,key=lambda p:p.name)
        result=replay_symbol(sym,ordered)
        all_signals[sym]=result["signals"]; all_mids[sym]=result["mids"]
        all_diag.extend(result["diagnostics"]); summaries[sym]=result["summary"]
        print(f"{sym}: files={len(ordered)} updates={result['summary']['update_messages_replayed']} anchors={result['summary']['segments_anchored']} pu_breaks={result['summary']['pu_breaks']} signals={len(result['signals'])}",flush=True)
    segment_ranges={}
    segment_diagnostics={}
    for sym,mm in all_mids.items():
        ranges={}
        for t,p,seg in mm:
            if seg not in ranges: ranges[seg]=[t,t,1]
            else: ranges[seg][0]=min(ranges[seg][0],t); ranges[seg][1]=max(ranges[seg][1],t); ranges[seg][2]+=1
        segment_ranges[sym]=ranges
        durations=sorted(max(0,(v[1]-v[0])/60000) for v in ranges.values())
        segment_diagnostics[sym]={"segments_with_mid":len(ranges),
            "segments_ge_60m":sum(x>=60 for x in durations),
            "segments_ge_30m":sum(x>=30 for x in durations),
            "duration_min":min(durations) if durations else None,
            "duration_median":statistics.median(durations) if durations else None,
            "duration_p90":durations[min(len(durations)-1,int(.9*(len(durations)-1)))] if durations else None,
            "duration_max":max(durations) if durations else None,
            "mid_observations":len(mm)}
    windows=[]
    for w in dl.get("anchor_windows",[]):
        sym=w["symbol"]; a=to_ms(w["window_start"]); b=to_ms(w["window_end"])
        covered=next((seg for seg,(lo,hi,_) in segment_ranges.get(sym,{}).items() if lo<=a and hi>=b),None)
        ss=[x for x in all_signals.get(sym,[]) if covered is not None and x["segment"]==covered and a<=x["time_ms"]<=b]
        windows.append({"symbol":sym,"kind":w["kind"],"signal_count":len(ss),"signal_times":[x["time_ms"] for x in ss],
                        "window_start":w["window_start"],"window_end":w["window_end"],
                        "coverage_status":"FULL" if covered is not None else "PARTIAL_OR_GAP","coverage_segment":covered})
    sigout=[]
    outcome_coverage_diag={"same_segment_full_60m":0,"any_segment_full_60m":0,
                           "signals_with_any_future_mid":0,"signals_total":sum(map(len,all_signals.values()))}
    for sym,ss in all_signals.items():
        mm=sorted(all_mids.get(sym,[]),key=lambda x:x[0])
        mt=[x[0] for x in mm]
        for s in ss:
            end=s["time_ms"]+3600000
            l=bisect.bisect_right(mt,s["time_ms"]); r=bisect.bisect_right(mt,end)
            all_fut=mm[l:r]
            fut=[x for x in all_fut if x[2]==s["segment"]]
            row=dict(s)
            if all_fut: outcome_coverage_diag["signals_with_any_future_mid"]+=1
            any_full=bool(all_fut) and all_fut[-1][0]>=end
            same_full=bool(fut) and fut[-1][0]>=end
            if any_full: outcome_coverage_diag["any_segment_full_60m"]+=1
            if same_full: outcome_coverage_diag["same_segment_full_60m"]+=1
            full_60m=same_full
            if not full_60m: row["outcome"]="INCOMPLETE_60M"
            else:
                tp=next((x[0] for x in fut if x[1]>=s["mid"]*1.20),None)
                sl=next((x[0] for x in fut if x[1]<=s["mid"]*.90),None)
                row["outcome"]="TP20_FIRST" if tp is not None and (sl is None or tp<sl) else ("SL10_FIRST" if sl is not None and (tp is None or sl<tp) else "NEITHER_60M")
                row["mfe60_pct"]=(max(x[1] for x in fut)/s["mid"]-1)*100
                row["mae60_pct"]=(min(x[1] for x in fut)/s["mid"]-1)*100
            sigout.append(row)
    ev_all=[x for x in windows if x["kind"]=="event"]; co_all=[x for x in windows if x["kind"].startswith("control")]
    ev=[x for x in ev_all if x["coverage_status"]=="FULL"]; co=[x for x in co_all if x["coverage_status"]=="FULL"]
    ea=sum(x["signal_count"]>0 for x in ev); ca=sum(x["signal_count"]>0 for x in co)
    outcomes={k:sum(x.get("outcome")==k for x in sigout) for k in ["TP20_FIRST","SL10_FIRST","NEITHER_60M","INCOMPLETE_60M"]}
    evaluated=outcomes["TP20_FIRST"]+outcomes["SL10_FIRST"]+outcomes["NEITHER_60M"]
    report={"source_run":47934618156,"source_artifact":16115436998,
            "manifest_events":len(manifest["events"]),"manifest_controls":sum(len(x["controls"]) for x in manifest["events"]),
            "eligible_events":dl.get("eligible_event_pairs"),"eligible_anchors":dl.get("eligible_anchors"),
            "unique_hour_files":sum(len(v) for v in by_symbol.values()),
            "valid_hour_files":sum(x.get("status")=="OK" for x in all_diag),
            "invalid_or_missing_hour_files":sum(x.get("status")!="OK" for x in all_diag),
            "symbol_replay_summary":summaries,"segment_diagnostics":segment_diagnostics,
            "outcome_coverage_diagnostic_nonvalidated_cross_segment":outcome_coverage_diag,
            "event_windows_total":len(ev_all),"event_windows_covered":len(ev),"events_with_signal":ea,
            "event_capture":ea/len(ev) if ev else None,"control_windows":len(co),"controls_with_signal":ca,
            "control_windows_total":len(co_all),"control_windows_covered":len(co),"control_false_alarm":ca/len(co) if co else None,"window_precision":ea/(ea+ca) if ea+ca else None,
            "signals":len(sigout),"outcomes_60m":outcomes,"outcome_sample_n":evaluated,"tp20_first_rate":outcomes["TP20_FIRST"]/evaluated if evaluated else None,
            "windows_detail":windows,"signals_detail":sigout,"hour_diagnostics":all_diag}
    out=os.environ.get("PUMP_REPORT_PATH","pump_l2_pump32_strict_report.json")
    Path(out).write_text(json.dumps(report,indent=2))
    print(json.dumps({k:v for k,v in report.items() if k not in ["windows_detail","signals_detail","hour_diagnostics"]},indent=2))
if __name__=="__main__": main()

# Run 14 fix validation trigger: report range tuples contain start, end, and observation count.
