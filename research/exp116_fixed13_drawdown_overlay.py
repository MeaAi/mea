#!/usr/bin/env python3
"""EXP-116: fixed-13 portfolio drawdown-state exposure overlay; SL60 / TP10 unchanged."""
from __future__ import annotations
import concurrent.futures as cf
import datetime as dt
import json, math, statistics, time
from pathlib import Path
import exp116_peak_simulator as sim

SYMBOLS = ["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
START=dt.datetime(2022,11,1,tzinfo=dt.timezone.utc)
END=dt.datetime(2026,11,1,tzinfo=dt.timezone.utc)
INITIAL_EQUITY=100.0
ROOT=Path("research-output/exp116-cache")
OUT=Path("research-results/exp116_fixed13_drawdown_overlay.json")
POLICY={"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}

def coverage(funding, marks):
 first,last=int(START.timestamp()*1000),int(END.timestamp()*1000)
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

def build_market_index(data):
 # Equal-weighted daily total-return proxy from the 13 fixed constituents.
 # A day's close is only available at next UTC midnight (23:00 hourly mark candle).
 first_day=dt.datetime(2022,10,1,tzinfo=dt.timezone.utc)
 end_day=END
 day=first_day
 previous=None
 index_value=100.0
 series=[]
 while day<end_day:
  close_ts=int((day+dt.timedelta(hours=23)).timestamp()*1000)
  available={s:data[s]["marks"].get(close_ts) for s in SYMBOLS}
  if all(v is not None for v in available.values()):
   closes={s:available[s][3] for s in SYMBOLS}
   if previous is not None:
    daily_returns=[closes[s]/previous[s]-1.0 for s in SYMBOLS]
    index_value*=1.0+sum(daily_returns)/len(daily_returns)
    available_at=int((day+dt.timedelta(days=1)).timestamp()*1000)
    series.append((available_at,index_value))
   previous=closes
  day+=dt.timedelta(days=1)
 if len(series)<180:
  raise RuntimeError(f"insufficient common daily index observations: {len(series)}")
 schedule=[]
 scale=1.0
 states=[]
 for i,(ts,value) in enumerate(series):
  window=series[max(0,i-89):i+1]
  peak=max(v for _,v in window)
  dd=(value/peak-1.0)*100.0 if peak else 0.0
  if len(window)>=90:
   if scale==1.0 and dd<=-15.0: scale=0.5
   elif scale==0.5 and dd>=-10.0: scale=1.0
  schedule.append({"timestamp":ts,"scale":scale})
  states.append({"timestamp_utc":dt.datetime.fromtimestamp(ts/1000,dt.timezone.utc).isoformat(),
                 "index_value":round(value,8),"rolling_90d_peak":round(peak,8),
                 "drawdown_pct":round(dd,4),"scale":scale})
 return schedule,states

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
 cov={s:coverage(data[s]["fund"],data[s]["marks"]) for s in SYMBOLS}
 failed={s:v for s,v in cov.items() if not v["passed"]}
 if failed:raise RuntimeError("13-symbol coverage gate failed: "+json.dumps(failed))
 schedule,index_states=build_market_index(data)
 period=(int(START.timestamp()*1000),int(END.timestamp()*1000)-1)
 common=dict(lev=3.0,fee_bp=5,slip_bp=2,regime_policy=POLICY,
             sideways_action="hold",stop_loss_roe=60.0,take_profit_roe=10.0,
             positions_per_side=2,trade_universe=SYMBOLS,initial_equity=INITIAL_EQUITY)
 control=sim.run(data,period,**common)
 candidate=sim.run(data,period,exposure_scale_schedule=schedule,**common)
 c_end=control["end_equity_usdt"]; e_end=candidate["end_equity_usdt"]
 c_dd=control["max_drawdown_pct"]; e_dd=candidate["max_drawdown_pct"]
 comparison={
  "control_final_equity_usdt":c_end,"overlay_final_equity_usdt":e_end,
  "final_equity_delta_usdt":round(e_end-c_end,6),
  "control_net_return_pct":control["net_return_pct"],"overlay_net_return_pct":candidate["net_return_pct"],
  "net_return_delta_pp":round(candidate["net_return_pct"]-control["net_return_pct"],4),
  "control_max_drawdown_pct":c_dd,"overlay_max_drawdown_pct":e_dd,
  "max_drawdown_improvement_pp":round(e_dd-c_dd,4),
  "passes_higher_return_gate":e_end>c_end,
  "passes_lower_drawdown_gate":e_dd>c_dd,
  "passes_both_gates":e_end>c_end and e_dd>c_dd
 }
 report={
  "experiment":"EXP-116 fixed-13 90-day market drawdown-state de-risking overlay",
  "period_utc":{"start":START.isoformat(),"end_exclusive":END.isoformat(),"days":(END-START).days},
  "universe":SYMBOLS,
  "parameters":{"initial_equity_usdt":INITIAL_EQUITY,"base_leverage":3.0,
   "de_risk_leverage":1.5,"commission_bp_one_way":5,"slippage_bp_one_way":2,
   "stop_loss_roe_pct":60,"take_profit_roe_pct":10,"positions_per_side":2,
   "regime_policy":POLICY,"sideways_action":"hold","lookback_days":7,"rebalance_days":7,
   "market_index":"equal-weighted daily return index of the fixed 13 constituents",
   "drawdown_lookback_days":90,"de_risk_trigger_pct":-15,
   "de_risk_scale":0.5,"recovery_trigger_pct":-10,
   "signal_availability":"daily index close becomes available at next UTC midnight; no same-day look-ahead",
   "overlay_execution":"rebalance at the first aligned funding event after a completed daily signal; overlay may reduce or restore existing positions even during sideways hold"},
  "coverage":cov,"market_index_observations":len(index_states),
  "overlay_state_summary":{"de_risked_days":sum(x["scale"]<1 for x in index_states),
   "normal_days":sum(x["scale"]==1 for x in index_states),
   "scale_transitions":sum(1 for a,b in zip(index_states,index_states[1:]) if a["scale"]!=b["scale"]),
   "first_20_state_rows":index_states[:20]},
  "control":control,"drawdown_overlay":candidate,"matched_comparison":comparison,
  "limitations":["This is a historical simulation using Binance Vision hourly mark-price OHLC and funding data, not live execution.",
   "Hourly OHLC cannot reproduce tick-level fills or Binance's exact liquidation engine; maintenance margin and liquidation fee remain static portfolio-level proxies.",
   "The equal-weighted index is a research proxy built from the same fixed 13 constituents, not a point-in-time market-cap index.",
   "The fixed 13-symbol universe may contain survivorship and historical contract-eligibility bias.",
   "The overlay is evaluated only on completed daily closes and applied at the first subsequent aligned funding event."],
  "runtime_seconds":round(time.time()-started,2)}
 OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(report,indent=2),encoding="utf-8")
 print("CONTROL",json.dumps({k:control.get(k) for k in ("end_equity_usdt","net_return_pct","max_drawdown_pct","liquidated","stop_loss_exits","take_profit_exits")}),flush=True)
 print("OVERLAY",json.dumps({k:candidate.get(k) for k in ("end_equity_usdt","net_return_pct","max_drawdown_pct","liquidated","stop_loss_exits","take_profit_exits","exposure_scale_transitions","de_risk_events")}),flush=True)
 print("COMPARISON",json.dumps(comparison),flush=True)
 print("REPORT",OUT,flush=True)
if __name__=="__main__":main()
