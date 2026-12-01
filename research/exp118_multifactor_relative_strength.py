#!/usr/bin/env python3
"""EXP-118: cross-sectional multi-factor relative-strength ranking, matched fixed-13 replay."""
from __future__ import annotations
import concurrent.futures as cf
import datetime as dt
import json, math, statistics, time
from pathlib import Path
import exp118_peak_simulator as sim

START=dt.datetime(2024,12,1,tzinfo=dt.timezone.utc)
END=dt.datetime(2026,11,1,tzinfo=dt.timezone.utc)
SYMBOLS=["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
INITIAL=100.0
ROOT=Path("research-output/exp118-cache")
OUT=Path("research-results/exp118_multifactor_relative_strength.json")
POLICY={"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}
HOUR=3_600_000; DAY=24*HOUR

def coverage(funding,marks):
 first,last=int(START.timestamp()*1000),int(END.timestamp()*1000)
 expected=(last-first)//HOUR
 mark_count=sum(first<=t<last for t in marks)
 mark_ratio=mark_count/expected
 ft=sorted(t for t in funding if first<=t<last)
 diffs=[b-a for a,b in zip(ft,ft[1:]) if b>a]
 if not diffs:return {"passed":False,"mark_coverage_pct":round(mark_ratio*100,4),"funding_count":len(ft)}
 interval=statistics.median(diffs); expected_f=round((last-first)/interval)
 fund_ratio=len(ft)/expected_f if expected_f else 0
 max_gap=max(diffs)/interval if interval else math.inf
 return {"passed":mark_ratio>=.99 and fund_ratio>=.99 and max_gap<=2.01,
 "mark_coverage_pct":round(mark_ratio*100,4),"funding_count":len(ft),
 "funding_coverage_pct":round(fund_ratio*100,4),
 "median_funding_interval_hours":round(interval/HOUR,4),"max_funding_gap_multiple":round(max_gap,4)}

def zscores(values):
 vals=list(values.values()); mu=statistics.mean(vals); sd=statistics.pstdev(vals)
 return {s:((v-mu)/sd if sd>1e-12 else 0.0) for s,v in values.items()}

def factor_schedule(data):
 """Daily causal scores, known at 00:00 UTC from the just-completed 23:00 bar."""
 btc=data["BTCUSDT"]["marks"]; btc_times=sorted(btc)
 schedules=[]; diagnostics=[]
 day=START
 while day<END:
  available=int(day.timestamp()*1000)
  asof=available-HOUR
  t7=asof-7*DAY; t14=asof-14*DAY; t30=asof-30*DAY
  # Exact hourly close lookups: no forward fill and no future observations.
  def close_at(sym,ts):
   row=data[sym]["marks"].get(ts)
   return row[3] if row else None
  b0,b7=close_at("BTCUSDT",asof),close_at("BTCUSDT",t7)
  if b0 is not None and b7 is not None:
   raw_resid={}; consistency={}; downside_beta={}
   for s in SYMBOLS:
    a0,a7=close_at(s,asof),close_at(s,t7)
    a14=close_at(s,t14); b14=close_at("BTCUSDT",t14)
    if None in (a0,a7,a14,b14): continue
    # 30-day hourly beta against BTC; downside beta uses only BTC-negative hours.
    pairs=[]
    for ts in range(t30+HOUR,asof+1,HOUR):
     p0=close_at(s,ts);p1=close_at(s,ts-HOUR)
     q0=close_at("BTCUSDT",ts);q1=close_at("BTCUSDT",ts-HOUR)
     if None not in (p0,p1,q0,q1) and min(p0,p1,q0,q1)>0:
      pairs.append((math.log(p0/p1),math.log(q0/q1)))
    if len(pairs)<int(0.8*30*24): continue
    mx=statistics.mean(y for x,y in pairs); my=statistics.mean(x for x,y in pairs)
    var=sum((y-mx)**2 for x,y in pairs)
    beta=sum((x-my)*(y-mx) for x,y in pairs)/var if var>1e-12 else 0.0
    down=[(x,y) for x,y in pairs if y<0]
    dx=statistics.mean(y for x,y in down) if len(down)>10 else 0.0
    dy=statistics.mean(x for x,y in down) if len(down)>10 else 0.0
    dvar=sum((y-dx)**2 for x,y in down)
    dbeta=sum((x-dy)*(y-dx) for x,y in down)/dvar if dvar>1e-12 else beta
    btc7=math.log(b0/b7)
    raw_resid[s]=math.log(a0/a7)-beta*btc7
    # Fraction of the last 14 completed daily residual returns that were positive.
    pos=0; n=0
    for d in range(14):
     x=asof-d*DAY; xp=x-DAY
     ap,aprev=close_at(s,x),close_at(s,xp)
     bp,bprev=close_at("BTCUSDT",x),close_at("BTCUSDT",xp)
     if None not in (ap,aprev,bp,bprev) and min(ap,aprev,bp,bprev)>0:
      ar=math.log(ap/aprev); br=math.log(bp/bprev)
      consistency_beta=beta
      pos += (ar-consistency_beta*br)>0; n+=1
    if n>=12:
     consistency[s]=pos/n
     downside_beta[s]=dbeta
   common=set(raw_resid)&set(consistency)&set(downside_beta)
   if len(common)>=10:
    r={s:raw_resid[s] for s in common}; c={s:consistency[s] for s in common}; d={s:downside_beta[s] for s in common}
    zr,zc,zd=zscores(r),zscores(c),zscores(d)
    # The simulator maps low scores to long and high scores to short; negate
    # the composite so high-quality factor ranks become the long leg.
    scores={s:-(zr[s]+0.5*zc[s]-0.5*zd[s]) for s in sorted(common)}
    schedules.append({"timestamp":available,"scores":scores})
    diagnostics.append({"available_from_utc":dt.datetime.fromtimestamp(available/1000,dt.timezone.utc).isoformat(),
     "eligible_symbols":len(common),"factor_means":{"residual_momentum_7d":statistics.mean(r.values()),
     "residual_trend_consistency_14d":statistics.mean(c.values()),"downside_beta_30d":statistics.mean(d.values())}})
  day+=dt.timedelta(days=1)
 if len(schedules)<600: raise RuntimeError(f"insufficient factor schedule: {len(schedules)} days")
 return schedules,diagnostics

def main():
 started=time.time()
 months=list(sim.months_between("2024-11","2026-10"))
 data={};errors={}
 with cf.ThreadPoolExecutor(max_workers=8) as pool:
  futures={pool.submit(sim.load_symbol,s,months,ROOT/"market"):s for s in SYMBOLS}
  for i,f in enumerate(cf.as_completed(futures),1):
   s=futures[f]
   try:
    _,fund,marks=f.result();cov=coverage(fund,marks)
    if not cov["passed"]:raise RuntimeError("coverage gate failed: "+json.dumps(cov))
    data[s]={"fund":fund,"marks":marks}
    print("LOADED",s,"funding",len(fund),"marks",len(marks),flush=True)
   except Exception as e:errors[s]=repr(e)
   print("PROGRESS",i,"/",len(SYMBOLS),flush=True)
 if errors or set(data)!=set(SYMBOLS):raise RuntimeError("incomplete fixed-13 data: "+json.dumps(errors))
 data={s:data[s] for s in SYMBOLS}
 scores,diag=factor_schedule(data)
 first,last=int(START.timestamp()*1000),int(END.timestamp()*1000)
 period=(first,last)
 common=dict(lev=3.0,fee_bp=5,slip_bp=2,lookback_days=7,rebalance_days=7,
  regime_policy=POLICY,positions_per_side=2,sideways_action="hold",stop_loss_roe=60,take_profit_roe=10)
 control=sim.run(data,period,**common)
 candidate=sim.run(data,period,factor_rank_schedule=scores,**common)
 c=control["end_equity_usdt"];e=candidate["end_equity_usdt"]
 comparison={"final_equity_delta_usdt":round(e-c,6),
 "net_return_delta_pp":round(candidate["net_return_pct"]-control["net_return_pct"],4),
 "max_drawdown_improvement_pp":round(candidate["max_drawdown_pct"]-control["max_drawdown_pct"],4),
 "passes_higher_return_gate":e>c,
 "passes_lower_drawdown_gate":candidate["max_drawdown_pct"]>control["max_drawdown_pct"],
 "passes_both_gates":e>c and candidate["max_drawdown_pct"]>control["max_drawdown_pct"]}
 report={"experiment":"EXP-118 multi-factor relative-strength ranking",
 "period_utc":{"start":START.isoformat(),"end_exclusive":END.isoformat(),"days":(END-START).days},
 "universe":SYMBOLS,"initial_equity_usdt":INITIAL,
 "parameters":{"leverage":3.0,"SL_ROE_pct":60,"TP_ROE_pct":10,"commission_bp_one_way":5,
 "slippage_bp_one_way":2,"positions_per_side":2,"regime_policy":POLICY,
 "rebalance_days":7,"signal_refresh":"Daily at 00:00 UTC using completed 23:00 UTC close; applied only at later funding/rebalance events.",
 "factor_definition":{"residual_momentum_7d":"7-day log return minus 30-day OLS BTC beta times BTC 7-day log return.",
 "residual_trend_consistency_14d":"Fraction of last 14 completed daily residual returns above zero, using the same trailing beta.",
 "downside_beta_30d":"OLS beta estimated only on hourly observations when BTC hourly return is negative.",
 "composite":"Cross-sectional z(residual_momentum_7d) + 0.5*z(residual_trend_consistency_14d) - 0.5*z(downside_beta_30d).",
 "portfolio":"Highest composite scores long; lowest composite scores short; 2 positions per side.",
 "not_used":"No funding, volume/liquidity, raw volatility, or standalone price-momentum ranking in the candidate score."}},
 "data_coverage":{s:coverage(data[s]["fund"],data[s]["marks"]) for s in SYMBOLS},
 "factor_signal_summary":{"daily_score_updates":len(scores),"min_eligible_symbols":min(x["eligible_symbols"] for x in diag),
 "max_eligible_symbols":max(x["eligible_symbols"] for x in diag)},
 "control":control,"candidate":candidate,"matched_comparison":comparison,
 "factor_diagnostics":diag,
 "limitations":["In-sample historical replay, not live trading or proof of future profitability.",
 "Hourly mark OHLC and static margin/liquidation assumptions approximate rather than reproduce Binance's exact liquidation engine.",
 "Fixed-13 survivorship and historical contract-eligibility bias remain.",
 "Factor weights are a single pre-registered hypothesis; no parameter search was performed."]}
 OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(report,indent=2),encoding="utf-8")
 print("CONTROL",json.dumps({k:control.get(k) for k in ("end_equity_usdt","net_return_pct","max_drawdown_pct","liquidated")}),flush=True)
 print("CANDIDATE",json.dumps({k:candidate.get(k) for k in ("end_equity_usdt","net_return_pct","max_drawdown_pct","liquidated")}),flush=True)
 print("COMPARISON",json.dumps(comparison),flush=True)
 print("REPORT",OUT,flush=True)
if __name__=="__main__":main()
