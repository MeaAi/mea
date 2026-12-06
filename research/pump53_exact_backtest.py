#!/usr/bin/env python3
"""PUMP53 exact, frozen-anchor comparison. No threshold fitting."""
import argparse,csv,json,math
from pathlib import Path
from datetime import datetime,timezone

MIN=60_000; DAY=86_400_000
def read_rows(root,symbol,tf):
    rows={}
    for p in (Path(root)/"extracted"/tf/symbol).glob("*.csv"):
        with p.open(newline="") as f:
            for r in csv.reader(f):
                if len(r)<7: continue
                try:
                    t=int(r[0]); row=(t,float(r[1]),float(r[2]),float(r[3]),float(r[4]),int(r[6]))
                except (ValueError,IndexError): continue
                rows[t]=row
    return [rows[k] for k in sorted(rows)]
def ema(vals,span):
    alpha=2/(span+1); out=[]; x=None
    for v in vals:
        x=v if x is None else alpha*v+(1-alpha)*x
        out.append(x)
    return out
def cooldown(rows):
    kept=[]; last={}
    for r in sorted(rows,key=lambda x:(x["symbol"],x["decision_ms"])):
        s=r["symbol"]
        if s not in last or r["decision_ms"]-last[s]>=48*60*MIN:
            kept.append(r); last[s]=r["decision_ms"]
    return kept
def metrics(rows, sigkey):
    sig=[r for r in rows if r[sigkey]]
    kept=cooldown(sig)
    event_total=sum(r["label"]=="event" for r in rows)
    control_total=sum(r["label"]=="control" for r in rows)
    def calc(items):
        event_signals=[r for r in items if r["label"]=="event"]
        control_signals=[r for r in items if r["label"]=="control"]
        hits=sum(bool(r["target"]) for r in event_signals)
        false=len(control_signals)
        return {"event_hits":hits,"event_signals":len(event_signals),"event_total":event_total,
                "recall":hits/event_total if event_total else None,
                "control_false_signals":false,"control_total":control_total,
                "control_fpr":false/control_total if control_total else None,
                "precision":hits/len(items) if items else None,"signals":len(items)}
    return {"raw":calc(sig),"after_48h_symbol_cooldown":calc(kept),
            "cooldown_dropped":len(sig)-len(kept)}
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--data-root",default="pump53_data"); ap.add_argument("--manifest",default="research/PUMP32_SAMPLE_MANIFEST_2026-12-06.json"); ap.add_argument("--output",default="pump53_results.json"); a=ap.parse_args()
    m=json.loads(Path(a.manifest).read_text()); anchors=[]
    for e in m["events"]:
        anchors.append((e["symbol"],e["event_ts"],"event"))
        anchors.extend((e["symbol"],t,"control") for t in e["controls"])
    cache={}; out=[]; invalid=[]
    for symbol,anchor,label in anchors:
        decision=(anchor//DAY)*DAY
        if symbol not in cache: cache[symbol]={"1m":read_rows(a.data_root,symbol,"1m"),"1d":read_rows(a.data_root,symbol,"1d")}
        one=cache[symbol]["1m"]; daily=cache[symbol]["1d"]
        hist=[r for r in one if r[5]<decision]
        fut=[r for r in one if decision<=r[0]<decision+48*60*MIN]
        dh=[r for r in daily if r[5]<decision]
        reason=[]
        if len(hist)<1080 or any(hist[i][0]-hist[i-1][0]!=MIN for i in range(1,len(hist[-1080:]))): reason.append("incomplete_or_gapped_1080m_history")
        if len(fut)!=2880 or any(fut[i][0]-fut[i-1][0]!=MIN for i in range(1,len(fut))): reason.append("incomplete_or_gapped_48h_forward")
        # Minute-based PUMP32 validity is independent of daily EMA history.
        minute_reason=[x for x in reason if x!="insufficient_completed_daily_history_for_ema200"]
        if minute_reason:
            invalid.append({"symbol":symbol,"anchor":anchor,"label":label,"scope":"minute_and_target","reasons":minute_reason})
            continue
        h=hist[-1080:]; closes=[x[4] for x in h]; lows=[x[3] for x in h]
        current=closes[-1]; r12=current/closes[-1-720]-1; r3=current/closes[-1-180]-1
        recovery=current/min(lows)-1
        p32=(r12>=0.0115 and r3<0.5*r12 and recovery>=0.03)
        target=max(x[2] for x in fut)/current>=1.20
        row={"symbol":symbol,"anchor":anchor,"decision_ms":decision,"label":label,"target":target,
             "p32":p32,"p52":False,"and":False,"r12":r12,"r3":r3,"recovery18":recovery,
             "future_max_return":max(x[2] for x in fut)/current-1,
             "daily_valid":len(dh)>=200}
        if len(dh)>=200:
            dc=[x[4] for x in dh]; highs=[x[2] for x in dh]
            e25=ema(dc,25)[-1]; e200=ema(dc,200)[-1]
            # Exclude the just-completed decision-day candle from the prior-20-high window.
            breakout=len(highs)>=21 and dc[-1]>max(highs[-21:-1])
            above25=dc[-1]>e25
            above200=dc[-1]>e200
            row.update({"breakout20":breakout,"above_ema25":above25,"above_ema200":above200,
                        "p52":breakout and above25 and above200,
                        "daily_close":dc[-1],"ema25":e25,"ema200":e200})
            row["and"]=row["p32"] and row["p52"]
        else:
            invalid.append({"symbol":symbol,"anchor":anchor,"label":label,"scope":"daily_only",
                            "reasons":["insufficient_completed_daily_history_for_ema200"]})
        out.append(row)
    result={"protocol":"PUMP53 exact validation v2 — independent method validity and corrected prior-20 breakout","thresholds":{"r12_min":0.0115,"r3_lt_half_r12":True,"recovery18_min":0.03,"daily_close_gt_prior20_high":True,"daily_close_gt_ema25":True,"daily_close_gt_ema200":True,"future_target_48h":0.20},"manifest_anchors":len(anchors),"minute_valid_anchors":len(out),"daily_valid_anchors":sum(r["daily_valid"] for r in out),
            "invalid_anchors":len(invalid),"invalid_details":invalid,
            "metrics":{"PUMP32_all_minute_valid":metrics(out,"p32"),
                       "PUMP52_daily_valid_only":metrics([r for r in out if r["daily_valid"]],"p52"),
                       "AND_common_daily_valid":metrics([r for r in out if r["daily_valid"]],"and"),
                       "PUMP32_common_daily_valid":metrics([r for r in out if r["daily_valid"]],"p32")},
            "rows":out}
    Path(a.output).write_text(json.dumps(result,indent=2))
    print(json.dumps({k:v for k,v in result.items() if k not in ("rows","invalid_details")},indent=2))
if __name__=="__main__": main()
