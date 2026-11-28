#!/usr/bin/env python3
"""EXP-051: EXP-050 maximum holding-duration caps over Sep-Oct 2026 only."""
import argparse,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import funding_carry_duration_2m as sim
SYMBOLS=["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
POLICY={"bull":"both","bear":"short_only","sideways":"flat","unknown":"flat"}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("--start",default="2026-09")
 ap.add_argument("--end",default="2026-10")
 ap.add_argument("--out",default="research-results/exp051_duration_caps_2month.json")
 a=ap.parse_args()
 if a.start!="2026-09" or a.end!="2026-10":
  raise ValueError("EXP-051 is preregistered for 2026-09 through 2026-10 only.")
 months=list(sim.months_between("2026-08",a.end));root=Path("research-output/exp051-cache");data={};errors={}
 with ThreadPoolExecutor(max_workers=8) as ex:
  fs={ex.submit(sim.load_symbol,s,months,root):s for s in SYMBOLS}
  for f,s in fs.items():
   try:
    _,fund,marks=f.result()
    if not fund or not marks:raise RuntimeError("empty data")
    data[s]={"fund":fund,"marks":marks};print("LOADED",s,len(fund),len(marks),flush=True)
   except Exception as e:errors[s]=str(e)
 if errors or len(data)!=len(SYMBOLS):raise RuntimeError("Incomplete universe: "+json.dumps(errors))
 start_ms=int(datetime(2026,9,1,tzinfo=timezone.utc).timestamp()*1000); end_ms=int(datetime(2026,11,1,tzinfo=timezone.utc).timestamp()*1000)-1
 events=sorted(t for s in data for t in data[s]["fund"] if start_ms<=t<=end_ms and sum(t in data[z]["fund"] and t in data[z]["marks"] for z in data)>=10)
 period=(events[0],events[-1]);results={}
 for cap in (None,3,7,14,30):
  label="unlimited" if cap is None else f"{cap}d"
  r=sim.run(data,period,1.0,fee_bp=5,slip_bp=2,regime_policy=POLICY,sideways_action="hold",max_hold_days=cap)
  results[label]={k:r[k] for k in ("end_equity_usdt","net_return_pct","max_drawdown_pct","liquidated","liquidation_time_utc","rebalance_count","price_pnl_usdt","funding_pnl_usdt","trading_fees_usdt","slippage_usdt","position_duration_diagnostics","market_regime_attribution","max_hold_days")}
  print("CAP_RESULT",label,json.dumps(results[label],separators=(",",":")),flush=True)
 out={"experiment":"EXP-051","parent_strategy_sha":"a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1","period_requested_utc":{"start_month":a.start,"end_month":a.end},"period_actual_utc":{"start":datetime.fromtimestamp(period[0]/1000,timezone.utc).isoformat(),"end":datetime.fromtimestamp(period[1]/1000,timezone.utc).isoformat()},"symbols":SYMBOLS,"initial_equity_usdt":100,"costs":{"fee_bp_one_way":5,"slippage_bp_one_way":2},"strategy_policy":POLICY,"sideways_action":"hold_existing_positions","method":"Same causal maximum holding-duration-cap portfolio simulation as EXP-050, restricted to the two-month Binance Vision window Sep-Oct 2026. Each cap is a separate sequential portfolio simulation.","results":results,"data_errors":errors,"limitations":["Only about two months of in-period data; August 2026 is loaded solely as a 30-day BTC regime warm-up. Results are highly sample-dependent and do not establish robustness.","Hourly mark candles; exit occurs at first observed hourly mark at/after cap, not tick-accurate.","Static 0.5% maintenance margin and 1% liquidation fee proxy; not Binance exact liquidation engine.","Duration cap changes turnover and subsequent portfolio sizing; each run is a full sequential portfolio simulation."]}
 p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,indent=2));print("REPORT",a.out,flush=True)
if __name__=="__main__":main()
