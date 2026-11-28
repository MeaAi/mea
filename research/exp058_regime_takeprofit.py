#!/usr/bin/env python3
"""EXP-058: bull-only, sideways-only, and unrestricted take-profit tests."""
import argparse,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import datetime,timezone
import funding_carry_duration_exp054 as sim
SYMBOLS=["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
POLICY={"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}
CANDIDATES=[(1.0,10.0),(3.0,30.0)]
VARIANTS={"bull_only":{"bull"},"sideways_only":{"sideways"},"unrestricted":None}
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--start",default="2023-01");ap.add_argument("--end",default="2026-10");ap.add_argument("--out",default="research-results/exp058_regime_takeprofit.json");a=ap.parse_args()
 months=list(sim.months_between(a.start,a.end));root=Path("research-output/exp058-cache");data={};errors={}
 with ThreadPoolExecutor(max_workers=8) as ex:
  futures={ex.submit(sim.load_symbol,s,months,root):s for s in SYMBOLS}
  for f in as_completed(futures):
   s=futures[f]
   try:
    _,fund,marks=f.result()
    if not fund or not marks:raise RuntimeError("empty funding or mark data")
    data[s]={"fund":fund,"marks":marks};print("LOADED",s,"funding",len(fund),"mark_bars",len(marks),flush=True)
   except Exception as e:errors[s]=str(e)
 if errors or len(data)!=len(SYMBOLS):raise RuntimeError("Incomplete frozen universe: "+json.dumps(errors))
 events=sorted(set(t for s in data for t in data[s]["fund"] if sum(t in data[z]["fund"] and t in data[z]["marks"] for z in data)>=10))
 if len(events)<100:raise RuntimeError("Insufficient aligned events")
 period=(events[0],events[-1]);results={}
 for lev,roe in CANDIDATES:
  base=sim.run(data,period,lev,fee_bp=5,slip_bp=2,regime_policy=POLICY,sideways_action="hold")
  results[f"{lev:g}x"]={"target_roe_pct":roe,"baseline_no_target":base,"variants":{}}
  for name,regimes in VARIANTS.items():
   tp=sim.run(data,period,lev,fee_bp=5,slip_bp=2,regime_policy=POLICY,sideways_action="hold",take_profit_roe=roe,take_profit_regimes=regimes)
   tp["comparison"]={"final_equity_delta_usdt":round(tp["end_equity_usdt"]-base["end_equity_usdt"],6),"net_return_delta_percentage_points":round(tp["net_return_pct"]-base["net_return_pct"],4),"max_drawdown_improvement_percentage_points":round(tp["max_drawdown_pct"]-base["max_drawdown_pct"],4),"passes_dual_gate":tp["net_return_pct"]>base["net_return_pct"] and tp["max_drawdown_pct"]>base["max_drawdown_pct"]}
   results[f"{lev:g}x"]["variants"][name]=tp;print("EXP058_RESULT",lev,roe,name,json.dumps(tp,separators=(",",":")),flush=True)
 out={"experiment":"EXP-058","parent_strategy_sha":"a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1","code_parent_branch":"research/exp057-bear-only-takeprofit","period_utc":{"start":datetime.fromtimestamp(period[0]/1000,timezone.utc).isoformat(),"end":datetime.fromtimestamp(period[1]/1000,timezone.utc).isoformat()},"symbols":SYMBOLS,"initial_equity_usdt":100,"candidates":[{"leverage":1,"roe_target_pct":10},{"leverage":3,"roe_target_pct":30}],"variants":{"bull_only":"TP permitted only in bull","sideways_only":"TP permitted only in sideways","unrestricted":"No regime filter; TP permitted in all regimes"},"costs":{"commission_bp_one_way":5,"slippage_bp_one_way":2},"strategy_policy":POLICY,"regime_definition":"Trailing 30-day BTC mark-price return: bull > +5%, bear < -5%, otherwise sideways; insufficient history is unknown.","rule":"Each candidate and activation regime independently matched to no-target baseline at same leverage, period, policy and costs. No stacking. Unrestricted uses take_profit_regimes=None.","execution":"Hourly mark OHLC high/low touch inferred; target fill includes adverse slippage and one exit commission; conservative adverse liquidation stress checked first.","results":results,"data_errors":errors,"limitations":["Hourly OHLC cannot reconstruct exact intrabar ordering.","Static 0.5% maintenance-margin and 1% liquidation-fee proxy, not Binance exact brackets.","Cross-portfolio approximation, not exchange-specific margin engine.","Fixed universe may carry survivorship/listing-history risk.","Full-history sample is in-sample; chronological OOS required."]}
 p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,indent=2));print("REPORT",a.out,flush=True)
if __name__=="__main__":main()
