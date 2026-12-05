#!/usr/bin/env python3
"""Final metrics for PUMP-12 delayed chronological shadow observations."""
import argparse,csv,datetime as dt,json,pathlib,statistics
ROOT=pathlib.Path("research/data/pump12")
RULES=["decline15_volume_p95","decline15_recovery_volume"]
START=dt.datetime(2026,12,6,tzinfo=dt.timezone.utc)
END=dt.datetime(2027,6,4,tzinfo=dt.timezone.utc)
def readall(folder):
 rows=[]
 for p in sorted((ROOT/folder).glob("*.csv")):
  with p.open(newline="") as f: rows.extend(csv.DictReader(f))
 return rows
def pct(vals,p):
 if not vals:return None
 a=sorted(vals);x=(len(a)-1)*p;lo=int(x);hi=min(lo+1,len(a)-1)
 return a[lo]+(a[hi]-a[lo])*(x-lo)
def main():
 global ROOT

 ap=argparse.ArgumentParser();ap.add_argument("--root",type=pathlib.Path,default=ROOT);args=ap.parse_args()
 ROOT=args.root
 bars=readall("hourly");alerts=readall("alerts")
 bysym={}
 for r in bars:
  t=dt.datetime.fromisoformat(r["open_time"]);r["t"]=t;r["high"]=float(r["high"]);r["close"]=float(r["close"])
  bysym.setdefault(r["symbol"],[]).append(r)
 alertmap={(s,rule):[] for s in ["FUSDT","ZEREBROUSDT","PORTALUSDT","LPTUSDT"] for rule in RULES}
 for a in alerts:alertmap[(a["symbol"],a["rule"])].append(dt.datetime.fromisoformat(a["signal_time"]))
 metrics=[]
 coverage={}
 for sym in ["FUSDT","ZEREBROUSDT","PORTALUSDT","LPTUSDT"]:
  g=sorted(bysym.get(sym,[]),key=lambda r:r["t"]);lookup={r["t"]:i for i,r in enumerate(g)}
  window_rows=sum(START<=r["t"]<END for r in g);tail_rows=sum(END<=r["t"]<END+dt.timedelta(days=2) for r in g)
  coverage[sym]={"hourly_rows":len(g),"window_hourly_rows":window_rows,"outcome_tail_rows":tail_rows,"unique_hours":len(lookup),"missing_hour_slots":max(0,4320-window_rows)}
  for horizon in (24,48):
   labels=[None]*len(g)
   for i,r in enumerate(g):
    if i+horizon>=len(g):continue
    future=g[i+1:i+horizon+1]
    if len(future)!=horizon:continue
    if any(future[k]["t"]-future[k-1]["t"]!=dt.timedelta(hours=1) for k in range(1,len(future))):continue
    labels[i]=max(x["high"] for x in future)/r["close"]-1>=.20
   for rule in RULES:
    ats=sorted(a for a in alertmap[(sym,rule)] if START<=a<END)
    episodes=[];active=None;prev=None
    for i,l in enumerate(labels):
     t=g[i]["t"]
     if t<START or t>=END:
      if active is not None:episodes.append(active);active=None
      prev=None;continue
     contiguous=prev is not None and t-prev==dt.timedelta(hours=1)
     if l is True and (active is None or not contiguous):
      if active is not None:episodes.append(active)
      active=t
     elif l is not True and active is not None:
      episodes.append(active);active=None
     prev=t if l is not None else None
    if active is not None:episodes.append(active)
    used=set();leads=[]
    for onset in episodes:
     cand=[(j,a) for j,a in enumerate(ats) if j not in used and dt.timedelta(0)<onset-a<=dt.timedelta(hours=48)]
     if cand:
      j,a=max(cand,key=lambda z:z[1]);used.add(j);leads.append((onset-a).total_seconds()/3600)
    valid=sum(x is not None and START<=g[i]["t"]<END for i,x in enumerate(labels));coin_days=valid/24
    hits=len(leads);unmatched=len(ats)-hits
    metrics.append({"symbol":sym,"horizon_hours":horizon,"rule":rule,"alerts":len(ats),
      "episodes":len(episodes),"episodes_hit":hits,"episode_recall":hits/len(episodes) if episodes else None,
      "matched_alert_precision":hits/len(ats) if ats else None,"unmatched_alerts":unmatched,
      "unmatched_per_coin_day":unmatched/coin_days if coin_days else None,
      "lead_median_hours":statistics.median(leads) if leads else None,
      "lead_p25_hours":pct(leads,.25),"lead_p75_hours":pct(leads,.75),"lead_hours":leads,
      "eligible_coin_days":coin_days,"valid_label_hours":valid})
 aggregate=[]
 for horizon in (24,48):
  for rule in RULES:
   m=[x for x in metrics if x["horizon_hours"]==horizon and x["rule"]==rule]
   alerts_n=sum(x["alerts"] for x in m);eps=sum(x["episodes"] for x in m);hits=sum(x["episodes_hit"] for x in m)
   unmatched=sum(x["unmatched_alerts"] for x in m);days=sum(x["eligible_coin_days"] for x in m)
   leads=[]
   # Weighted summary from per-symbol median/IQR is deliberately not pooled; per-symbol rows remain primary.
   aggregate.append({"horizon_hours":horizon,"rule":rule,"alerts":alerts_n,"episodes":eps,"episodes_hit":hits,
    "episode_recall":hits/eps if eps else None,"matched_alert_precision":hits/alerts_n if alerts_n else None,
    "unmatched_alerts":unmatched,"unmatched_per_coin_day":unmatched/days if days else None,
    "eligible_coin_days":days,"lead_median_hours":statistics.median([v for x in m for v in x["lead_hours"]]) if any(x["lead_hours"] for x in m) else None,"lead_p25_hours":pct([v for x in m for v in x["lead_hours"]],.25),"lead_p75_hours":pct([v for x in m for v in x["lead_hours"]],.75),"decision":"INCONCLUSIVE" if eps<20 else "DESCRIPTIVE_ONLY"})
 out={"window_start_utc":START.isoformat(),"window_end_exclusive_utc":END.isoformat(),
  "generated_utc":dt.datetime.now(dt.timezone.utc).isoformat(),"coverage":coverage,
  "total_hourly_rows":len(bars),"metrics_by_symbol":metrics,"aggregate":aggregate,
  "interpretation":"Delayed chronological shadow, not live alerting or trade PnL. Future highs label outcomes only. Per-symbol rows should be reviewed alongside aggregate values."}
 ROOT.mkdir(parents=True,exist_ok=True);(ROOT/"final_evaluation.json").write_text(json.dumps(out,indent=2)+"\n")
 md=["# PUMP-12 final shadow evaluation","",f"Window: {START.isoformat()} to {END.isoformat()} (exclusive)","","## Aggregate"]
 md.append("| Horizon | Rule | Alerts | Episodes | Hit | Recall | Precision | Unmatched/coin-day | Decision |")
 md.append("|---:|---|---:|---:|---:|---:|---:|---:|---|")
 for x in aggregate:md.append(f"| {x['horizon_hours']}h | {x['rule']} | {x['alerts']} | {x['episodes']} | {x['episodes_hit']} | {x['episode_recall'] if x['episode_recall'] is not None else 'NA'} | {x['matched_alert_precision'] if x['matched_alert_precision'] is not None else 'NA'} | {x['unmatched_per_coin_day'] if x['unmatched_per_coin_day'] is not None else 'NA'} | {x['decision']} |")
 md+=["","## Per-symbol metrics","",json.dumps(metrics,indent=2),"","## Coverage","",json.dumps(coverage,indent=2),"",out["interpretation"]]
 (ROOT/"final_evaluation.md").write_text("\n".join(md)+"\n")
 print(json.dumps({"aggregate":aggregate,"coverage":coverage},indent=2))
if __name__=="__main__":main()
