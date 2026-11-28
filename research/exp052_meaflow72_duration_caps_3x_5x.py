#!/usr/bin/env python3
"""EXP-052: two-month max holding caps at 3x and 5x, Sep-Oct 2026."""
import argparse,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import funding_carry_duration_2m as sim
SYMBOLS=["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
POLICY={"bull":"both","bear":"short_only","sideways":"flat","unknown":"flat"}
CAPS=(None,3,7,14,30)
LEVERAGES=(3.0,5.0)
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("--out",default="research-results/exp052_duration_caps_3x_5x.json")
 a=ap.parse_args()
 months=list(sim.months_between("2026-08","2026-10"))
 root=Path("research-output/exp052-cache");data={};errors={}
 with ThreadPoolExecutor(max_workers=8) as ex:
  fs={ex.submit(sim.load_symbol,s,months,root):s for s in SYMBOLS}
  for f,s in fs.items():
   try:
    _,fund,marks=f.result()
    if not fund or not marks:raise RuntimeError("empty data")
    data[s]={"fund":fund,"marks":marks};print("LOADED",s,len(fund),len(marks),flush=True)
   except Exception as e:errors[s]=str(e)
 if errors or len(data)!=len(SYMBOLS):raise RuntimeError("Incomplete universe: "+json.dumps(errors))
 start_ms=int(datetime(2026,9,1,tzinfo=timezone.utc).timestamp()*1000)
 end_ms=int(datetime(2026,11,1,tzinfo=timezone.utc).timestamp()*1000)-1
 events=sorted(t for s in data for t in data[s]["fund"] if start_ms<=t<=end_ms and sum(t in data[z]["fund"] and t in data[z]["marks"] for z in data)>=10)
 if not events:raise RuntimeError("No aligned in-period funding events")
 period=(events[0],events[-1]);results={}
 for lev in LEVERAGES:
  lev_label=f"{int(lev)}x";results[lev_label]={}
  for cap in CAPS:
   label="unlimited" if cap is None else f"{cap}d"
   r=sim.run(data,period,lev,fee_bp=5,slip_bp=2,regime_policy=POLICY,sideways_action="hold",max_hold_days=cap)
   keys=("end_equity_usdt","net_return_pct","max_drawdown_pct","liquidated","liquidation_time_utc","rebalance_count","price_pnl_usdt","funding_pnl_usdt","trading_fees_usdt","slippage_usdt","position_duration_diagnostics","market_regime_attribution","max_hold_days")
   results[lev_label][label]={k:r.get(k) for k in keys}
   print("CAP_RESULT",lev_label,label,json.dumps(results[lev_label][label],separators=(",",":")),flush=True)
 out={"experiment":"EXP-052","parent_strategy_sha":"a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1","data_period_utc":{"start":datetime.fromtimestamp(period[0]/1000,timezone.utc).isoformat(),"end":datetime.fromtimestamp(period[1]/1000,timezone.utc).isoformat()},"requested_window_utc":{"start":"2026-09-01T00:00:00+00:00","end_exclusive":"2026-11-01T00:00:00+00:00"},"warmup":"August 2026 loaded only for 30-day BTC regime calculation; not included in portfolio results.","symbols":SYMBOLS,"initial_equity_usdt":100,"leverage_multipliers":list(LEVERAGES),"costs":{"fee_bp_one_way":5,"slippage_bp_one_way":2},"strategy_policy":POLICY,"sideways_action":"hold_existing_positions","method":"Full sequential portfolio simulation for each combination of leverage and max holding-duration cap, over the same Sep-Oct 2026 window.","results":results,"data_errors":errors,"limitations":["Only about two months of in-period data; results are highly sample-dependent and do not establish robustness.","Hourly mark candles; cap exits occur at the first observed hourly mark at/after the cap, not tick-accurate.","Static 0.5% maintenance margin and 1% liquidation fee proxy; not Binance exact liquidation engine.","Higher leverage magnifies equity swings and may cause liquidation; treat the liquidation flag as simulator-model output, not exchange guarantee.","Each leverage/cap combination is a separate sequential portfolio simulation; cap changes turnover and future sizing."]}
 p=Path(a.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,indent=2));print("REPORT",a.out,flush=True)
if __name__=="__main__":main()
