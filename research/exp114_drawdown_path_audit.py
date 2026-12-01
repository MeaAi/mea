#!/usr/bin/env python3
"""EXP-114: measurement-only drawdown timestamp/path audit for matched legacy fixed-13 replays."""
from __future__ import annotations
import concurrent.futures as cf
import datetime as dt
import json, math, statistics, time
from pathlib import Path
import exp109_peak_simulator as sim

SYMBOLS = ["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
PERIODS = {
 "two_year": (dt.datetime(2024,12,1,tzinfo=dt.timezone.utc),dt.datetime(2026,11,1,tzinfo=dt.timezone.utc)),
 "four_year": (dt.datetime(2022,11,1,tzinfo=dt.timezone.utc),dt.datetime(2026,11,1,tzinfo=dt.timezone.utc)),
}
POLICY={"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}
ROOT=Path("research-output/exp114-cache")
OUT=Path("research-results/exp114_drawdown_path_audit.json")

def coverage(funding, marks, start, end):
 first,last=int(start.timestamp()*1000),int(end.timestamp()*1000)
 expected=(last-first)//3_600_000
 mark_count=sum(first<=t<last for t in marks)
 mark_ratio=mark_count/expected
 ft=sorted(t for t in funding if first<=t<last)
 diffs=[b-a for a,b in zip(ft,ft[1:]) if b>a]
 if not diffs:return {"passed":False,"mark_coverage_pct":round(mark_ratio*100,4),"funding_count":len(ft)}
 interval=statistics.median(diffs); exp_f=round((last-first)/interval)
 fund_ratio=len(ft)/exp_f if exp_f else 0
 max_gap=max(diffs)/interval if interval else math.inf
 return {"passed":mark_ratio>=.99 and fund_ratio>=.99 and max_gap<=2.01,
         "mark_coverage_pct":round(mark_ratio*100,4),"funding_count":len(ft),
         "funding_coverage_pct":round(fund_ratio*100,4),
         "median_funding_interval_hours":round(interval/3_600_000,4),
         "max_funding_gap_multiple":round(max_gap,4)}

def main():
 started=time.time()
 months=list(sim.months_between("2022-10","2026-10"))
 data={};errors={}
 with cf.ThreadPoolExecutor(max_workers=8) as pool:
  futures={pool.submit(sim.load_symbol,s,months,ROOT/"market"):s for s in SYMBOLS}
  for i,f in enumerate(cf.as_completed(futures),1):
   s=futures[f]
   try:
    _,fund,marks=f.result();data[s]={"fund":fund,"marks":marks}
    print("LOADED",s,"funding",len(fund),"mark",len(marks),flush=True)
   except Exception as e:errors[s]=repr(e)
   print("PROGRESS",i,"/",len(SYMBOLS),flush=True)
 if errors or set(data)!=set(SYMBOLS):raise RuntimeError("incomplete symbols: "+json.dumps(errors))
 data={s:data[s] for s in SYMBOLS}
 cov={}
 for name,(start,end) in PERIODS.items():
  cov[name]={s:coverage(data[s]["fund"],data[s]["marks"],start,end) for s in SYMBOLS}
  failed={s:v for s,v in cov[name].items() if not v["passed"]}
  if failed:raise RuntimeError(name+" coverage gate failed: "+json.dumps(failed))
 results={}
 for name,(start,end) in PERIODS.items():
  period=(int(start.timestamp()*1000),int(end.timestamp()*1000)-1)
  r=sim.run(data,period,lev=3.0,fee_bp=5,slip_bp=2,
   regime_policy=POLICY,sideways_action="hold",stop_loss_roe=60.0,
   take_profit_roe=10.0,positions_per_side=2,trade_universe=SYMBOLS)
  results[name]=r
  print("RESULT",name,json.dumps({k:r.get(k) for k in (
   "end_equity_usdt","peak_equity_usdt","peak_timestamp_utc","net_return_pct",
   "max_drawdown_pct","max_drawdown_timestamp_utc","max_drawdown_equity_usdt",
   "max_drawdown_reference_peak_usdt","max_drawdown_gross_notional_usdt",
   "max_drawdown_adverse_symbol_contributions_usdt","liquidated")}),flush=True)
 report={"experiment":"EXP-114 measurement-only max drawdown timestamp/path audit",
  "periods_utc":{k:{"start":a.isoformat(),"end_exclusive":b.isoformat(),"days":(b-a).days} for k,(a,b) in PERIODS.items()},
  "universe":SYMBOLS,"parameters":{"initial_equity_usdt":100,"leverage":3,"commission_bp_one_way":5,
   "slippage_bp_one_way":2,"stop_loss_roe_pct":60,"take_profit_roe_pct":10,"positions_per_side":2,
   "regime_policy":POLICY,"sideways_action":"hold","lookback_days":7,"rebalance_days":7},
  "coverage":cov,"results":results,
  "purpose":"No strategy changes. Identify exact UTC timestamp and symbol-level simultaneous adverse mark contributions at the worst hourly adverse-mark drawdown, and reproduce both 2-year and 4-year legacy fixed-13 control paths with the same instrumented simulator.",
  "limitations":["Same approximate hourly OHLC adverse-mark stress and static 0.5% maintenance-margin / 1% liquidation-fee model; not Binance's exact liquidation engine.",
   "The legacy fixed-13 universe may contain survivorship and historical contract-eligibility bias.","No live orders; no simulated liquidation is not proof of live safety."],
  "runtime_seconds":round(time.time()-started,2)}
 OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(report,indent=2),encoding="utf-8")
 print("REPORT",OUT,flush=True)
if __name__=="__main__":main()
