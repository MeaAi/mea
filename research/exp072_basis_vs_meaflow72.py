#!/usr/bin/env python3
"""EXP-072: matched 90-day comparison of EXP-071 basis vs frozen MEAFLOW72."""
import concurrent.futures as cf
import datetime as dt
import json
from pathlib import Path
from datetime import timezone

import funding_carry_liquidation_causal as meaflow
import exp071_spot_perp_basis as basis

START=dt.date(2026,8,3)
WARMUP_START=dt.date(2026,7,27)
END=dt.date(2026,10,31)
SYMBOLS=basis.symbols()
POLICY={"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}
FEE_BP=5
SLIP_BP=2

def ms(day):
    return int(dt.datetime.combine(day,dt.time(),tzinfo=timezone.utc).timestamp()*1000)

def load_all():
    months=list(meaflow.months_between("2026-06","2026-10"))
    data={}
    errors={}
    with cf.ThreadPoolExecutor(max_workers=12) as pool:
        jobs={pool.submit(meaflow.load_symbol,s,months,Path("research-output")):s for s in SYMBOLS}
        for f in cf.as_completed(jobs):
            s=jobs[f]
            try:
                _,fund,marks=f.result()
                data[s]={"fund":fund,"marks":marks}
            except Exception as e:
                errors[s]=repr(e)
    if len(data)!=len(SYMBOLS):
        raise RuntimeError("Incomplete symbol data: "+json.dumps(errors))
    daily={}
    spot={}
    with cf.ThreadPoolExecutor(max_workers=12) as pool:
        jobs={pool.submit(basis.load_daily,s):("perp",s) for s in SYMBOLS}
        jobs.update({pool.submit(basis.load_spot_daily,s):("spot",s) for s in SYMBOLS})
        for f in cf.as_completed(jobs):
            kind,s=jobs[f]
            try:
                value=f.result()
                if kind=="perp": daily[s]=value
                else:
                    spot[s],failures=value
                    if failures: errors["spot_"+s]=failures[:3]
            except Exception as e:
                errors[kind+"_"+s]=repr(e)
    if len(daily)!=len(SYMBOLS) or len(spot)!=len(SYMBOLS):
        raise RuntimeError("Incomplete spot/perpetual daily data: "+json.dumps(errors))
    return data,daily,spot,errors

def main():
    data,daily,spot,errors=load_all()
    days=[]
    d=START
    while d<=END:
        days.append(d)
        d+=dt.timedelta(days=1)
    targets={}
    rank_diag=[]
    for day in days:
        candidate,_,diag=basis.make_ranks(daily,spot,day)
        targets[day]=candidate
        rank_diag.append({"date":day.isoformat(),**diag})
    # Same 13 symbols, 100 USDT, 1x gross, 5bp fee + 2bp slippage per side.
    # Mark-price OHLC is used for BOTH strategies' PnL and adverse-mark DD.
    marks={s:data[s]["marks"] for s in SYMBOLS}
    funding={s:sorted(data[s]["fund"].items()) for s in SYMBOLS}
    basis_result=basis.replay("EXP071_basis_high_long_low_short",targets,daily,marks,marks,funding)
    # Include a 7-day flat warm-up before the 90-day scoring window so MEAFLOW72
    # can calculate its 7-day funding rank and establish its first portfolio on Aug 3.
    meaflow_result=meaflow.run(
        data,(ms(WARMUP_START),ms(END+dt.timedelta(days=1))),
        lev=1.0,fee_bp=FEE_BP,slip_bp=SLIP_BP,
        lookback_days=7,rebalance_days=7,tail_fraction=.20,
        regime_threshold_pct=5.0,regime_policy=POLICY,sideways_action="hold"
    )
    result={
        "experiment":"EXP-072",
        "period_start":START.isoformat(),
        "period_end":END.isoformat(),
        "warmup_start":WARMUP_START.isoformat(),
        "initial_equity_usdt":100.0,
        "symbols":SYMBOLS,
        "costs":{"commission_per_side_bps":FEE_BP,"slippage_per_side_bps":SLIP_BP},
        "exposure":"1.0x gross for both; MEAFLOW72 is regime-dependent (bull both legs, bear short-only, sideways holds existing book); basis is 0.5x long + 0.5x short daily.",
        "common_price_source":"Binance USD-M hourly markPriceKlines for PnL and adverse-mark drawdown in both portfolios.",
        "meaflow72":{"final_equity_usdt":meaflow_result["end_equity_usdt"],
            "net_return_pct":meaflow_result["net_return_pct"],
            "max_drawdown_pct":meaflow_result["max_drawdown_pct"],
            "rebalances":meaflow_result["rebalance_count"],
            "liquidated_proxy":meaflow_result["liquidated"],
            "price_pnl_usdt":meaflow_result["price_pnl_usdt"],
            "funding_pnl_usdt":meaflow_result["funding_pnl_usdt"],
            "fees_usdt":meaflow_result["trading_fees_usdt"],
            "slippage_usdt":meaflow_result["slippage_usdt"],
            "regime_attribution":meaflow_result["market_regime_attribution"]},
        "basis":{"final_equity_usdt":basis_result["final_equity_usdt"],
            "net_return_pct":basis_result["net_return_pct"],
            "max_drawdown_pct":basis_result["max_drawdown_hourly_adverse_mark_pct"],
            "rebalances":basis_result["rebalances"],
            "liquidated_proxy":basis_result["liquidated_proxy"],
            "price_pnl_usdt":basis_result["price_pnl_usdt"],
            "funding_pnl_usdt":basis_result["funding_pnl_usdt"],
            "fees_usdt":basis_result["commission_usdt"],
            "slippage_usdt":basis_result["slippage_usdt"],
            "regime_attribution":basis_result["regime_attribution"]},
        "basis_minus_meaflow72":{
            "final_equity_usdt":basis_result["final_equity_usdt"]-meaflow_result["end_equity_usdt"],
            "net_return_percentage_points":basis_result["net_return_pct"]-meaflow_result["net_return_pct"],
            "max_drawdown_percentage_points":basis_result["max_drawdown_hourly_adverse_mark_pct"]-meaflow_result["max_drawdown_pct"]},
        "strict_dual_gate_pass":(
            basis_result["final_equity_usdt"]>meaflow_result["end_equity_usdt"] and
            basis_result["max_drawdown_hourly_adverse_mark_pct"]>meaflow_result["max_drawdown_pct"]),
        "basis_accounting_residual_usdt":basis_result["accounting_residual_usdt"],
        "data_errors":errors,
        "basis_rank_diagnostics":rank_diag,
        "comparison_caveats":[
            "Both strategies use the same symbol universe, start capital, leverage, fee/slippage assumptions and hourly mark-price OHLC for PnL/DD.",
            "MEAFLOW72 is evaluated with the frozen 7-day funding-rank/7-day rebalance regime policy; basis rebalances daily.",
            "The MEAFLOW72 engine applies funding at funding timestamps before a same-timestamp rebalance; EXP071 hourly replay applies funding within its hourly interval. Treat small event-boundary differences as a model limitation.",
            "MEAFLOW72 warm-up starts flat on 2026-07-27 and can first rebalance after its 7-day lookback; the scored basis window starts 2026-08-03.",
            "Hourly OHLC cannot reconstruct intrahour fills/order; maintenance margin and liquidation fee are simplified proxies, not Binance's exact liquidation engine.",
            "This is a single 90-day historical comparison, not pristine forward OOS. No promotion is permitted from this result alone."
        ]
    }
    Path("research-results").mkdir(exist_ok=True)
    Path("research-results/exp072_basis_vs_meaflow72.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result,indent=2),flush=True)
    # EXP-071 rebalances daily; frozen MEAFLOW72 rebalances weekly and/or on regime transitions.
    if basis_result["rebalances"]<80 or meaflow_result["rebalance_count"]<10:
        raise SystemExit("insufficient completed rebalances for the strategy-specific cadence")
    if abs(basis_result["accounting_residual_usdt"])>.02:
        raise SystemExit("basis accounting reconciliation failed")
    if abs(meaflow_result["end_equity_usdt"]-(100+meaflow_result["price_pnl_usdt"]+meaflow_result["funding_pnl_usdt"]-meaflow_result["trading_fees_usdt"]-meaflow_result["slippage_usdt"]))>.02:
        raise SystemExit("MEAFLOW72 accounting reconciliation failed")

if __name__=="__main__":
    main()
