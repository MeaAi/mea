#!/usr/bin/env python3
"""EXP-117: common downside-jump breadth blocks new long entries, fixed-13 matched replay."""
from __future__ import annotations
import concurrent.futures as cf
import datetime as dt
import json, math, statistics, time
from pathlib import Path
import exp117_peak_simulator as sim

START=dt.datetime(2024,12,1,tzinfo=dt.timezone.utc)
END=dt.datetime(2026,11,1,tzinfo=dt.timezone.utc)
SYMBOLS=["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
INITIAL=100.0
ROOT=Path("research-output/exp117-cache")
OUT=Path("research-results/exp117_common_downside_jump.json")
POLICY={"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}
DAILY_JUMP_THRESHOLD=-0.05
BREADTH_TRIGGER=4

def coverage(funding,marks):
 first,last=int(START.timestamp()*1000),int(END.timestamp()*1000)
 expected=(last-first)//3_600_000
 mark_count=sum(first<=t<last for t in marks)
 mark_ratio=mark_count/expected
 ft=sorted(t for t in funding if first<=t<last)
 diffs=[b-a for a,b in zip(ft,ft[1:]) if b>a]
 if not diffs:return {"passed":False,"mark_coverage_pct":round(mark_ratio*100,4),"funding_count":len(ft)}
 interval=statistics.median(diffs)
 expected_f=round((last-first)/interval)
 fund_ratio=len(ft)/expected_f if expected_f else 0
 max_gap=max(diffs)/interval if interval else math.inf
 return {"passed":mark_ratio>=.99 and fund_ratio>=.99 and max_gap<=2.01,
         "mark_coverage_pct":round(mark_ratio*100,4),"funding_count":len(ft),
         "funding_coverage_pct":round(fund_ratio*100,4),
         "median_funding_interval_hours":round(interval/3_600_000,4),
         "max_funding_gap_multiple":round(max_gap,4)}

def build_jump_schedule(data):
 # Use only completed UTC daily bars. A daily close at 23:00 is known at
 # the next midnight; signal state is applied only at the first later funding event.
 first_day=dt.datetime(2024,11,1,tzinfo=dt.timezone.utc)
 day=first_day
 previous=None
 schedule=[]; diagnostics=[]
 while day<END:
  close_ts=int((day+dt.timedelta(hours=23)).timestamp()*1000)
  closes={s:(data[s]["marks"].get(close_ts)[3] if data[s]["marks"].get(close_ts) else None) for s in SYMBOLS}
  if previous is not None and all(v is not None for v in closes.values()):
   daily_returns={s:closes[s]/previous[s]-1.0 for s in SYMBOLS}
   shocked=sorted(s for s,r in daily_returns.items() if r<=DAILY_JUMP_THRESHOLD)
   blocked=len(shocked)>=BREADTH_TRIGGER
   available_at=int((day+dt.timedelta(days=1)).timestamp()*1000)
   schedule.append({"timestamp":available_at,"blocked":blocked})
   diagnostics.append({
    "signal_date_utc":day.date().isoformat(),
    "available_from_utc":dt.datetime.fromtimestamp(available_at/1000,dt.timezone.utc).isoformat(),
    "coins_down_5pct_or_more":len(shocked),"symbols":shocked,
    "equal_weight_daily_return_pct":round(sum(daily_returns.values())/len(daily_returns)*100,4),
    "blocked":blocked})
  if all(v is not None for v in closes.values()): previous=closes
  day+=dt.timedelta(days=1)
 return schedule,diagnostics

def main():
 started=time.time()
 months=list(sim.months_between("2024-11","2026-10"))
 data={};errors={}
 with cf.ThreadPoolExecutor(max_workers=8) as pool:
  futures={pool.submit(sim.load_symbol,s,months,ROOT/"market"):s for s in SYMBOLS}
  for i,f in enumerate(cf.as_completed(futures),1):
   s=futures[f]
   try:
    _,fund,marks=f.result()
    cov=coverage(fund,marks)
    if not cov["passed"]:raise RuntimeError("coverage gate failed: "+json.dumps(cov))
    data[s]={"fund":fund,"marks":marks}
    print("LOADED",s,"funding",len(fund),"marks",len(marks),flush=True)
   except Exception as e:errors[s]=repr(e)
   print("PROGRESS",i,"/",len(SYMBOLS),flush=True)
 if errors or set(data)!=set(SYMBOLS):raise RuntimeError("incomplete fixed-13 data: "+json.dumps(errors))
 data={s:data[s] for s in SYMBOLS}
 schedule,diagnostics=build_jump_schedule(data)
 period=(int(START.timestamp()*1000),int(END.timestamp()*1000)-1)
 common=dict(lev=3.0,fee_bp=5,slip_bp=2,regime_policy=POLICY,
  sideways_action="hold",stop_loss_roe=60.0,take_profit_roe=10.0,
  positions_per_side=2,trade_universe=SYMBOLS,initial_equity=INITIAL)
 control=sim.run(data,period,**common)
 candidate=sim.run(data,period,long_entry_block_schedule=schedule,**common)
 c=control["end_equity_usdt"];e=candidate["end_equity_usdt"]
 comparison={
  "control_final_equity_usdt":c,"candidate_final_equity_usdt":e,
  "final_equity_delta_usdt":round(e-c,6),
  "control_net_return_pct":control["net_return_pct"],
  "candidate_net_return_pct":candidate["net_return_pct"],
  "net_return_delta_pp":round(candidate["net_return_pct"]-control["net_return_pct"],4),
  "control_max_drawdown_pct":control["max_drawdown_pct"],
  "candidate_max_drawdown_pct":candidate["max_drawdown_pct"],
  "max_drawdown_improvement_pp":round(candidate["max_drawdown_pct"]-control["max_drawdown_pct"],4),
  "passes_higher_return_gate":e>c,
  "passes_lower_drawdown_gate":candidate["max_drawdown_pct"]>control["max_drawdown_pct"],
  "passes_both_gates":e>c and candidate["max_drawdown_pct"]>control["max_drawdown_pct"]}
 report={
  "experiment":"EXP-117 common downside-jump breadth long-entry block",
  "period_utc":{"start":START.isoformat(),"end_exclusive":END.isoformat(),"days":(END-START).days},
  "universe":SYMBOLS,"initial_equity_usdt":INITIAL,
  "parameters":{"leverage":3.0,"SL_ROE_pct":60,"TP_ROE_pct":10,
   "commission_bp_one_way":5,"slippage_bp_one_way":2,"positions_per_side":2,
   "regime_policy":POLICY,"daily_coin_jump_threshold_pct":-5,
   "breadth_trigger_coins":4,"breadth_fraction":4/13,
   "signal":"At least 4 of the 13 fixed coins have a daily mark-price close-to-close return <= -5%.",
   "signal_timing":"23:00 UTC hourly mark close becomes available at next 00:00 UTC; state applied at first subsequent aligned funding event; no same-day look-ahead.",
   "active_state":"Block new or increased long positions; preserve existing long quantities during the active signal; short-side targeting and existing SL60/TP10 remain unchanged.",
   "state_duration":"One UTC day per completed daily signal; next daily signal renews or clears the block."},
  "data_coverage":{s:coverage(data[s]["fund"],data[s]["marks"]) for s in SYMBOLS},
  "signal_summary":{"daily_observations":len(diagnostics),
   "triggered_days":sum(1 for x in diagnostics if x["blocked"]),
   "trigger_rate_pct":round(100*sum(1 for x in diagnostics if x["blocked"])/len(diagnostics),4) if diagnostics else 0,
   "triggered_days_detail":[x for x in diagnostics if x["blocked"]]},
  "control":control,"candidate":candidate,"matched_comparison":comparison,
  "limitations":["Historical fixed-13 replay; not live execution.",
   "Daily <= -5% individual coin moves are a simple common-jump proxy, not a fitted multivariate jump model.",
   "Hourly mark OHLC and static maintenance-margin/liquidation assumptions approximate rather than reproduce Binance's exact liquidation engine.",
   "Fixed-universe survivorship and historical contract-eligibility bias remain."],
  "runtime_seconds":round(time.time()-started,2)}
 OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(report,indent=2),encoding="utf-8")
 print("CONTROL",json.dumps({k:control.get(k) for k in ("end_equity_usdt","net_return_pct","max_drawdown_pct","liquidated")}),flush=True)
 print("CANDIDATE",json.dumps({k:candidate.get(k) for k in ("end_equity_usdt","net_return_pct","max_drawdown_pct","liquidated","long_entry_block_events")}),flush=True)
 print("COMPARISON",json.dumps(comparison),flush=True)
 print("SIGNALS",json.dumps(report["signal_summary"]),flush=True)
 print("REPORT",OUT,flush=True)
if __name__=="__main__":main()
