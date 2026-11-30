#!/usr/bin/env python3
"""EXP-073: unsigned log mean price-volume factor, 8-hour cross-sectional portfolios."""
import concurrent.futures as cf
import csv, datetime as dt, io, json, math, time, urllib.request, zipfile
from pathlib import Path
from datetime import timezone

import funding_carry_liquidation_causal as meaflow
import exp071_spot_perp_basis as basis

START=dt.datetime(2026,8,3,tzinfo=timezone.utc)
WARM=START-dt.timedelta(days=28)
END=dt.datetime(2026,11,1,tzinfo=timezone.utc)
HOUR=3600000
EIGHT=8*HOUR
SYMBOLS=basis.symbols()
FEE=.0005
SLIP=.0002
MMR=.005
LIQ_FEE=.01
LOOKBACKS=(1,7,28)
BASE="https://data.binance.vision/data/futures/um/monthly"

def months():
    d=WARM.date().replace(day=1)
    last=(END-dt.timedelta(days=1)).date().replace(day=1)
    while d<=last:
        yield d.strftime("%Y-%m")
        d=d.replace(year=d.year+1,month=1) if d.month==12 else d.replace(month=d.month+1)

def load_trade_1h(sym,months,root):
    out={}
    for mo in months:
        fn=f"{sym}-1h-{mo}.zip"
        path=root/"cache"/sym/"trade"/fn
        meaflow.verified_download(f"{BASE}/klines/{sym}/1h/{fn}",path)
        z=zipfile.ZipFile(path)
        if z.testzip() is not None: raise RuntimeError(f"corrupt archive {path}")
        name=next(n for n in z.namelist() if n.endswith(".csv"))
        with z.open(name) as raw:
            for row in csv.reader(io.TextIOWrapper(raw,encoding="utf-8-sig")):
                try:
                    ts=int(float(row[0]))
                    if ts>=int(WARM.timestamp()*1000)-EIGHT and ts<int(END.timestamp()*1000):
                        vals=tuple(float(row[i]) for i in (1,2,3,4,5))
                        if all(math.isfinite(x) for x in vals) and vals[0]>0 and vals[4]>=0:
                            out[ts]=vals
                except (ValueError,IndexError): pass
        z.close()
    return out

def build_8h(trade):
    bars={}
    for s,rows in trade.items():
        groups={}
        for ts,v in rows.items():
            bucket=(ts//EIGHT)*EIGHT
            groups.setdefault(bucket,[]).append((ts,v))
        for bucket,items in groups.items():
            items.sort()
            # Require all eight hourly candles: no partial/incomplete 8h bar.
            if len(items)!=8 or [x[0] for x in items] != [bucket+i*HOUR for i in range(8)]:
                continue
            close=items[-1][1][3]
            basevol=sum(x[1][4] for x in items)
            if close>0 and basevol>0:
                bars.setdefault(s,{})[bucket+EIGHT]=(close,basevol)
    return bars

def make_targets(bars,lookback_ms):
    # Feature at t uses only fully completed 8h bars ending at or before t.
    # log(mean(close_8h * base_volume_8h)) over previous L calendar days.
    targets={}; diagnostics=[]
    t=int(START.timestamp()*1000)
    stop=int(END.timestamp()*1000)
    while t<stop:
        scores={}
        for s in sorted(bars):
            vals=[p*v for end,(p,v) in bars[s].items() if t-lookback_ms<end<=t]
            if len(vals)==lookback_ms//EIGHT and all(x>0 for x in vals):
                scores[s]=math.log(sum(vals)/len(vals))
        if len(scores)<10:
            diagnostics.append({"timestamp":t,"eligible":len(scores),"status":"insufficient_universe"})
            targets[t]={}
        else:
            ranked=sorted(scores,key=lambda s:(scores[s],s))
            # np.array_split-equivalent deterministic quintiles, low to high.
            q=[ranked[i*len(ranked)//5:(i+1)*len(ranked)//5] for i in range(5)]
            targets[t]={"q1":q[0],"q4":q[3],"q5":q[4]}
            diagnostics.append({"timestamp":t,"eligible":len(scores),"q1":q[0],"q4":q[3],"q5":q[4],"status":"ok"})
        t+=EIGHT
    return targets,diagnostics

def replay_variant(label,targets,marks,funding):
    first=int(WARM.timestamp()*1000); last=int(END.timestamp()*1000)
    times=list(range(first,last,HOUR))
    equity=peak=100.; maxdd=0.; qty={s:0. for s in SYMBOLS}
    fees=slippage=pricep=fundingp=turnover=liqfee=0.
    liquidated=False; liqtime=None; rebalances=0; missing=[]
    fidx={s:sorted(funding[s]) for s in SYMBOLS}
    fpos={s:0 for s in SYMBOLS}
    for t in times:
        # All instruments must have aligned hourly mark OHLC for this comparison.
        px={}
        for s in SYMBOLS:
            bar=marks[s].get(t)
            if bar is None:
                if any(qty.values()): missing.append({"timestamp":t,"symbol":s,"reason":"missing_mark"})
                continue
            px[s]=bar
        if len(px)!=len(SYMBOLS):
            if any(qty.values()): raise RuntimeError("missing mark data while portfolio is open: "+str(missing[-3:]))
            continue
        # Open-to-open gap from previous hour close for existing positions.
        if t>first:
            prev_t=t-HOUR
            gap=0.
            for s,q in qty.items():
                if q:
                    prev=marks[s][prev_t][3]
                    gap+=q*(px[s][0]-prev)
            equity+=gap; pricep+=gap
        # Funding at settlement timestamps is charged before a same-time rebalance.
        for s in SYMBOLS:
            arr=fidx[s]; j=fpos[s]
            while j<len(arr) and arr[j]<t: j+=1
            while j<len(arr) and arr[j]==t:
                rate=funding[s][arr[j]]
                cash=-qty[s]*px[s][0]*rate
                equity+=cash; fundingp+=cash
                j+=1
            fpos[s]=j
        # Adverse mark DD from current open over the current hourly candle.
        adverse_eq=equity; gross_adverse=0.
        for s,q in qty.items():
            if q:
                adverse=px[s][2] if q>0 else px[s][1]
                adverse_eq+=q*(adverse-px[s][0])
                gross_adverse+=abs(q*adverse)
        peak=max(peak,equity)
        maxdd=min(maxdd,(adverse_eq/peak-1)*100 if peak else -100.)
        if gross_adverse and adverse_eq<=gross_adverse*(MMR+LIQ_FEE):
            liqfee=min(max(0.,adverse_eq),gross_adverse*LIQ_FEE)
            equity=max(0.,adverse_eq-liqfee); liquidated=True; liqtime=t; break
        # Hour close-to-close PnL.
        step=sum(q*(px[s][3]-px[s][0]) for s,q in qty.items() if q)
        equity+=step; pricep+=step
        # Rebalance every 8 hours using the just-completed bars and enter at next boundary open.
        if (t+HOUR)%EIGHT==0:
            boundary=t+HOUR
            target_info=targets.get(boundary)
            if target_info is not None:
                if label.endswith("q5"):
                    longs=target_info.get("q1",[]); shorts=target_info.get("q5",[])
                else:
                    longs=target_info.get("q1",[]); shorts=target_info.get("q4",[])
                new={s:0. for s in SYMBOLS}
                if longs and shorts:
                    long_leg=max(0.,equity)*.5/len(longs)
                    short_leg=max(0.,equity)*.5/len(shorts)
                    for s in longs:new[s]=long_leg/px[s][3]
                    for s in shorts:new[s]=-short_leg/px[s][3]
                tr=sum(abs((new[s]-qty[s])*px[s][3]) for s in SYMBOLS)
                fee=tr*FEE; slip=tr*SLIP
                equity-=fee+slip; fees+=fee; slippage+=slip; turnover+=tr
                qty=new; rebalances+=1
        peak=max(peak,equity)
        maxdd=min(maxdd,(equity/peak-1)*100 if peak else -100.)
        if equity<=0:
            equity=0.; liquidated=True; liqtime=t; break
    # Close all open positions at final mark close and charge exit cost.
    if not liquidated:
        last_t=times[-1]
        gross=sum(abs(q*marks[s][last_t][3]) for s,q in qty.items())
        fees+=gross*FEE; slippage+=gross*SLIP; equity-=gross*(FEE+SLIP)
    residual=equity-(100+pricep+fundingp-fees-slippage-liqfee)
    return {"label":label,"final_equity_usdt":equity,"net_return_pct":(equity/100-1)*100,
        "max_drawdown_hourly_adverse_mark_pct":max(-100.,maxdd),"rebalances":rebalances,
        "turnover_usdt":turnover,"commission_usdt":fees,"slippage_usdt":slippage,
        "price_pnl_usdt":pricep,"funding_pnl_usdt":fundingp,"liquidated_proxy":liquidated,
        "liquidation_time_ms":liqtime,"liquidation_fee_proxy_usdt":liqfee,
        "accounting_residual_usdt":residual,"missing_data":missing[:10]}

def main():
    root=Path("research-output")
    mos=list(months())
    loaded={}
    with cf.ThreadPoolExecutor(max_workers=16) as pool:
        jobs={pool.submit(meaflow.load_symbol,s,mos,root):s for s in SYMBOLS}
        for f in cf.as_completed(jobs):
            s=f.result()[0]
            _,fund,marks=f.result()
            loaded[s]={"fund":fund,"marks":marks}
    trades={}
    with cf.ThreadPoolExecutor(max_workers=16) as pool:
        jobs={pool.submit(load_trade_1h,s,mos,root):s for s in SYMBOLS}
        for f in cf.as_completed(jobs): trades[jobs[f]]=f.result()
    bars=build_8h(trades)
    marks={s:loaded[s]["marks"] for s in SYMBOLS}
    funding={s:loaded[s]["fund"] for s in SYMBOLS}
    results={}
    diagnostics={}
    for L in LOOKBACKS:
        targets,diag=make_targets(bars,L*24*HOUR)
        diagnostics[str(L)]={"intervals":len(diag),"valid":sum(x["status"]=="ok" for x in diag),
            "min_eligible":min(x["eligible"] for x in diag),"max_eligible":max(x["eligible"] for x in diag)}
        results[str(L)]={}
        for q in ("q5","q4"):
            label=f"PV_{L}d_{q}"
            results[str(L)][q]=replay_variant(label,targets,marks,funding)
    # Frozen MEAFLOW72 comparator, scored from the same 90-day window after a flat warm-up.
    start_ms=int(START.timestamp()*1000); end_ms=int(END.timestamp()*1000)
    meaflow_result=meaflow.run(loaded,(int(WARM.timestamp()*1000),end_ms),
        lev=1.,fee_bp=5,slip_bp=2,lookback_days=7,rebalance_days=7,tail_fraction=.20,
        regime_threshold_pct=5.,regime_policy={"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"},
        sideways_action="hold")
    out={"experiment":"EXP-073","period_start_utc":START.isoformat(),"period_end_exclusive_utc":END.isoformat(),
        "warmup_days":28,"initial_equity_usdt":100.,"symbols":SYMBOLS,
        "feature":"log(mean(close_8h * base_volume_8h)) over prior L completed days; 8h bars require all eight hourly bars; signal uses bars ending <= rebalance timestamp",
        "lookbacks_days":LOOKBACKS,"portfolio":"q1 low-PV long 0.5x gross + q5 or q4 short 0.5x gross; equal-weight within legs; 8-hour rebalance",
        "costs":{"commission_per_side_bps":5,"slippage_per_side_bps":2},
        "meaflow72":{"final_equity_usdt":meaflow_result["end_equity_usdt"],"net_return_pct":meaflow_result["net_return_pct"],
            "max_drawdown_pct":meaflow_result["max_drawdown_pct"],"rebalances":meaflow_result["rebalance_count"],
            "liquidated_proxy":meaflow_result["liquidated"],"price_pnl_usdt":meaflow_result["price_pnl_usdt"],
            "funding_pnl_usdt":meaflow_result["funding_pnl_usdt"],"fees_usdt":meaflow_result["trading_fees_usdt"],
            "slippage_usdt":meaflow_result["slippage_usdt"]},
        "candidate_results":results,"coverage":diagnostics,
        "caveats":["13 symbols yield only 2-3 instruments per quintile; this is a coarse proxy for the paper's broader universe.",
            "Feature uses 8h close multiplied by summed base volume as an operational proxy for the paper's eight-hour price times volume.",
            "Price PnL uses hourly mark-price open/close for both candidate and MEAFLOW72 comparator; hourly adverse mark extremes for candidate DD. The frozen MEAFLOW72 engine's own mark-price accounting is used for its DD.",
            "Funding is applied at exact settlement timestamps before same-time 8h rebalance.",
            "Static maintenance-margin and liquidation-fee assumptions are proxies, not Binance's exact cross-margin engine.",
            "Single historical 90-day window is in-sample, not pristine forward OOS. No promotion is permitted."])
    Path("research-results").mkdir(exist_ok=True)
    Path("research-results/exp073_unsigned_price_volume.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
    print(json.dumps(out,indent=2),flush=True)
    if any(x["valid"]<260 for x in diagnostics.values()): raise SystemExit("insufficient valid 8h cross-sections")
    if any(abs(results[str(L)][q]["accounting_residual_usdt"])>.05 for L in LOOKBACKS for q in ("q5","q4")):
        raise SystemExit("candidate accounting reconciliation failed")
if __name__=="__main__":main()
