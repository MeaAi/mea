#!/usr/bin/env python3
"""EXP-057: test promising ROE take-profit candidates only during bear regimes."""
import argparse,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import datetime,timezone
import funding_carry_duration_exp054 as sim
SYMBOLS=["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
POLICY={"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}
CANDIDATES=[(1.0,10.0),(3.0,30.0)]
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("--start",default="2023-01");ap.add_argument("--end",default="2026-10")
 ap.add_argument("--out",default="research-results/exp057_bear_only_takeprofit.json")
 a=ap.parse_args();months=list(sim.months_between(a.start,a.end));root=Path("research-output/exp057-cache")
 data={};errors={}
 with ThreadPoolExecutor(max_workers=8) as ex:
  futures={ex.submit(sim.load_symbol,s,months,root):s for s in SYMBOLS}
  for f in as_completed(futures):
   s=futures[f]
   try:
    _,fund,marks=f.result()
    if not fund or not marks:raise RuntimeError("empty funding or mark data")
    data[s]={"fund":fund,"marks":marks};print("LOADED",s,"funding",len(fund),"mark_bars",len(marks),flush=True)
   except Exception as e:errors[s]=str(e)
 if errors or len(data)!=len(SYMBOLS):raise RuntimeError("Incomplete frozen universe; aborting: "+json.dumps(errors))
 events=sorted(set(t for s in data for t in data[s]["fund"] if sum(t in data[z]["fund"] and t in data[z]["marks"] for z in data)>=10))
 if len(events)<100:raise RuntimeError("Insufficient aligned events")
 period=(events[0],events[-1]);results={}
 for lev,roe in CANDIDATES:
  base=sim.run(data,period,lev,fee_bp=5,slip_bp=2,regime_policy=POLICY,sideways_action="hold")
  tp=sim.run(data,period,lev,fee_bp=5,slip_bp=2,regime_policy=POLICY,sideways_action="hold",take_profit_roe=roe,take_profit_regimes={"bear"})
  tp["comparison"]={"final_equity_delta_usdt":round(tp["end_equity_usdt"]-base["end_equity_usdt"],6),
   "net_return_delta_percentage_points":round(tp["net_return_pct"]-base["net_return_pct"],4),
   "max_drawdown_improvement_percentage_points":round(tp["max_drawdown_pct"]-base["max_drawdown_pct"],4),
   "passes_dual_gate":tp["net_return_pct"]>base["net_return_pct"] and tp["max_drawdown_pct"]>base["max_drawdown_pct"]}
  results[f"{lev:g}x"]={"target_roe_pct":roe,"baseline_no_target":base,"bear_only_target":tp}
  print("EXP057_RESULT",lev,roe,json.dumps(results[f"{lev:g}x"],separators=(",",":")),flush=True)
 out={"experiment":"EXP-057","parent_strategy_sha":"a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1",
  "code_parent_branch":"research/exp056-roe50-takeprofit",
  "period_utc":{"start":datetime.fromtimestamp(period[0]/1000,timezone.utc).isoformat(),"end":datetime.fromtimestamp(period[1]/1000,timezone.utc).isoformat()},
  "symbols":SYMBOLS,"initial_equity_usdt":100,"candidate_variants":[{"leverage":1,"roe_target_pct":10},{"leverage":3,"roe_target_pct":30}],
  "costs":{"commission_bp_one_way":5,"slippage_bp_one_way":2},"strategy_policy":POLICY,
  "regime_definition":"Trailing 30-day BTC mark-price return: bull > +5%, bear < -5%, otherwise sideways; regime determined using only data available at the hourly mark.",
  "rule":"Run only +10% ROE at 1x and +30% ROE at 3x. Target exits are permitted only when the hourly mark is classified as bear. If target price is touched in bull/sideways/unknown, no exit occurs then; position remains open until a later bear-hour target touch or normal strategy exit/rebalance. Each candidate is matched to a no-target baseline at same leverage, dates, policy and costs. No target stacking.",
  "execution":"Hourly mark OHLC high/low touch inferred; target fill includes adverse slippage and one exit commission; conservative adverse liquidation stress is checked first.",
  "results":results,"data_errors":errors,
  "limitations":["Hourly OHLC cannot reconstruct exact intrabar order; target touch inferred from high/low.","Static 0.5% maintenance-margin and 1% liquidation-fee proxy, not Binance exact symbol/leverage brackets.","Cross-portfolio approximation, not exchange-specific margin engine.","Fixed universe may carry survivorship/listing-history risk.","Full-history sample is in-sample; bear-only trigger needs chronological OOS validation."]}
 p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,indent=2));print("REPORT",a.out,flush=True)
if __name__=="__main__":main()
