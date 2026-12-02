#!/usr/bin/env python3
"""EXP-121: fixed-13 daily reversal signal vs daily-rebalanced funding-rank control."""
from __future__ import annotations
import concurrent.futures as cf
import datetime as dt
import json, math, statistics, time
from pathlib import Path
import exp121_peak_simulator as sim

START=dt.datetime(2024,12,1,tzinfo=dt.timezone.utc)
END=dt.datetime(2026,11,1,tzinfo=dt.timezone.utc)
SYMBOLS=["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
INITIAL=100.0; LEVERAGE=3.0; SL=60.0; TP=10.0; FEE_BP=5; SLIP_BP=2; POSITIONS_PER_SIDE=2
POLICY={"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}
ROOT=Path("research-output/exp121-fixed13-cache")
OUT=Path("research-results/exp121_fixed13_daily_reversal.json")

def coverage(funding,marks):
 first,last=int(START.timestamp()*1000),int(END.timestamp()*1000)
 expected=(last-first)//3600000; mc=sum(first<=t<last for t in marks); mr=mc/expected
 ft=sorted(t for t in funding if first<=t<last); diffs=[b-a for a,b in zip(ft,ft[1:]) if b>a]
 if not diffs:return {"passed":False,"reason":"no_funding_events"}
 interval=statistics.median(diffs); expected_f=round((last-first)/interval)
 fr=len(ft)/expected_f if expected_f else 0; gap=max(diffs)/interval
 passed=mr>=.99 and fr>=.99 and gap<=2.01
 return {"passed":passed,"mark_coverage_pct":round(mr*100,4),"funding_count":len(ft),
 "funding_coverage_pct":round(fr*100,4),"inferred_funding_interval_hours":round(interval/3600000,4),
 "max_funding_gap_multiple":round(gap,4)}

def main():
 started=time.time(); months=list(sim.months_between("2024-11","2026-10"))
 data={}; errors={}; cov={}
 print("EXP-121 loading fixed-13 Binance Vision data",flush=True)
 with cf.ThreadPoolExecutor(max_workers=8) as pool:
  futures={pool.submit(sim.load_symbol,s,months,ROOT/"market"):s for s in SYMBOLS}
  for i,f in enumerate(cf.as_completed(futures),1):
   s=futures[f]
   try:
    _,fund,marks=f.result(); q=coverage(fund,marks); cov[s]=q
    if not q["passed"]:raise RuntimeError("coverage gate: "+json.dumps(q))
    data[s]={"fund":fund,"marks":marks}; print("LOADED",s,json.dumps(q),flush=True)
   except Exception as e:errors[s]=repr(e)
   print("PROGRESS",i,"/",len(SYMBOLS),flush=True)
 if errors or set(data)!=set(SYMBOLS):raise RuntimeError("incomplete dataset; refusing to simulate: "+json.dumps(errors))
 data={s:data[s] for s in SYMBOLS}
 period=(int(START.timestamp()*1000),int(END.timestamp()*1000)-1)
 common=dict(lev=LEVERAGE,fee_bp=FEE_BP,slip_bp=SLIP_BP,regime_policy=POLICY,
  sideways_action="hold",stop_loss_roe=SL,take_profit_roe=TP,
  positions_per_side=POSITIONS_PER_SIDE,trade_universe=SYMBOLS,lookback_days=7,rebalance_days=1)
 control=sim.run(data,period,**common,signal_mode="funding")
 candidate=sim.run(data,period,**common,signal_mode="daily_return")
 report={
  "experiment":"EXP-121 fixed-13 daily reversal signal; matched daily funding-rank control",
  "branch":"research/exp121-fixed13-daily-reversal",
  "period_utc":{"start":START.isoformat(),"end_exclusive":END.isoformat(),"calendar_days":(END-START).days},
  "initial_equity_usdt":INITIAL,"universe":SYMBOLS,"leverage":LEVERAGE,
  "gross_exposure_definition":"3x total gross. In bull both sides active: 1.5x long + 1.5x short. In bear short-only receives 3x gross. Two positions per active side, equally weighted.",
  "candidate_signal":"At each UTC 00:00 rebalance, rank the 13 symbols by the previous completed UTC daily close-to-close mark return; short the two highest gainers and long the two lowest losers. Signal uses only marks at or before the rebalance timestamp.",
  "control_signal":"Same daily rebalance and fixed-13 portfolio, ranked by trailing 7-day cumulative funding rate; long two lowest funding scores and short two highest.",
  "shared_settings":{"rebalance_days":1,"positions_per_side":POSITIONS_PER_SIDE,"sl_roe_pct":SL,"tp_roe_pct":TP,"regime_policy":POLICY,"regime_definition":"Trailing 30-day BTC mark return > +5% bull, < -5% bear, otherwise sideways; insufficient history unknown.","sideways":"hold existing positions, no new exposure","commission_bp_one_way":FEE_BP,"slippage_bp_one_way":SLIP_BP,"funding_cashflows":True},
  "coverage_validation":cov,"control":control,"candidate":candidate,
  "comparison":{"final_equity_delta_usdt":round(candidate["end_equity_usdt"]-control["end_equity_usdt"],6),
   "net_return_delta_pp":round(candidate["net_return_pct"]-control["net_return_pct"],4),
   "max_dd_improvement_pp":round(candidate["max_drawdown_pct"]-control["max_drawdown_pct"],4),
   "higher_return_gate":candidate["net_return_pct"]>control["net_return_pct"],
   "lower_drawdown_gate":candidate["max_drawdown_pct"]>control["max_drawdown_pct"],
   "dual_gate":candidate["net_return_pct"]>control["net_return_pct"] and candidate["max_drawdown_pct"]>control["max_drawdown_pct"]},
  "accounting_reconciliation":{"control_delta_usdt":round(100+control["price_pnl_usdt"]+control["funding_pnl_usdt"]-control["trading_fees_usdt"]-control["slippage_usdt"]-control["end_equity_usdt"],8),
   "candidate_delta_usdt":round(100+candidate["price_pnl_usdt"]+candidate["funding_pnl_usdt"]-candidate["trading_fees_usdt"]-candidate["slippage_usdt"]-candidate["end_equity_usdt"],8)},
  "limitations":["In-sample historical replay, not live trading.","Hourly OHLC adverse-mark and static liquidation assumptions approximate Binance margin engine.","Fixed-13 survivorship and historical contract eligibility bias remain."],
  "runtime_seconds":round(time.time()-started,2)}
 OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_text(json.dumps(report,indent=2),encoding="utf-8")
 print("SUMMARY",json.dumps(report["comparison"]),flush=True)
 print("CONTROL",json.dumps({k:control[k] for k in ["end_equity_usdt","net_return_pct","max_drawdown_pct","rebalance_count","liquidated","price_pnl_usdt","funding_pnl_usdt","trading_fees_usdt","slippage_usdt"]}),flush=True)
 print("CANDIDATE",json.dumps({k:candidate[k] for k in ["end_equity_usdt","net_return_pct","max_drawdown_pct","rebalance_count","liquidated","price_pnl_usdt","funding_pnl_usdt","trading_fees_usdt","slippage_usdt"]}),flush=True)
 print("REPORT",OUT,flush=True)
if __name__=="__main__":main()
