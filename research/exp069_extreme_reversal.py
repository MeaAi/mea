#!/usr/bin/env python3
"""EXP-069 single-extreme reversal replay. Isolated research only; not Binance execution engine."""
from __future__ import annotations
import concurrent.futures as cf, csv, datetime as dt, io, json, math, time, urllib.parse, urllib.request, zipfile
from pathlib import Path
from collections import defaultdict

BASE="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
START=dt.date(2026,8,3); END=dt.date(2026,10,31)
INITIAL=100.0; N=1; LEV=1.5; SL_ROE=None; TP_ROE=.30
SL_MOVE=0.0; TP_MOVE=TP_ROE/LEV
FEE=.0005; SLIP=.0002; MMR=.005; LIQ_FEE=.01
CACHE=Path("/tmp/exp069-reversal-cache"); OUT=Path("research-results/exp069_extreme_reversal.json")
STABLE={"USDC","BUSD","TUSD","FDUSD","USDP","DAI","USDE","UST","USTC","EUR","USDS"}

def http(url):
    err=None
    for i in range(4):
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"MEAFLOW-EXP069-REVERSAL/1.0"})
            with urllib.request.urlopen(req,timeout=60) as r:return r.read()
        except Exception as e:
            err=e; time.sleep(i+1)
    raise err

def months():
    d=START.replace(day=1)
    while d<=END.replace(day=1):
        yield d.strftime("%Y-%m")
        d=d.replace(year=d.year+1,month=1) if d.month==12 else d.replace(month=d.month+1)

def archive(key):
    p=CACHE/key.replace("/","__"); p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists(): raw=p.read_bytes()
    else: raw=http(BASE+"/"+key); p.write_bytes(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        n=next((x for x in sorted(z.namelist()) if x.endswith(".csv")),None)
        return [] if not n else list(csv.reader(io.StringIO(z.read(n).decode("utf-8-sig"))))

def symbols():
    import xml.etree.ElementTree as ET
    ns={"s":"http://s3.amazonaws.com/doc/2006-03-01/"}; token=None; out=[]
    while True:
        q={"list-type":"2","prefix":"data/futures/um/monthly/klines/","delimiter":"/","max-keys":"1000"}
        if token:q["continuation-token"]=token
        root=ET.fromstring(http(BASE+"?"+urllib.parse.urlencode(q)))
        for x in root.findall("s:CommonPrefixes/s:Prefix",ns):
            s=x.text.rstrip("/").split("/")[-1]; base=s[:-4] if s.endswith("USDT") else ""
            if base and "_" not in s and base not in STABLE:out.append(s)
        if root.findtext("s:IsTruncated",default="false",namespaces=ns)!="true":break
        token=root.findtext("s:NextContinuationToken",namespaces=ns)
    return sorted(set(out))

def load_daily(s):
    out={}
    for ym in months():
        k=f"data/futures/um/monthly/klines/{s}/1d/{s}-1d-{ym}.zip"
        try: rows=archive(k)
        except Exception: continue
        for r in rows:
            try:
                ts=int(r[0]); day=dt.datetime.fromtimestamp(ts/1000,dt.timezone.utc).date()
                if START-dt.timedelta(days=3)<=day<=END+dt.timedelta(days=1):
                    out[day]=tuple(map(float,r[1:5]))
            except Exception: pass
    return out

def load_hourly(s,kind):
    out={}
    for ym in months():
        k=f"data/futures/um/monthly/{kind}/{s}/1h/{s}-1h-{ym}.zip"
        try: rows=archive(k)
        except Exception: continue
        for r in rows:
            try:
                ts=int(r[0]); day=dt.datetime.fromtimestamp(ts/1000,dt.timezone.utc).date()
                if START<=day<=END:
                    out[ts]=(float(r[1]),float(r[2]),float(r[3]),float(r[4]))
            except Exception: pass
    return out

def load_funding(s):
    out=[]
    for ym in months():
        k=f"data/futures/um/monthly/fundingRate/{s}/{s}-fundingRate-{ym}.zip"
        try: rows=archive(k)
        except Exception: continue
        for r in rows:
            try:
                ts=int(float(r[0])); interval=float(r[1]); rate=float(r[2])
                if interval<=0 or abs(rate)>.05: raise ValueError(f"bad funding row {r[:3]}")
                out.append((ts,rate))
            except (ValueError,IndexError):
                if r and r[0].strip().lower()!="calc_time":raise
    return sorted(set(out))

def linear_pnl(side, notional, entry, previous, current):
    """Signed linear USDT-margined PnL for a price move."""
    if entry <= 0:
        raise ValueError("entry must be positive")
    return notional * ((current-previous) if side > 0 else (previous-current)) / entry

def mark_equity_bounds(start_equity, adverse_delta, favorable_delta, cash_delta=0.0, exit_cost=0.0):
    """Intrahour equity bounds from mark-price extremes, before/after known cash flows."""
    adverse = start_equity + adverse_delta + cash_delta - exit_cost
    favorable = start_equity + favorable_delta + cash_delta
    return adverse, favorable

def pick_extreme_reversal(vals):
    """Return the single most oversold coin to long and most overbought coin to short."""
    if len(vals)<2:
        return [], []
    highest=min(vals,key=lambda z:(-z[1],z[0]))[0]
    lowest=min(vals,key=lambda z:(z[1],z[0]))[0]
    return [lowest], [highest]

def main():
    t0=time.time(); syms=symbols(); print("symbols",len(syms),flush=True)
    daily={}; errors=[]
    with cf.ThreadPoolExecutor(max_workers=32) as ex:
        fs={ex.submit(load_daily,s):s for s in syms}
        for i,f in enumerate(cf.as_completed(fs),1):
            s=fs[f]
            try:
                x=f.result()
                if x:daily[s]=x
            except Exception as e:errors.append({"symbol":s,"error":repr(e)})
            if i%100==0:print("daily",i,flush=True)
    days=[]; d=START
    while d<=END:days.append(d);d+=dt.timedelta(days=1)
    ranks={}; chosen={"BTCUSDT"}
    for day in days:
        p1=day-dt.timedelta(days=1);p2=day-dt.timedelta(days=2); vals=[]
        for s,x in daily.items():
            if p1 in x and p2 in x and day in x and x[p2][3]>0:
                vals.append((s,x[p1][3]/x[p2][3]-1))
        if len(vals)>=2:
            ls,ss=pick_extreme_reversal(vals)
            ranks[day]=(ls,ss);chosen.update(ls+ss)
    chosen=sorted(chosen); print("selected",len(chosen),"rankdays",len(ranks),flush=True)
    hourly={}; mark={}; funding={}
    with cf.ThreadPoolExecutor(max_workers=18) as ex:
        fs={ex.submit(load_hourly,s,"klines"):("trade",s) for s in chosen}
        fs.update({ex.submit(load_hourly,s,"markPriceKlines"):("mark",s) for s in chosen})
        fs.update({ex.submit(load_funding,s):("fund",s) for s in chosen})
        for i,f in enumerate(cf.as_completed(fs),1):
            kind,s=fs[f]
            try:
                x=f.result()
                if kind=="trade":hourly[s]=x
                elif kind=="mark":mark[s]=x
                else:funding[s]=x
            except Exception as e:errors.append({kind+"_symbol":s,"error":repr(e)})
            if i%100==0:print("intraday",i,flush=True)
    equity=INITIAL; peak=INITIAL; maxdd=0.; fee_sum=slip_sum=turnover=fpnl=price_pnl_total=0.
    prev_weights={}; prev_close={}; longp=defaultdict(float);shortp=defaultdict(float)
    sl=tp=ambiguous_funding=events=0; curve=[]; reb=0; liquidated=False;liqday=None;liqfee=0.;loss_beyond_collateral=0.
    fmin=None;fmax=None; held=0
    for day in days:
        if liquidated or equity<=0:break
        if day not in ranks:continue
        ls,ss=ranks[day]; names=ls+ss
        # All selected contracts must have all 24 hourly bars and mark bars for this UTC day.
        stamps=[int(dt.datetime.combine(day,dt.time(),tzinfo=dt.timezone.utc).timestamp()*1000)+h*3600000 for h in range(24)]
        if any(any(t not in hourly.get(s,{}) or t not in mark.get(s,{}) for t in stamps) for s in names):continue
        # Apply overnight gap PnL to the old live portfolio before rebalancing.
        gap=0.
        for s,w in prev_weights.items():
            if s in prev_close and stamps[0] in hourly.get(s,{}):
                op=hourly[s][stamps[0]][0]; gap+=abs(w)*equity*(op/prev_close[s]-1)*(1 if w>0 else -1)
        equity+=gap; price_pnl_total+=gap
        if equity<=0:
            loss_beyond_collateral+=-equity
            equity=0.;liquidated=True;liqday=day.isoformat();break
        target={s:LEV/2 for s in ls};target.update({s:-LEV/2 for s in ss})
        traded=sum(abs(target.get(s,0)-prev_weights.get(s,0))*equity for s in set(target)|set(prev_weights))
        turnover+=traded; c=traded*FEE; z=traded*SLIP;fee_sum+=c;slip_sum+=z;equity-=c+z
        if equity<=0:
            loss_beyond_collateral+=-equity
            equity=0.;liquidated=True;liqday=day.isoformat();break
        # New daily positions enter at the 00:00 UTC trade open; SL/TP reset on each rebalance.
        active={s:{"w":w,"notion":abs(w)*equity,"entry":hourly[s][stamps[0]][0],"prev":hourly[s][stamps[0]][0]} for s,w in target.items()}
        day_exits=set()
        for ts in stamps:
            hour_start_equity=equity
            next_equity_delta=0.; adverse_delta=0.; favorable_delta=0.; funding_delta=0.; price_delta=0.; hour_exits=[]
            for s,pos in list(active.items()):
                w=pos["w"];o,h,l,c=hourly[s][ts]; mo,mh,ml,mc=mark[s][ts]
                entry=pos["entry"]; prev=pos["prev"]; notion=pos["notion"]
                # Trigger on hourly mark-price extremes; fills use trade-price OHLC.
                if w>0:
                    stop=entry*(1-SL_MOVE);take=entry*(1+TP_MOVE)
                    sh=(SL_ROE is not None and ml<=stop);th=mh>=take
                    adverse_px=min(ml,prev)
                    favorable_px=max(mh,prev)
                    adverse_delta+=notion*(adverse_px-prev)/entry
                    favorable_delta+=notion*(favorable_px-prev)/entry
                    if sh or th:
                        if sh:
                            fill=min(o,stop) if o<=stop else stop;sl+=1
                        else:
                            fill=max(o,take) if o>=take else take;tp+=1
                        delta=linear_pnl(1,notion,entry,prev,fill); next_equity_delta+=delta; price_delta+=delta
                        hour_exits.append((s,fill,notion))
                    else:
                        delta=linear_pnl(1,notion,entry,prev,c); next_equity_delta+=delta; price_delta+=delta
                else:
                    stop=entry*(1+SL_MOVE);take=entry*(1-TP_MOVE)
                    sh=(SL_ROE is not None and mh>=stop);th=ml<=take
                    adverse_px=max(mh,prev)
                    favorable_px=min(ml,prev)
                    adverse_delta+=notion*(prev-adverse_px)/entry
                    favorable_delta+=notion*(prev-favorable_px)/entry
                    if sh or th:
                        if sh:
                            fill=max(o,stop) if o>=stop else stop;sl+=1
                        else:
                            fill=min(o,take) if o<=take else take;tp+=1
                        delta=linear_pnl(-1,notion,entry,prev,fill); next_equity_delta+=delta; price_delta+=delta
                        hour_exits.append((s,fill,notion))
                    else:
                        delta=linear_pnl(-1,notion,entry,prev,c); next_equity_delta+=delta; price_delta+=delta
            # Funding events exactly timestamped in this hour. If an exit is triggered
            # in the same hourly candle, ordering is unknowable: skip and flag that event.
            exited={x[0] for x in hour_exits}
            for s,pos in active.items():
                for fts,rate in funding.get(s,[]):
                    if ts<=fts<ts+3600000:
                        if s in exited:
                            ambiguous_funding+=1;continue
                        cash=(-1 if pos["w"]>0 else 1)*pos["notion"]*rate
                        next_equity_delta+=cash;funding_delta+=cash;fpnl+=cash;events+=1
                        fmin=rate if fmin is None else min(fmin,rate);fmax=rate if fmax is None else max(fmax,rate)
            # Costs on stop/target exits; use the executed notional once.
            exit_cost=sum(n*(FEE+SLIP) for _,_,n in hour_exits)
            next_equity_delta-=exit_cost
            fee_sum+=sum(n*FEE for _,_,n in hour_exits);slip_sum+=sum(n*SLIP for _,_,n in hour_exits)
            adverse_equity,favorable_equity=mark_equity_bounds(
                hour_start_equity,adverse_delta,favorable_delta,funding_delta,exit_cost)
            gross=sum(p["notion"] for s,p in active.items() if s not in exited)
            close_equity=hour_start_equity+next_equity_delta
            # Conservative hourly liquidation proxy: adverse mark extremes can
            # trigger liquidation before the hourly close is reached.
            liquidation_equity=min(adverse_equity,close_equity)
            if gross>0 and liquidation_equity<=gross*MMR:
                liqfee=min(max(0.,liquidation_equity),gross*LIQ_FEE)
                raw_liquidation_equity=liquidation_equity-liqfee
                if raw_liquidation_equity<0:
                    loss_beyond_collateral+=-raw_liquidation_equity
                equity=max(0.,raw_liquidation_equity)
                price_pnl_total+=adverse_delta if adverse_equity<=close_equity else price_delta
                liquidated=True;liqday=day.isoformat()
            else:
                equity=close_equity
                price_pnl_total+=price_delta
            peak=max(peak,equity,favorable_equity)
            if peak>0:maxdd=min(maxdd,max(0.,adverse_equity)/peak-1)
            for s,fill,n in hour_exits:
                p=active[s];ret=(fill-p["entry"])/p["entry"] if p["w"]>0 else (p["entry"]-fill)/p["entry"]
                (longp if p["w"]>0 else shortp)[s]+=n*ret
                del active[s];day_exits.add(s)
            for s,p in active.items():p["prev"]=hourly[s][ts][3]
            if liquidated:break
        prev_weights={s:p["w"] for s,p in active.items()}
        prev_close={s:p["prev"] for s,p in active.items()}
        held+=len(target);reb+=1
        curve.append({"date":day.isoformat(),"equity":round(equity,10),"active_positions":len(active)})
    # End-of-test close costs.
    if prev_weights and equity>0:
        n=sum(abs(w)*equity for w in prev_weights.values());fee_sum+=n*FEE;slip_sum+=n*SLIP;equity-=n*(FEE+SLIP)
    btc=daily.get("BTCUSDT",{});bd=sorted(x for x in btc if START<=x<=END)
    btc_final=INITIAL*btc[bd[-1]][3]/btc[bd[0]][0] if len(bd)>1 else None
    result={"experiment":"EXP-069-EXTREME-REVERSAL","status":"completed" if reb else "insufficient_data",
      "period_start":START.isoformat(),"period_end":END.isoformat(),"initial_equity_usdt":INITIAL,
      "final_equity_usdt":max(0.,equity),"net_return_pct":(max(0.,equity)/INITIAL-1)*100,
      "max_drawdown_hourly_adverse_mark_pct":maxdd*100,"drawdown_frequency":"hourly mark-price adverse extremes",
      "signal":"daily #1 gainer SHORT; daily #1 loser LONG","selection_count_per_side":1,"leverage":LEV,"gross_long_leverage":LEV/2,"gross_short_leverage":LEV/2,"sl_roe_pct":None,"tp_roe_pct":TP_ROE*100,"sl_price_move_pct":None,"tp_price_move_pct":TP_MOVE*100,
      "stop_exits":sl,"target_exits":tp,"liquidated_proxy":liquidated,"liquidation_day":liqday,"liquidation_fee_proxy_usdt":liqfee,
      "rebalances":reb,"symbols_discovered":len(syms),"symbols_daily_data":len(daily),"selected_union":len(chosen),
      "turnover_usdt":turnover,"commission_usdt":fee_sum,"slippage_usdt":slip_sum,"funding_pnl_usdt":fpnl,"price_pnl_usdt":price_pnl_total,"liquidation_fee_proxy_usdt":liqfee,"loss_beyond_collateral_usdt":loss_beyond_collateral,"accounting_reconciliation_delta_usdt":equity-(INITIAL+price_pnl_total+fpnl-fee_sum-slip_sum-liqfee+loss_beyond_collateral),
      "funding_events_applied":events,"funding_events_ambiguous_skipped":ambiguous_funding,"funding_rate_min":fmin,"funding_rate_max":fmax,
      "long_price_pnl_usdt":sum(longp.values()),"short_price_pnl_usdt":sum(shortp.values()),
      "long_coin_pnl":[{"symbol":s,"pnl":v} for s,v in sorted(longp.items(),key=lambda x:(-x[1],x[0]))],
      "short_coin_pnl":[{"symbol":s,"pnl":v} for s,v in sorted(shortp.items(),key=lambda x:(-x[1],x[0]))],
      "btc_buy_hold_final_usdt":btc_final,"accounting":{"equity_nonnegative":equity>=-1e-9,"turnover_nonnegative":turnover>=-1e-9,"fees_nonnegative":fee_sum>=-1e-9,"slippage_nonnegative":slip_sum>=-1e-9,"reconciles_within_0_02":abs(equity-(INITIAL+price_pnl_total+fpnl-fee_sum-slip_sum-liqfee+loss_beyond_collateral))<=0.02},
      "data_errors":errors[:100],"hourly_curve":curve,
      "limitations":["Hourly mark-price OHLC still cannot determine intrahour event order or exact liquidation fills; liquidation uses a conservative adverse-extreme proxy.","Same-hour funding events are skipped and counted as ambiguous if that symbol exits in that hour.","Portfolio maintenance margin is a simplified 0.5% proxy, not Binance symbol-specific risk tiers/liquidation engine.","Historical contract eligibility uses archive presence, not timestamped exchangeInfo.","Daily rebalance uses exactly one long and one short, each at 0.75x equity notional; no stop-loss; TP is 30% position-margin ROE (20% underlying price move at 1.5x)."]}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k not in ("hourly_curve","long_coin_pnl","short_coin_pnl","data_errors")},indent=2),flush=True)
    if reb<80:raise SystemExit(f"only {reb} complete rebalances")
if __name__=="__main__":main()
