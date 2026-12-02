#!/usr/bin/env python3
"""EXP-122: EXP-121 daily reversal replay with 3x notional per individual position."""
from __future__ import annotations
import concurrent.futures as cf
import datetime as dt
import inspect, json, math, statistics, time
from pathlib import Path
import exp121_peak_simulator as sim

START=dt.datetime(2024,12,1,tzinfo=dt.timezone.utc)
END=dt.datetime(2026,11,1,tzinfo=dt.timezone.utc)
SYMBOLS=["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
INITIAL=100.0
POSITION_LEVERAGE=3.0
MARGIN_LEVERAGE=3.0
SL=60.0; TP=10.0; FEE_BP=5; SLIP_BP=2; POSITIONS_PER_SIDE=2
POLICY={"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}
ROOT=Path("research-output/exp122-fixed13-cache")
OUT=Path("research-results/exp122_fixed13_3x_per_position.json")

def install_per_position_sizing():
    source=inspect.getsource(sim.run)
    old="leg=max(0.,equity)*lev*(.5 if active_mode=='both' else 1.0)"
    new="leg=max(0.,equity)*3.0*int(positions_per_side)"
    liq_old="if worst<=notion*(mmr+liq_fee):\\n     equity=max(0.,worst-notion*liq_fee);liquidated=True"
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
    checks=[(old,new),(liq_old,liq_new),(dd_old,dd_new),(init_old,init_new),(ret_old,ret_new)]
    patched=source
    for before,after in checks:
        if patched.count(before)!=1:
            raise RuntimeError("Expected exactly one simulator expression; refusing to patch: "+before[:90])
        patched=patched.replace(before,after)
    exec(compile(patched,inspect.getsourcefile(sim.run) or "<exp122-simulator>", "exec"),sim.__dict__)
    return {"position_sizing":new,"liquidation_accounting":"book adverse mark PnL and liquidation fee separately; record equity-floor adjustment",
            "drawdown_floor":"adverse equity is clamped at zero; maximum drawdown cannot be below -100%."}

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

def compact(v):
    keys=["end_equity_usdt","net_return_pct","max_drawdown_pct","rebalance_count",
          "stop_loss_exits","take_profit_exits","liquidated","liquidation_time_utc",
          "price_pnl_usdt","funding_pnl_usdt","trading_fees_usdt","slippage_usdt","liquidation_fee_usdt","liquidation_adjustment_usdt",
          "hourly_adverse_checks"]
    return {k:v.get(k) for k in keys}

def main():
    started=time.time()
    sizing_patch=install_per_position_sizing()
    months=list(sim.months_between("2024-11","2026-10"))
    data={}; errors={}; cov={}
    print("EXP-122 loading fixed-13 Binance Vision data",flush=True)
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
    if errors or set(data)!=set(SYMBOLS):
        raise RuntimeError("incomplete dataset; refusing to simulate: "+json.dumps(errors))
    data={s:data[s] for s in SYMBOLS}
    period=(int(START.timestamp()*1000),int(END.timestamp()*1000)-1)
    common=dict(lev=MARGIN_LEVERAGE,fee_bp=FEE_BP,slip_bp=SLIP_BP,regime_policy=POLICY,
      sideways_action="hold",stop_loss_roe=SL,take_profit_roe=TP,
      positions_per_side=POSITIONS_PER_SIDE,trade_universe=SYMBOLS,lookback_days=7,rebalance_days=1)
    control=sim.run(data,period,**common,signal_mode="funding")
    candidate=sim.run(data,period,**common,signal_mode="daily_return")
    comp={
      "final_equity_delta_usdt":round(candidate["end_equity_usdt"]-control["end_equity_usdt"],6),
      "net_return_delta_pp":round(candidate["net_return_pct"]-control["net_return_pct"],4),
      "max_dd_improvement_pp":round(candidate["max_drawdown_pct"]-control["max_drawdown_pct"],4),
      "higher_return_gate":candidate["net_return_pct"]>control["net_return_pct"],
      "lower_drawdown_gate":candidate["max_drawdown_pct"]>control["max_drawdown_pct"],
      "dual_gate":candidate["net_return_pct"]>control["net_return_pct"] and candidate["max_drawdown_pct"]>control["max_drawdown_pct"]}
    report={
      "experiment":"EXP-122 fixed13; 3x notional per individual selected position; daily reversal vs funding-rank control",
      "branch":"research/exp122-fixed13-3x-per-position",
      "period_utc":{"start":START.isoformat(),"end_exclusive":END.isoformat(),"calendar_days":(END-START).days},
      "initial_equity_usdt":INITIAL,"universe":SYMBOLS,
      "position_leverage":POSITION_LEVERAGE,"margin_leverage_for_ROE_accounting":MARGIN_LEVERAGE,
      "gross_exposure_definition":"Each selected coin position is 3x current portfolio equity notional. With 2 long + 2 short positions in bull: 12x total gross (6x long + 6x short). With 2 shorts only in bear: 6x total gross. Sideways holds existing positions; unknown is flat.",
      "candidate_signal":"At each UTC daily rebalance, rank the 13 symbols by previous completed UTC daily mark-price return; short the two highest gainers and long the two lowest losers. No look-ahead.",
      "control_signal":"Same schedule and sizing, ranked by trailing 7-day cumulative funding score; long two lowest funding and short two highest.",
      "shared_settings":{"rebalance_days":1,"positions_per_side":2,"sl_roe_pct":SL,"tp_roe_pct":TP,
        "regime_policy":POLICY,"regime_definition":"Trailing 30-day BTC mark return >+5% bull, <-5% bear, otherwise sideways.",
        "sideways":"hold existing positions, no new exposure","commission_bp_one_way":FEE_BP,
        "slippage_bp_one_way":SLIP_BP,"funding_cashflows":True},
      "sizing_patch_audit":sizing_patch,"coverage_validation":cov,
      "control":control,"candidate":candidate,"comparison":comp,
      "accounting_reconciliation":{
        "control_delta_usdt":round(100+control["price_pnl_usdt"]+control["funding_pnl_usdt"]-control["trading_fees_usdt"]-control["slippage_usdt"]-control["liquidation_fee_usdt"]+control["liquidation_adjustment_usdt"]-control["end_equity_usdt"],8),
        "candidate_delta_usdt":round(100+candidate["price_pnl_usdt"]+candidate["funding_pnl_usdt"]-candidate["trading_fees_usdt"]-candidate["slippage_usdt"]-candidate["liquidation_fee_usdt"]+candidate["liquidation_adjustment_usdt"]-candidate["end_equity_usdt"],8)},
      "limitations":["In-sample historical replay, not live trading.","Hourly OHLC adverse-mark and static maintenance/liquidation assumptions approximate Binance margin engine.",
        "Fixed-13 survivorship and historical contract-eligibility bias remain.","12x gross exposure in bull regime is highly leveraged; no exchange margin-tier/maintenance schedule reconstruction."],
      "runtime_seconds":round(time.time()-started,2)}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("SUMMARY",json.dumps(comp),flush=True)
    print("CONTROL",json.dumps(compact(control)),flush=True)
    print("CANDIDATE",json.dumps(compact(candidate)),flush=True)
    print("ACCOUNTING",json.dumps(report["accounting_reconciliation"]),flush=True)
    print("REPORT",OUT,flush=True)
if __name__=="__main__":main()

# EXP-122 trigger commit: run after workflow registration.
