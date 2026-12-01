#!/usr/bin/env python3
"""EXP-120: audit/replay of the public mom2 + breakout + volume ensemble."""
from __future__ import annotations
import concurrent.futures as cf
import datetime as dt
import csv, io, json, math, statistics, time, urllib.parse, urllib.request, zipfile
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp118_peak_simulator as sim

SYMBOLS=["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
HOUR=3_600_000; FOUR_H=4*HOUR; DAY=24*HOUR
DATA_START=dt.datetime(2024,11,1,tzinfo=dt.timezone.utc)
IS_START=dt.datetime(2024,12,1,tzinfo=dt.timezone.utc)
IS_END=dt.datetime(2025,12,30,0,0,tzinfo=dt.timezone.utc)
OOS_START=dt.datetime(2026,1,1,tzinfo=dt.timezone.utc)
OOS_END=dt.datetime(2026,6,12,23,0,tzinfo=dt.timezone.utc)
OUT=Path("research-results/exp120_mom2_ensemble_fixed13.json")
ROOT=Path("research-output/exp120-cache")
MARGIN_PER_TRADE=5.0
RISK_FRACTION=.05
FEE=.0005
SLIP=.0002
MMR=.005
LIQ_FEE=.01

def ms(x): return int(x.timestamp()*1000)

def fetch_4h(symbol,months,start_ms,end_ms):
    rows=[]
    for mo in months:
        fn=f"{symbol}-4h-{mo}.zip"
        fp=ROOT/"cache"/symbol/"klines4h"/fn
        url=f"https://data.binance.vision/data/futures/um/monthly/klines/{symbol}/4h/{fn}"
        sim.download(url,fp)
        with zipfile.ZipFile(fp) as z:
            if z.testzip() is not None:raise RuntimeError("corrupt 4h archive "+str(fp))
            name=next(n for n in z.namelist() if n.endswith(".csv"))
            with io.TextIOWrapper(z.open(name),encoding="utf-8-sig",newline="") as f:
                for r in csv.reader(f):
                    try:
                        t=int(float(r[0]))
                        if start_ms<=t<end_ms:
                            rows.append({"t":t,"o":float(r[1]),"h":float(r[2]),"l":float(r[3]),"c":float(r[4]),"v":float(r[5])})
                    except (ValueError,IndexError):pass
    unique={r["t"]:r for r in rows}
    return [unique[t] for t in sorted(unique)]

def tr_atr(bars,i,n=20):
    vals=[]
    for j in range(max(1,i-n+1),i+1):
        b=bars[j]; p=bars[j-1]["c"]
        vals.append(max(b["h"]-b["l"],abs(b["h"]-p),abs(b["l"]-p)))
    return sum(vals)/len(vals) if vals else 0.0

def regime(bars,i):
    if i<30:return "sideways"
    closes=[x["c"] for x in bars[i-30:i+1]]
    a=sum(closes[-20:])/20
    b=sum(closes[-30:-10])/20
    slope=(a-b)/b*100 if b else 0
    return "bull" if slope>2 else ("bear" if slope<-2 else "sideways")

def signals(bars,i):
    out=[]
    if i>=2:
        if bars[i]["c"]<bars[i-1]["c"]<bars[i-2]["c"]:out.append(("short","mom"))
        if bars[i]["c"]>bars[i-1]["c"]>bars[i-2]["c"]:out.append(("long","mom"))
    if i>=11:
        hi=max(x["h"] for x in bars[i-10:i]); lo=min(x["l"] for x in bars[i-10:i])
        if bars[i]["c"]>hi and bars[i-1]["c"]<=hi:out.append(("long","brk"))
        if bars[i]["c"]<lo and bars[i-1]["c"]>=lo:out.append(("short","brk"))
    if i>=20:
        av=sum(x["v"] for x in bars[i-20:i])/20
        if av>0 and bars[i]["v"]>av*2.5:
            if bars[i]["c"]<bars[i]["o"]:out.append(("short","vol"))
            if bars[i]["c"]>bars[i]["o"]:out.append(("long","vol"))
    return out

def outcome_trade(symbol,bars,i,side,atr,lev,funds,marks,end_t):
    if i+1>=len(bars) or atr<=0:return None
    entry_raw=bars[i+1]["o"]
    entry_actual=entry_raw*(1+SLIP if side=="long" else 1-SLIP)
    qty=(MARGIN_PER_TRADE*lev)/entry_actual*(1 if side=="long" else -1)
    stop=entry_actual-atr*1.5 if side=="long" else entry_actual+atr*1.5
    target=entry_actual+atr*2 if side=="long" else entry_actual-atr*2
    exit_raw=None; exit_t=None; reason=None
    for j in range(i+1,min(i+1+12,len(bars))):
        if bars[j]["t"]>=end_t:break
        b=bars[j]
        sh=(b["l"]<=stop) if side=="long" else (b["h"]>=stop)
        th=(b["h"]>=target) if side=="long" else (b["l"]<=target)
        if sh:exit_raw=stop;exit_t=b["t"];reason="stop";break
        if th:exit_raw=target;exit_t=b["t"];reason="target";break
    if exit_raw is None:
        j=i+12
        if j>=len(bars) or bars[j]["t"]>=end_t:return None
        exit_raw=bars[j]["c"];exit_t=bars[j]["t"];reason="time"
    exit_actual=exit_raw*(1-SLIP if side=="long" else 1+SLIP)
    entry_fee=abs(qty*entry_actual)*FEE;exit_fee=abs(qty*exit_actual)*FEE
    slip_cost=abs(qty*(entry_actual-entry_raw))+abs(qty*(exit_actual-exit_raw))
    price_pnl=qty*(exit_raw-entry_raw)
    fpnl=0.0
    for t,rate in funds.items():
        if bars[i+1]["t"]<t<=exit_t:
            mark=marks.get(t)
            if mark:fpnl+=-qty*mark[3]*rate
    net=price_pnl-entry_fee-exit_fee-slip_cost+fpnl
    return {"net":net,"count":1,"reason":reason,"exit_t":exit_t}

def learn_filter(data,funds,marks,lev):
    allow={}
    lo,hi=ms(IS_START),ms(IS_END)
    for s in SYMBOLS:
        bars=[b for b in data[s] if lo<=b["t"]<=hi]
        # Keep pre-IS bars for warm-up, but only learn from IS signal timestamps.
        allbars=data[s]
        first=next((i for i,b in enumerate(allbars) if b["t"]>=lo),None)
        if first is None:continue
        stats={}
        i=max(30,first)
        while i<len(allbars)-1 and allbars[i]["t"]<=hi:
            sigs=signals(allbars,i)
            if sigs:
                r=regime(allbars,i); atr=tr_atr(allbars,i)
                if atr>0:
                    for side,kind in sigs:
                        result=outcome_trade(s,allbars,i,side,atr,lev,funds[s],marks[s],ms(OOS_START))
                        if result:
                            k=side+"_"+kind
                            z=stats.setdefault((r,k),{"pnl":0.0,"count":0})
                            z["pnl"]+=result["net"];z["count"]+=1
            i+=1
        allow[s]=stats
    return allow

def candidate_run(data,funds,marks,lev,allow=None):
    first,last=ms(OOS_START),ms(OOS_END)+HOUR
    bars={s:data[s] for s in SYMBOLS}
    # Signal generated at a completed 4h candle; enter at the next 4h open.
    entries={}
    for s in SYMBOLS:
        arr=bars[s]
        for i in range(30,len(arr)-1):
            t=arr[i+1]["t"]
            if not(first<=t<last):continue
            sigs=signals(arr,i)
            if not sigs:continue
            r=regime(arr,i);atr=tr_atr(arr,i)
            if atr<=0:continue
            chosen=None
            for side,kind in sigs:
                if allow is None:
                    chosen=(side,kind);break
                st=allow.get(s,{}).get((r,side+"_"+kind),{"pnl":0,"count":0})
                if st["count"]>=2 and st["pnl"]>1:
                    chosen=(side,kind);break
            if chosen:entries.setdefault(t,[]).append((s,chosen[0],chosen[1],arr[i+1]["o"],atr))
    times=sorted(t for t in set(x for s in SYMBOLS for x in marks[s]) if first<=t<last)
    cash=100.0;peak=100.0;maxdd=0.0;positions={};trades=[]
    fees=slippage=funding_pnl=price_pnl=0.0;liquidations=0;skipped_margin=0
    for t in times:
        # Funding applies to positions already open at the settlement timestamp.
        for s,p in list(positions.items()):
            if t in funds[s] and t in marks[s]:
                cf=-p["qty"]*marks[s][t][3]*funds[s][t]
                cash+=cf;funding_pnl+=cf;p["funding"]+=cf
        # Enter at the next 4h candle open; margin is $5 per position, notional=$5*leverage.
        for s,side,kind,raw,atr in entries.get(t,[]):
            if s in positions:continue
            equity=cash+sum(p["qty"]*(marks[z].get(t,(0,0,0,p["entry_actual"]))[3]-p["entry_actual"]) for z,p in positions.items())
            margin_used=sum(p["margin"] for p in positions.values())
            if margin_used+MARGIN_PER_TRADE>max(0,equity):skipped_margin+=1;continue
            actual=raw*(1+SLIP if side=="long" else 1-SLIP)
            qty=(MARGIN_PER_TRADE*lev)/actual*(1 if side=="long" else -1)
            stop=actual-atr*1.5 if side=="long" else actual+atr*1.5
            target=actual+atr*2 if side=="long" else actual-atr*2
            fee=abs(qty*actual)*FEE;slip=abs(qty*(actual-raw))
            cash-=fee;fees+=fee;slippage+=slip
            positions[s]={"side":side,"kind":kind,"qty":qty,"entry_raw":raw,"entry_actual":actual,"entry_t":t,
              "stop":stop,"target":target,"margin":MARGIN_PER_TRADE,"funding":0.0,"entry_fee":fee,"entry_slip":slip}
        # Adverse mark-to-market before exits, including all simultaneously held positions.
        adverse_equity=cash;isolated_liqs=[]
        for s,p in positions.items():
            b=marks[s].get(t)
            if not b:continue
            adverse=b[2] if p["qty"]>0 else b[1]
            adverse_equity+=p["qty"]*(adverse-p["entry_actual"])
            notional=abs(p["qty"]*adverse)
            if p["margin"]+p["qty"]*(adverse-p["entry_actual"])<=notional*MMR:
                isolated_liqs.append((s,adverse))
        peak=max(peak,cash+sum(p["qty"]*(marks[s].get(t,(0,0,0,p["entry_actual"]))[3]-p["entry_actual"]) for s,p in positions.items()))
        if peak>0:maxdd=min(maxdd,(adverse_equity/peak-1)*100)
        # Liquidation takes priority over stop/target.
        for s,raw in isolated_liqs:
            if s not in positions:continue
            p=positions.pop(s);q=p["qty"];fill=raw*(1-SLIP if q>0 else 1+SLIP)
            pnl=q*(fill-p["entry_actual"]);liqfee=abs(q*fill)*LIQ_FEE
            fee=abs(q*fill)*FEE;slip=abs(q*(fill-raw))
            cash+=pnl-fee-liqfee;price_pnl+=q*(raw-p["entry_raw"]);fees+=fee+liqfee;slippage+=slip
            liquidations+=1;trades.append({"symbol":s,"side":p["side"],"signal":p["kind"],"exit":"liquidation","pnl":pnl-fee-liqfee-p["entry_fee"]+p["funding"]})
        # Stops/targets/time exits use hourly mark OHLC; stop wins ambiguous bars.
        for s,p in list(positions.items()):
            b=marks[s].get(t)
            if not b:continue
            o,h,l,c=b;side=p["side"]
            sh=(l<=p["stop"]) if side=="long" else (h>=p["stop"])
            th=(h>=p["target"]) if side=="long" else (l<=p["target"])
            reason=None;raw=None
            if sh:reason="stop";raw=p["stop"]
            elif th:reason="target";raw=p["target"]
            elif t>=p["entry_t"]+12*FOUR_H:reason="time";raw=c
            if reason:
                q=p["qty"];fill=raw*(1-SLIP if q>0 else 1+SLIP)
                pnl=q*(fill-p["entry_actual"]);fee=abs(q*fill)*FEE;slip=abs(q*(fill-raw))
                cash+=pnl-fee;price_pnl+=q*(raw-p["entry_raw"]);fees+=fee;slippage+=slip
                trades.append({"symbol":s,"side":side,"signal":p["kind"],"exit":reason,
                  "pnl":pnl-fee-p["entry_fee"]+p["funding"]})
                del positions[s]
        # End-of-hour adverse equity already counted; close equity updates peak.
        close_eq=cash+sum(p["qty"]*(marks[s].get(t,(0,0,0,p["entry_actual"]))[3]-p["entry_actual"]) for s,p in positions.items())
        peak=max(peak,close_eq)
        if peak>0:maxdd=min(maxdd,(adverse_equity/peak-1)*100)
        if close_eq<=0:break
    # Mark open positions to final close; do not pretend they were closed.
    last_time=times[-1] if times else first
    unrealized=sum(p["qty"]*(marks[s].get(last_time,(0,0,0,p["entry_actual"]))[3]-p["entry_actual"]) for s,p in positions.items())
    unrealized_gross=sum(p["qty"]*(marks[s].get(last_time,(0,0,0,p["entry_raw"]))[3]-p["entry_raw"]) for s,p in positions.items())
    final=cash+unrealized
    reconciled=100.0+price_pnl+unrealized_gross+funding_pnl-fees-slippage
    return {"final_equity_usdt":round(final,6),"net_return_pct":round((final/100-1)*100,4),
      "max_drawdown_pct":round(maxdd,4),"completed_trades":len(trades),"open_positions_end":len(positions),
      "liquidations":liquidations,"margin_skips":skipped_margin,"fees_usdt":round(fees,6),
      "slippage_usdt":round(slippage,6),"funding_pnl_usdt":round(funding_pnl,6),
      "price_pnl_usdt":round(price_pnl,6),"unrealized_pnl_usdt":round(unrealized,6),"unrealized_gross_price_pnl_usdt":round(unrealized_gross,6),"accounting_reconciliation_delta_usdt":round(final-reconciled,8),
      "counts_by_exit":{k:sum(x["exit"]==k for x in trades) for k in ("stop","target","time","liquidation")},
      "trade_sample":trades[:30]}

def main():
    months=list(sim.months_between("2024-11","2026-06"))
    market={};funds={};marks={};errors={}
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        fut={pool.submit(sim.load_symbol,s,months,ROOT/"market"):s for s in SYMBOLS}
        for f in cf.as_completed(fut):
            s=fut[f]
            try:
                _,fund,mark=f.result();funds[s]=fund;marks[s]=mark
                print("MARK_LOADED",s,len(mark),len(fund),flush=True)
            except Exception as e:errors[s]=repr(e)
    if errors:raise RuntimeError("mark/funding download errors: "+json.dumps(errors))
    with cf.ThreadPoolExecutor(max_workers=6) as pool:
        fut={pool.submit(fetch_4h,s,months,ms(DATA_START),ms(OOS_END)+FOUR_H):s for s in SYMBOLS}
        for f in cf.as_completed(fut):
            s=fut[f]
            try:market[s]=f.result();print("4H_LOADED",s,len(market[s]),flush=True)
            except Exception as e:errors[s]=repr(e)
    if errors or set(market)!=set(SYMBOLS):raise RuntimeError("incomplete data: "+json.dumps(errors))
    # Coverage gate over the actual OOS window.
    first,last=ms(OOS_START),ms(OOS_END)+HOUR
    coverage={}
    expected=(last-first)//HOUR
    for s in SYMBOLS:
        mt=[t for t in marks[s] if first<=t<last]
        ft=[t for t in funds[s] if first<=t<last]
        diffs=[b-a for a,b in zip(sorted(ft),sorted(ft)[1:]) if b>a]
        interval=statistics.median(diffs) if diffs else 0
        fcover=len(ft)/(round((last-first)/interval) if interval else 1)
        mcover=len(mt)/expected
        gap=max(diffs)/interval if diffs and interval else 999
        coverage[s]={"mark_coverage_pct":round(mcover*100,4),"funding_coverage_pct":round(fcover*100,4),
          "funding_events":len(ft),"max_gap_multiple":round(gap,4),
          "passed":mcover>=.99 and fcover>=.99 and gap<=2.01}
    if not all(x["passed"] for x in coverage.values()):raise RuntimeError("coverage gate failed: "+json.dumps(coverage))
    # Rebuild matched MEAFLOW72 control on exactly the OOS dates and fixed-13 universe.
    payload={s:{"fund":funds[s],"marks":marks[s]} for s in SYMBOLS}
    policy={"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}
    control=sim.run(payload,(first,last),lev=3.0,fee_bp=5,slip_bp=2,lookback_days=7,
      rebalance_days=7,regime_policy=policy,positions_per_side=2,sideways_action="hold",
      stop_loss_roe=60,take_profit_roe=10)
    filters={str(l):learn_filter(market,funds,marks,l) for l in (1.0,3.0,15.0)}
    results={}
    for lev in (1.0,3.0,15.0):
        results[f"{lev:g}x_filtered"]=candidate_run(market,funds,marks,lev,filters[str(lev)])
    results["15x_unfiltered"]=candidate_run(market,funds,marks,15.0,None)
    report={"experiment":"EXP-120 public mom2+breakout+volume ensemble, fixed-13",
      "source_repository":"https://github.com/serranomonandrei-cmyk/crypto-trading-bot",
      "source_strategy_commit":"master as inspected; original mom2_lev.py; README/CHANGELOG claim 15x",
      "periods":{"training_start":IS_START.isoformat(),"training_end":IS_END.isoformat(),
        "oos_start":OOS_START.isoformat(),"oos_end":OOS_END.isoformat(),"oos_days":(OOS_END-OOS_START).days},
      "universe":SYMBOLS,"initial_equity_usdt":100.0,
      "source_rules":{"signals":"2 consecutive closes momentum; 10-bar breakout; volume >2.5x prior 20-bar average with directional candle",
        "exits":"1.5x ATR stop; 2x ATR target; max 12 four-hour bars",
        "learned_filter":"per symbol x regime x direction/signal; training net PnL >1 USDT and at least 2 training trades",
        "source_sizing":"5% of initial balance as isolated margin per trade, multiplied by leverage; fixed notional, no compounding"},
      "audit_adjustments":{"lookahead":"ATR uses only completed signal candle; source scripts used next candle OHLC in ATR calculation",
        "costs":"5bp taker fee + 2bp adverse slippage per side; funding cashflows included",
        "risk":"5 USDT initial margin per position; one position per symbol; available-margin check; isolated liquidation at 0.5% maintenance plus 1% liquidation fee",
        "drawdown":"hourly adverse mark OHLC, not closed-trade-only drawdown",
        "execution":"signals on completed 4h candles, entry at next 4h open; stop wins ambiguous hourly mark candle"},
      "data_coverage":coverage,"matched_control":control,"candidate_results":results,
      "acceptance":{"must_beat_control_on_final_equity_and_hourly_adverse_mark_drawdown":True,
        "candidate_15x_filtered_passes_both":results["15x_filtered"]["final_equity_usdt"]>control["end_equity_usdt"] and results["15x_filtered"]["max_drawdown_pct"]>control["max_drawdown_pct"]},
      "limitations":["This is a six-month chronological OOS replay, not a live trading result.",
        "Only the fixed-13 subset is tested; source repo's 49-symbol results are not transferable.",
        "4h signal candles are Binance USD-M contract OHLCV; adverse DD and funding use Binance Vision mark prices.",
        "Liquidation is an isolated-margin approximation, not Binance's exact tiered maintenance-margin engine.",
        "Training filter is fitted only on 2024-12 to 2025-12; no OOS labels are used.",
        "Open positions at period end are marked to last observed hourly close and disclosed separately."]}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("CONTROL",json.dumps({k:control.get(k) for k in ("end_equity_usdt","net_return_pct","max_drawdown_pct","liquidated")}),flush=True)
    for k,v in results.items():print("CANDIDATE",k,json.dumps({x:v.get(x) for x in ("final_equity_usdt","net_return_pct","max_drawdown_pct","completed_trades","liquidations")}),flush=True)
    print("REPORT",OUT,flush=True)

if __name__=="__main__":main()
