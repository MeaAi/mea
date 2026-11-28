#!/usr/bin/env python3
"""EXP-055 matched independent +10% and +20% ROE take-profit tests."""
import argparse,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import datetime,timezone
import funding_carry_duration_exp054 as sim

SYMBOLS=["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
POLICY={"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}

def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("--start",default="2023-01")
 ap.add_argument("--end",default="2026-10")
 ap.add_argument("--out",default="research-results/exp055_roe10_roe20_takeprofit.json")
 a=ap.parse_args()
 months=list(sim.months_between(a.start,a.end))
 root=Path("research-output/exp055-cache")
 data={};errors={}
 with ThreadPoolExecutor(max_workers=8) as ex:
  futures={ex.submit(sim.load_symbol,s,months,root):s for s in SYMBOLS}
  for f in as_completed(futures):
   s=futures[f]
   try:
    _,fund,marks=f.result()
    if not fund or not marks: raise RuntimeError("empty funding or mark data")
    data[s]={"fund":fund,"marks":marks}
    print("LOADED",s,"funding",len(fund),"mark_bars",len(marks),flush=True)
   except Exception as e: errors[s]=str(e)
 if errors or len(data)!=len(SYMBOLS):
  raise RuntimeError("Incomplete frozen universe; aborting: "+json.dumps(errors))
 events=sorted(t for s in data for t in data[s]["fund"] if sum(t in data[z]["fund"] and t in data[z]["marks"] for z in data)>=10)
 if len(events)<100: raise RuntimeError("Insufficient aligned events")
 period=(events[0],events[-1])
 results={}
 for lev in (1.0,3.0,5.0):
  base=sim.run(data,period,lev,fee_bp=5,slip_bp=2,regime_policy=POLICY,sideways_action="hold")
  results[f"{lev:g}x"]={"baseline_no_target":base,"targets":{}}
  for roe in (10.0,20.0):
   tp=sim.run(data,period,lev,fee_bp=5,slip_bp=2,regime_policy=POLICY,sideways_action="hold",take_profit_roe=roe)
   results[f"{lev:g}x"]["targets"][f"roe_{roe:g}_pct"]=tp
   results[f"{lev:g}x"]["targets"][f"roe_{roe:g}_pct"]["comparison"]={
    "final_equity_delta_usdt":round(tp["end_equity_usdt"]-base["end_equity_usdt"],6),
    "net_return_delta_percentage_points":round(tp["net_return_pct"]-base["net_return_pct"],4),
    "max_drawdown_improvement_percentage_points":round(tp["max_drawdown_pct"]-base["max_drawdown_pct"],4),
    "passes_dual_gate":tp["net_return_pct"]>base["net_return_pct"] and tp["max_drawdown_pct"]>base["max_drawdown_pct"]}
   print("EXP055_RESULT",lev,roe,json.dumps(results[f"{lev:g}x"]["targets"][f"roe_{roe:g}_pct"],separators=(",",":")),flush=True)
 out={
  "experiment":"EXP-055","parent_strategy_sha":"a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1",
  "code_parent_branch":"research/exp054-roe30-takeprofit","period_utc":{"start":datetime.fromtimestamp(period[0]/1000,timezone.utc).isoformat(),"end":datetime.fromtimestamp(period[1]/1000,timezone.utc).isoformat()},
  "symbols":SYMBOLS,"initial_equity_usdt":100,"leverage_variants":[1,3,5],"take_profit_roe_levels_pct":[10,20],
  "costs":{"commission_bp_one_way":5,"slippage_bp_one_way":2},"strategy_policy":POLICY,
  "sideways_policy":"hold existing positions; no new entries/additions",
  "rule":"Independent per-symbol episode price-ROE target at 10% or 20% of original allocated margin. Each target is simulated separately against the same no-target baseline; target levels are never combined or applied sequentially. Original episode margin persists through partial reductions/additions; average entry is quantity-weighted on adds. Funding cashflows do not trigger price-based target.",
  "execution":"Hourly mark-price high/low touch; fill at target with adverse slippage and one exit commission. Conservative adverse liquidation stress is evaluated first in each candle.",
  "comparison":"For each leverage, compare the no-target baseline separately against +10% ROE and +20% ROE using identical dates, data, policy and costs.",
  "results":results,"data_errors":errors,
  "limitations":["Hourly OHLC cannot determine exact intrabar ordering; target touch is inferred from high/low.","Static 0.5% maintenance margin and 1% liquidation-fee proxy, not Binance exact symbol/leverage brackets.","Cross-portfolio approximation; not exchange-specific isolated/cross margin engine.","Funding cashflows affect portfolio equity but do not trigger the price-based ROE target."]
 }
 p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,indent=2));print("REPORT",a.out,flush=True)

if __name__=="__main__": main()
