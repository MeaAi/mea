#!/usr/bin/env python3
"""EXP-119 causal LSOB test on the fixed 13 Binance USD-M perpetuals."""
from __future__ import annotations
import concurrent.futures as cf
import datetime as dt
import json, math, statistics, time
from pathlib import Path
import exp118_peak_simulator as sim

START=dt.datetime(2024,12,1,tzinfo=dt.timezone.utc)
END=dt.datetime(2026,11,1,tzinfo=dt.timezone.utc)
SYMBOLS=["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
POLICY={"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}
HOUR=3_600_000; DAY=24*HOUR
ROOT=Path("research-output/exp119-cache")
OUT=Path("research-results/exp119_lsob_fixed13.json")

def coverage(funding,marks):
 first,last=int(START.timestamp()*1000),int(END.timestamp()*1000)
 expected=(last-first)//HOUR
 mr=sum(first<=t<last for t in marks)/expected
 ft=sorted(t for t in funding if first<=t<last)
 diffs=[b-a for a,b in zip(ft,ft[1:]) if b>a]
 if not diffs:return {"passed":False,"mark_coverage_pct":round(mr*100,4),"funding_count":len(ft)}
 interval=statistics.median(diffs); fr=len(ft)/(round((last-first)/interval))
 gap=max(diffs)/interval
 return {"passed":mr>=.99 and fr>=.99 and gap<=2.01,
 "mark_coverage_pct":round(mr*100,4),"funding_count":len(ft),
 "funding_coverage_pct":round(fr*100,4),"median_funding_interval_hours":round(interval/HOUR,4),
 "max_funding_gap_multiple":round(gap,4)}

def pivots(data,left=3,right=3):
 """Pivot flags are computed globally but are only consumed after right bars close."""
 n=len(data); sh=[False]*n; sl=[False]*n
 for p in range(left,n-right):
  hh=[data[j][2] for j in range(p-left,p+right+1)]
  ll=[data[j][3] for j in range(p-left,p+right+1)]
  if data[p][1]==max(hh) and hh.count(data[p][1])==1: sh[p]=True
  if data[p][2]==min(ll) and ll.count(data[p][2])==1: sl[p]=True
 return sh,sl

def make_setup(rows,sh,sl,sweep,known_at):
 """Build only after exactly three post-sweep displacement candles have closed."""
 if sweep<6 or known_at!=sweep+3:return None
 op=[x[1] for x in rows]; hi=[x[2] for x in rows]; lo=[x[3] for x in rows]; cl=[x[4] for x in rows]
 piv_hi=next((p for p in range(sweep-1,max(-1,sweep-101),-1) if sh[p] and p+3<=sweep),None)
 piv_lo=next((p for p in range(sweep-1,max(-1,sweep-101),-1) if sl[p] and p+3<=sweep),None)
 short=None; long=None
 if piv_hi is not None and hi[sweep]>hi[piv_hi]*1.0005 and cl[sweep]<hi[piv_hi]:
  if all(cl[j]<op[j] for j in range(sweep+1,sweep+4)):
   ob=next((j for j in range(sweep,max(-1,sweep-10),-1) if cl[j]>op[j]),None)
   if ob is not None and cl[sweep+3]<lo[ob]:
    entry=lo[ob]; stop=hi[ob]*1.0005
    if stop>entry:
     target=entry-2*(stop-entry)
     if target>0: short={"side":"short","sweep":sweep,"created":known_at,"entry":entry,"stop":stop,"target":target,"ob_high":hi[ob],"ob_low":lo[ob]}
 if piv_lo is not None and lo[sweep]<lo[piv_lo]*.9995 and cl[sweep]>lo[piv_lo]:
  if all(cl[j]>op[j] for j in range(sweep+1,sweep+4)):
   ob=next((j for j in range(sweep,max(-1,sweep-10),-1) if cl[j]<op[j]),None)
   if ob is not None and cl[sweep+3]>hi[ob]:
    entry=hi[ob]; stop=lo[ob]*.9995
    if stop<entry:
     target=entry+2*(entry-stop)
     long={"side":"long","sweep":sweep,"created":known_at,"entry":entry,"stop":stop,"target":target,"ob_high":hi[ob],"ob_low":lo[ob]}
 return short or long

def lsob_run(data,first,last):
 # All symbols are kept in declared order; positions are portfolio-wide capped at 2.
 rows={s:sorted((t,*v) for t,v in data[s]["marks"].items() if first-110*HOUR<=t<last) for s in SYMBOLS}
 maps={s:{r[0]:i for i,r in enumerate(rows[s])} for s in SYMBOLS}
 swing={s:pivots(rows[s]) for s in SYMBOLS}
 funds={s:data[s]["fund"] for s in SYMBOLS}
 times=sorted(set(t for s in SYMBOLS for t in maps[s] if first<=t<last))
 equity=100.0; peak=100.0; maxdd=0.0
 positions={}; pending={}; trades=[]; fees=slippage=funding_pnl=price_pnl=0.0
 counts={"setups":0,"fills":0,"expired":0,"invalidated":0,"stops":0,"targets":0,"liquidations":0}
 last_mark={s:None for s in SYMBOLS}
 for t in times:
  bars={s:rows[s][maps[s][t]][1:] for s in SYMBOLS if t in maps[s]}
  # Update marks and apply scheduled funding to positions carried through settlement.
  for s,b in bars.items(): last_mark[s]=b[3]
  for s in SYMBOLS:
   if s in positions and t in funds[s]:
    p=positions[s]; cf=-p["qty"]*bars[s][3]*funds[s][t]
    equity+=cf; funding_pnl+=cf; p["funding"]+=cf
  # Conservative simultaneous adverse mark; compare to the same 1.5% margin/liquidation proxy.
  worst=equity; notion=0.0
  for s,p in positions.items():
   if s not in bars: continue
   o,h,l,c=bars[s]; adverse=l if p["side"]=="long" else h
   worst+=p["qty"]*(adverse-p["last_mark"]); notion+=abs(p["qty"]*adverse)
  if positions and notion>0 and worst<=notion*.015:
   equity=max(0.0,worst-notion*.01); counts["liquidations"]+=1
   for s,p in list(positions.items()):
    fill=p["last_mark"]*(1-.0002 if p["side"]=="long" else 1+.0002)
    fee=abs(p["qty"]*fill)*.0005; fees+=fee; equity-=fee
    trades.append({"symbol":s,"side":p["side"],"entry_time":p["entry_time"],"exit_time":t,"exit":"liquidation","pnl":p["pnl"]-fee})
   positions.clear(); pending.clear()
  # Manage existing positions. If stop and target both trade in an hourly bar, stop wins.
  for s,p in list(positions.items()):
   if s not in bars: continue
   o,h,l,c=bars[s]; side=p["side"]
   stop_hit=(l<=p["stop"]) if side=="long" else (h>=p["stop"])
   target_hit=(h>=p["target"]) if side=="long" else (l<=p["target"])
   reason=None; raw=None
   if stop_hit: reason="stop"; raw=p["stop"]
   elif target_hit: reason="target"; raw=p["target"]
   if reason:
    fill=raw*(1-.0002 if side=="long" else 1+.0002)
    delta=p["qty"]*(raw-p["last_mark"])
    fee=abs(p["qty"]*fill)*.0005; slip=abs(p["qty"]*(fill-raw))
    pnl=delta-fee-slip
    equity+=pnl; price_pnl+=delta; fees+=fee; slippage+=slip
    trades.append({"symbol":s,"side":side,"entry_time":p["entry_time"],"exit_time":t,"entry":p["entry_actual"],"exit_price":fill,"exit":reason,"gross_pnl":gross,"fees":p["entry_fee"]+fee,"slippage":p["entry_slip"]+slip,"funding":p["funding"],"pnl":p["realized"]+pnl-p["entry_fee"]-p["entry_slip"]+p["funding"]})
    counts["targets" if reason=="target" else "stops"]+=1
    del positions[s]
   else:
    dp=p["qty"]*(c-p["last_mark"]); p["realized"]+=dp; price_pnl+=dp; equity+=dp; p["last_mark"]=c
  # Fill already-confirmed resting limits; signal bar itself cannot fill.
  for s,z in list(pending.items()):
   if s not in bars: continue
   o,h,l,c=bars[s]
   if t<=z["created_time"]: continue
   if (z["side"]=="short" and h>z["sweep_extreme"]) or (z["side"]=="long" and l<z["sweep_extreme"]):
    counts["invalidated"]+=1; del pending[s]; continue
   if (z["side"]=="short" and c>z["ob_high"]) or (z["side"]=="long" and c<z["ob_low"]):
    counts["invalidated"]+=1; del pending[s]; continue
   touched=(h>=z["entry"]) if z["side"]=="short" else (l<=z["entry"])
   if touched and len(positions)<2 and s not in positions:
    risk=max(0,equity)*.02; qty=risk/abs(z["entry"]-z["stop"])
    gross_now=sum(abs(x["qty"]*x["last_mark"]) for x in positions.values())
    cap=max(0,equity*3-gross_now)
    qty=min(qty,cap/z["entry"] if z["entry"] else 0)
    if qty>0:
     side=z["side"]; qty=qty if side=="long" else -qty; actual=z["entry"]*(1+.0002 if side=="long" else 1-.0002)
     notional=abs(qty*actual); fee=notional*.0005; slip=abs(qty)*abs(actual-z["entry"])
     equity-=fee+slip;fees+=fee;slippage+=slip
     positions[s]={"side":side,"qty":qty,"entry":z["entry"],"entry_actual":actual,"stop":z["stop"],"target":z["target"],"last_mark":actual,"entry_time":t,"entry_fee":fee,"entry_slip":slip,"funding":0.0,"realized":0.0}
     counts["fills"]+=1
    del pending[s]
   elif t-z["created_time"]>=24*HOUR:
    counts["expired"]+=1; del pending[s]
  # Hourly adverse mark drawdown on still-open positions.
  adverse_equity=equity; open_notional=0.0
  for s,p in positions.items():
   if s not in bars: continue
   o,h,l,c=bars[s]; adverse=l if p["side"]=="long" else h
   adverse_equity+=p["qty"]*(adverse-p["last_mark"]);open_notional+=abs(p["qty"]*adverse)
  peak=max(peak,equity)
  if peak>0:maxdd=min(maxdd,(adverse_equity/peak-1)*100)
  # Create setups only after the three displacement candles have CLOSED.
  for s in SYMBOLS:
   if s not in bars or s in positions or s in pending: continue
   idx=maps[s][t]; rr=rows[s]; sh,sl=swing[s]
   setup=make_setup(rr,sh,sl,idx-3,idx) if idx>=9 else None
   if setup:
    sweep_row=rr[setup["sweep"]]
    setup.update({"created_time":t,"sweep_extreme":sweep_row[2] if setup["side"]=="short" else sweep_row[3]})
    pending[s]=setup;counts["setups"]+=1
  # Funding/price accounting and equity sanity.
  if equity<=0: equity=0.0; break
 # Mark all remaining positions to last available close and report unrealized separately.
 unrealized=0.0
 for s,p in positions.items():
  if last_mark[s] is not None: unrealized+=p["qty"]*(last_mark[s]-p["entry_actual"])
 final=equity
 # Trade PnL sum is not a complete equity identity while positions remain open; record explicit residual.
 return {"start_equity_usdt":100.0,"end_equity_usdt":round(final,6),
 "net_return_pct":round((final/100-1)*100,4),"max_drawdown_pct":round(maxdd,4),
 "trades":len(trades),"open_positions_at_end":len(positions),"pending_setups_at_end":len(pending),
 "counts":counts,"price_pnl_usdt":round(price_pnl,6),"funding_pnl_usdt":round(funding_pnl,6),
 "fees_usdt":round(fees,6),"slippage_usdt":round(slippage,6),
 "liquidated":counts["liquidations"]>0,"trade_sample":trades[:100],
 "method_note":"Causal LSOB adaptation on Binance USD-M 1h markPriceKlines. Pivots require 3 right bars and are only eligible when confirmed before sweep. Sweep rejection is followed by exactly 3 completed displacement candles; setup becomes active only after their close, with earliest limit fill on the next hour. One open position per symbol, max 2 portfolio positions, 2% equity risk per trade, 3x aggregate notional cap, 2R target, 24h pending expiry. Stop wins if stop and target both touch in one OHLC hour. Entry/exit charge 5bp commission and 2bp adverse slippage; funding cashflows included.",
 "limitations":["Hourly mark OHLC cannot resolve intrabar order; stop-first convention used.",
 "Limit fill is assumed when the zone is touched; historical queue position and maker fill probability are unavailable.",
 "A 3x gross-notional cap and 1.5% maintenance/liquidation proxy are approximations, not Binance's private margin engine.",
 "No parameter optimization was performed; fixed rules were transferred from the public LSOB description/code."]}

def main():
 started=time.time(); months=list(sim.months_between("2024-11","2026-10"))
 data={};errors={}
 with cf.ThreadPoolExecutor(max_workers=8) as pool:
  futures={pool.submit(sim.load_symbol,s,months,ROOT/"market"):s for s in SYMBOLS}
  for i,f in enumerate(cf.as_completed(futures),1):
   s=futures[f]
   try:
    _,fund,marks=f.result(); cov=coverage(fund,marks)
    if not cov["passed"]: raise RuntimeError("coverage gate failed: "+json.dumps(cov))
    data[s]={"fund":fund,"marks":marks}
    print("LOADED",s,"funding",len(fund),"mark_bars",len(marks),flush=True)
   except Exception as e: errors[s]=repr(e)
   print("PROGRESS",i,"/",len(SYMBOLS),flush=True)
 if errors or set(data)!=set(SYMBOLS): raise RuntimeError("incomplete fixed-13 data: "+json.dumps(errors))
 data={s:data[s] for s in SYMBOLS}
 first,last=int(START.timestamp()*1000),int(END.timestamp()*1000)
 period=(first,last)
 common=dict(lev=3.0,fee_bp=5,slip_bp=2,lookback_days=7,rebalance_days=7,
  regime_policy=POLICY,positions_per_side=2,sideways_action="hold",stop_loss_roe=60,take_profit_roe=10)
 control=sim.run(data,period,**common)
 candidate=lsob_run(data,first,last)
 c=control["end_equity_usdt"];e=candidate["end_equity_usdt"]
 comparison={"final_equity_delta_usdt":round(e-c,6),
 "net_return_delta_pp":round(candidate["net_return_pct"]-control["net_return_pct"],4),
 "max_drawdown_improvement_pp":round(candidate["max_drawdown_pct"]-control["max_drawdown_pct"],4),
 "passes_higher_return_gate":e>c,
 "passes_lower_drawdown_gate":candidate["max_drawdown_pct"]>control["max_drawdown_pct"],
 "passes_both_gates":e>c and candidate["max_drawdown_pct"]>control["max_drawdown_pct"]}
 report={"experiment":"EXP-119 causal LSOB fixed-13 test",
 "source_repository":"https://github.com/maxs231/lsob-backtest",
 "source_commit":"710eef5926f9f37f43581b8609c56c8e08f49403",
 "period_utc":{"start":START.isoformat(),"end_exclusive":END.isoformat(),"days":(END-START).days},
 "universe":SYMBOLS,"initial_equity_usdt":100.0,
 "parameters":{"leverage_cap":3.0,"risk_per_trade_pct":2.0,"max_concurrent_positions":2,"rrr":2.0,
 "pending_expiry_hours":24,"commission_bp_per_side":5,"slippage_bp_per_side":2,
 "regime_policy_control":POLICY,"control_SL_ROE_pct":60,"control_TP_ROE_pct":10,
 "control_rebalance_days":7,"control_positions_per_side":2},
 "data_coverage":{s:coverage(data[s]["fund"],data[s]["marks"]) for s in SYMBOLS},
 "control":control,"candidate":candidate,"matched_comparison":comparison,
 "limitations":["In-sample historical replay; not live execution.",
 "Fixed 13 contracts and hourly data have survivorship/listing-history limitations.",
 "The LSOB limit-fill assumption may overstate fills because queue position is unavailable.",
 "Binance hourly mark OHLC is used for signals and execution stress; intrabar ordering remains unknowable.",
 "The control simulator uses the existing EXP-118 fixed-13 baseline engine; its liquidation model is approximate."]}
 OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(report,indent=2),encoding="utf-8")
 print("CONTROL",json.dumps({k:control.get(k) for k in ("end_equity_usdt","net_return_pct","max_drawdown_pct","liquidated")}),flush=True)
 print("LSOB",json.dumps({k:candidate.get(k) for k in ("end_equity_usdt","net_return_pct","max_drawdown_pct","trades","counts","liquidated")}),flush=True)
 print("COMPARISON",json.dumps(comparison),flush=True)
 print("REPORT",OUT,flush=True)
if __name__=="__main__": main()
