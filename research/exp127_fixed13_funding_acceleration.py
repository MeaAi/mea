#!/usr/bin/env python3
"""EXP-127: fixed13 drawdown-triggered gross exposure throttle versus fixed 3x control."""
from __future__ import annotations
import concurrent.futures as cf
import datetime as dt
import inspect, json, statistics, time
from pathlib import Path
import exp121_peak_simulator as sim

START=dt.datetime(2024,12,1,tzinfo=dt.timezone.utc)
END=dt.datetime(2026,11,1,tzinfo=dt.timezone.utc)
SYMBOLS=["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
FEE_BP=5
SLIP_BP=2
ROOT=Path("research-output/exp127-fixed13-cache")
OUT=Path("research-results/exp127_fixed13_funding_acceleration.json")
POLICY={"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}

def install_split_sizing_and_accounting():
    source=inspect.getsource(sim.run)
    old_block="""     leg=max(0.,equity)*lev*(.5 if active_mode=='both' else 1.0)
     if active_mode in ('both','long_only'):
      for s in longs:target[s]=leg/k/px[s]
     if active_mode in ('both','short_only'):
      for s in shorts:target[s]=-leg/k/px[s]"""
    new_block="""     dd_pct=max(0.,(peak-equity)/peak*100) if peak>0 else 0.
     throttle=1.0
     if DRAWDOWN_THROTTLE:
      if dd_pct>=50.: throttle=0.40
      elif dd_pct>=40.: throttle=0.65
      elif dd_pct>=30.: throttle=0.85
     gross=max(0.,equity)*lev*throttle
     leg=gross*(.5 if active_mode=='both' else 1.0)
     if active_mode in ('both','long_only'):
      for s in longs:target[s]=leg/k/px[s]
     if active_mode in ('both','short_only'):
      for s in shorts:target[s]=-leg/k/px[s]"""
    liq_old="if worst<=notion*(mmr+liq_fee):\n     equity=max(0.,worst-notion*liq_fee);liquidated=True"
    liq_new="""if worst<=notion*(mmr+liq_fee):
     book_before=100.+price_pnl+funding_pnl-fee_total-slip_total-liquidation_fee_total+liquidation_adjustment_total
     raw_after_fee=worst-notion*liq_fee
     equity=max(0.,raw_after_fee)
     price_pnl+=worst-book_before
     liquidation_fee_total+=notion*liq_fee
     liquidation_adjustment_total+=equity-raw_after_fee
     liquidated=True"""
    dd_old="maxdd=min(maxdd,(worst/peak-1)*100 if peak else -100)"
    dd_new="maxdd=min(maxdd,(max(0.,worst)/peak-1)*100 if peak else -100)"
    init_old="fee_total=slip_total=price_pnl=funding_pnl=0.; liquidated=False; liq_time=None; liq_equity=None; last_regime=None"
    init_new="fee_total=slip_total=price_pnl=funding_pnl=0.; liquidation_fee_total=liquidation_adjustment_total=0.; liquidated=False; liq_time=None; liq_equity=None; last_regime=None"
    ret_old='"trading_fees_usdt":round(fee_total,6),"slippage_usdt":round(slip_total,6),'
    ret_new='"trading_fees_usdt":round(fee_total,6),"slippage_usdt":round(slip_total,6),"liquidation_fee_usdt":round(liquidation_fee_total,6),"liquidation_adjustment_usdt":round(liquidation_adjustment_total,6),'
    for before,after in ((old_block,new_block),(liq_old,liq_new),(dd_old,dd_new),(init_old,init_new),(ret_old,ret_new)):
        if source.count(before)!=1:
            raise RuntimeError("Patch anchor count mismatch; refusing simulation: "+before[:100])
        source=source.replace(before,after)
    acceleration_block="""    if signal_mode=='funding':"""
    acceleration_replacement="""    if signal_mode=='funding_acceleration':
     recent=[r for et,r in data[s][\"fund\"].items() if t-lookback_days*DAY<et<=t]
     previous=[r for et,r in data[s][\"fund\"].items() if t-2*lookback_days*DAY<et<=t-lookback_days*DAY]
     if len(recent)>=12 and len(previous)>=12 and s in px:
      scores[s]=sum(recent)-sum(previous)
    elif signal_mode=='funding':"""
    if source.count(acceleration_block)!=1:
        raise RuntimeError("Funding-signal patch anchor mismatch; refusing replay")
    source=source.replace(acceleration_block,acceleration_replacement)
    exec(compile(source,inspect.getsourcefile(sim.run) or "<exp123-simulator>","exec"),sim.__dict__)
    return {"bull_split":"long=share of fixed total gross, short=remaining gross",
            "bear_policy":"short-only receives the full unchanged gross target",
            "liquidation_accounting":"separate liquidation fee and equity-floor adjustment; adverse equity floored at zero"}

def coverage(funding,marks):
    first,last=int(START.timestamp()*1000),int(END.timestamp()*1000)
    expected=(last-first)//3600000
    mark_count=sum(first<=t<last for t in marks)
    ft=sorted(t for t in funding if first<=t<last)
    diffs=[b-a for a,b in zip(ft,ft[1:]) if b>a]
    if not diffs:return {"passed":False,"reason":"no_funding_events"}
    interval=statistics.median(diffs)
    expected_f=round((last-first)/interval)
    mark_ratio=mark_count/expected
    funding_ratio=len(ft)/expected_f if expected_f else 0
    gap=max(diffs)/interval
    return {"passed":mark_ratio>=.99 and funding_ratio>=.99 and gap<=2.01,
            "mark_coverage_pct":round(mark_ratio*100,4),"funding_count":len(ft),
            "funding_coverage_pct":round(funding_ratio*100,4),
            "funding_interval_hours":round(interval/3600000,4),
            "max_funding_gap_multiple":round(gap,4)}

def summary(x):
    keys=("end_equity_usdt","net_return_pct","max_drawdown_pct","peak_equity_usdt",
          "peak_timestamp_utc","max_drawdown_timestamp_utc","rebalance_count",
          "stop_loss_exits","take_profit_exits","liquidated","liquidation_time_utc",
          "price_pnl_usdt","funding_pnl_usdt","trading_fees_usdt","slippage_usdt",
          "liquidation_fee_usdt","liquidation_adjustment_usdt","hourly_adverse_checks")
    return {k:x.get(k) for k in keys}

DRAWDOWN_THROTTLE=False

def main():
    started=time.time()
    patch_audit=install_split_sizing_and_accounting()
    months=list(sim.months_between("2024-11","2026-10"))
    data={};errors={};cov={}
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        futures={pool.submit(sim.load_symbol,s,months,ROOT/"market"):s for s in SYMBOLS}
        for n,f in enumerate(cf.as_completed(futures),1):
            symbol=futures[f]
            try:
                _,fund,marks=f.result()
                cov[symbol]=coverage(fund,marks)
                if not cov[symbol]["passed"]:raise RuntimeError("coverage gate failed: "+json.dumps(cov[symbol]))
                data[symbol]={"fund":fund,"marks":marks}
                print("LOADED",symbol,json.dumps(cov[symbol]),flush=True)
            except Exception as e:errors[symbol]=repr(e)
            print("PROGRESS",n,"/",len(SYMBOLS),flush=True)
    if errors or set(data)!=set(SYMBOLS):
        raise RuntimeError("incomplete or invalid data; refusing replay: "+json.dumps(errors))
    data={s:data[s] for s in SYMBOLS}
    period=(int(START.timestamp()*1000),int(END.timestamp()*1000)-1)
    common=dict(lev=3.0,fee_bp=FEE_BP,slip_bp=SLIP_BP,regime_policy=POLICY,
        sideways_action="hold",stop_loss_roe=60.0,take_profit_roe=10.0,
        positions_per_side=2,trade_universe=SYMBOLS,lookback_days=7,rebalance_days=7,
         )
    sim.DRAWDOWN_THROTTLE=False
    control=sim.run(data,period,**common)
    sim.DRAWDOWN_THROTTLE=False
    candidate=sim.run(data,period,signal_mode="funding_acceleration",**common)
    c=control["end_equity_usdt"];b=candidate["end_equity_usdt"]
    cdd=control["max_drawdown_pct"];bdd=candidate["max_drawdown_pct"]
    comparison={"final_equity_delta_usdt":round(b-c,6),
        "net_return_delta_pp":round(candidate["net_return_pct"]-control["net_return_pct"],4),
        "max_drawdown_improvement_pp":round(bdd-cdd,4),
        "higher_return_gate":candidate["net_return_pct"]>control["net_return_pct"],
        "lower_drawdown_gate":bdd>cdd,
        "dual_gate":candidate["net_return_pct"]>control["net_return_pct"] and bdd>cdd}
    control_recon=100+control["price_pnl_usdt"]+control["funding_pnl_usdt"]-control["trading_fees_usdt"]-control["slippage_usdt"]-control.get("liquidation_fee_usdt",0)+control.get("liquidation_adjustment_usdt",0)-c
    candidate_recon=100+candidate["price_pnl_usdt"]+candidate["funding_pnl_usdt"]-candidate["trading_fees_usdt"]-candidate["slippage_usdt"]-candidate.get("liquidation_fee_usdt",0)+candidate.get("liquidation_adjustment_usdt",0)-b
    baseline={"final_equity_usdt":332.779336,"net_return_pct":232.7793,"max_drawdown_pct":-68.9805}
    baseline_reproduction={"final_equity_delta_usdt":round(c-baseline["final_equity_usdt"],6),
        "net_return_delta_pp":round(control["net_return_pct"]-baseline["net_return_pct"],4),
        "max_drawdown_delta_pp":round(cdd-baseline["max_drawdown_pct"],4),
        "passed":abs(c-baseline["final_equity_usdt"])<0.02 and abs(control["net_return_pct"]-baseline["net_return_pct"])<0.02 and abs(cdd-baseline["max_drawdown_pct"])<0.02}
    report={"experiment":"EXP-127 fixed13 7-day funding acceleration rank vs funding-level rank",
        "branch":"research/exp127-funding-acceleration",
        "period_utc":{"start":START.isoformat(),"end_exclusive":END.isoformat(),"calendar_days":(END-START).days},
        "initial_equity_usdt":100.0,"universe":SYMBOLS,
        "settings":{"gross_leverage_total":3.0,
            "control_signal":"7-day sum funding level; lowest ranks long, highest ranks short",
            "candidate_signal":"7-day sum change vs preceding 7-day sum; lowest acceleration ranks long, highest ranks short",
            "bear":"short-only uses full 3x gross for both",
            "positions_per_side":2,"lookback_days":7,"rebalance_days":7,
            "sl_roe_pct":60,"tp_roe_pct":10,"regime_policy":POLICY,
            "sideways_action":"hold","commission_bp_one_way":FEE_BP,
            "slippage_bp_one_way":SLIP_BP,"funding_cashflows":True},
        "signal_patch_audit":{"candidate":"recent 7-day sum funding minus prior 7-day sum; both windows strictly end at rebalance timestamp"}, "patch_audit":patch_audit,"coverage":cov,
        "control_3x_funding_rank":control,"candidate_funding_acceleration":candidate,
        "comparison":comparison,"baseline_reproduction_vs_EXP113":baseline_reproduction,
        "accounting_reconciliation":{"control_delta_usdt":round(control_recon,8),
            "candidate_delta_usdt":round(candidate_recon,8)},
        "limitations":["Historical in-sample replay, not live trading.",
            "Hourly mark OHLC and static maintenance/liquidation assumptions approximate Binance's margin engine.",
            "Fixed-13 survivorship and historical contract-eligibility bias remain.",
            "Candidate funding acceleration score uses only two completed windows ending no later than rebalance timestamp; bear remains short-only and sideways holds existing positions."],
        "runtime_seconds":round(time.time()-started,2)}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("CONTROL_3X_FUNDING_LEVEL",json.dumps(summary(control)),flush=True)
    print("CANDIDATE_FUNDING_ACCELERATION",json.dumps(summary(candidate)),flush=True)
    print("COMPARISON",json.dumps(comparison),flush=True)
    print("BASELINE_REPRODUCTION",json.dumps(baseline_reproduction),flush=True)
    print("ACCOUNTING",json.dumps(report["accounting_reconciliation"]),flush=True)
    print("REPORT",OUT,flush=True)

if __name__=="__main__":main()

# Trigger EXP-127 replay after workflow registration.
