#!/usr/bin/env python3
"""EXP-076: cross-sectional volatility + OI-contraction cascade proxy replay.

Binance's historical USD-M liquidationSnapshot feed is retired. This experiment
does NOT claim to observe actual forced-liquidation prints. It uses OI contraction
plus price shock, abnormal volume, realized-volatility expansion and mark/index
dislocation as a liquidation-like deleveraging proxy.

For 2026-08..2026-10, public archive issue #491 reports metrics create_time T
represents OI at T+5m and taker flow over [T,T+5m). Signals are delayed until T+5m.
"""
from __future__ import annotations
import concurrent.futures as cf
import csv, datetime as dt, io, json, math, statistics, time, urllib.parse, urllib.request, urllib.error, zipfile
from collections import defaultdict
from pathlib import Path
import exp070_liquid_winner_confirmation as universe

START=dt.date(2026,8,3); END=dt.date(2026,10,31)
START_TS=int(dt.datetime.combine(START,dt.time(),tzinfo=dt.timezone.utc).timestamp()*1000)
END_TS=int(dt.datetime.combine(END+dt.timedelta(days=1),dt.time(),tzinfo=dt.timezone.utc).timestamp()*1000)
FIVE=300_000; INITIAL=100.0; FEE=.0005; SLIP=.0002; MMR=.005; LIQ_FEE=.01
MAX_POS=3; TOP_N=15; HOLD_BARS=12; STOP=.01; TAKE=.02
BASE="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
CACHE=Path("/tmp/exp076-cache"); OUT=Path("research-results/exp076_liquidation_volatility_crosssection.json")
MISSING_ARCHIVES=[]
BASELINE={"final_equity_usdt":119.845984,"net_return_pct":19.845984,"max_drawdown_pct":-8.8677,
          "source":"frozen MEAFLOW72 comparator from EXP-073, same 90-day window"}
VARIANTS={
 "loose":{"oi_drop":.0025,"volume_ratio":1.5,"abs_return":.003,"vol_ratio":1.5,"basis":.0005},
 "medium":{"oi_drop":.005,"volume_ratio":2.0,"abs_return":.005,"vol_ratio":2.0,"basis":.001},
 "strict":{"oi_drop":.01,"volume_ratio":3.0,"abs_return":.01,"vol_ratio":3.0,"basis":.002},
}
LEVERAGES=(1.0,3.0,5.0)

def http(url, attempts=4):
    err=None
    for i in range(attempts):
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"MEAFLOW-EXP076/1.0"})
            with urllib.request.urlopen(req,timeout=60) as r:return r.read()
        except Exception as e:err=e;time.sleep(i+1)
    raise err

def archive(key):
    p=CACHE/key.replace("/","__");p.parent.mkdir(parents=True,exist_ok=True)
    raw=p.read_bytes() if p.exists() else http(BASE+"/"+urllib.parse.quote(key,safe="/"))
    if not p.exists():p.write_bytes(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        bad=z.testzip()
        if bad:raise RuntimeError(f"bad zip member {bad}: {key}")
        names=sorted(x for x in z.namelist() if x.endswith(".csv"))
        if len(names)!=1:raise RuntimeError(f"expected one CSV: {key}")
        return list(csv.reader(io.StringIO(z.read(names[0]).decode("utf-8-sig"))))

def months():
    d=(START-dt.timedelta(days=35)).replace(day=1)
    while d<=END.replace(day=1):
        yield d.strftime("%Y-%m")
        d=d.replace(year=d.year+1,month=1) if d.month==12 else d.replace(month=d.month+1)

def load_intraday(s,kind):
    out={}
    for ym in months():
        key=f"data/futures/um/monthly/{kind}/{s}/5m/{s}-5m-{ym}.zip"
        try:rows=archive(key)
        except urllib.error.HTTPError as e:
            if e.code==404:
                MISSING_ARCHIVES.append({"key":key,"reason":"HTTP 404"})
                continue
            raise
        for r in rows:
            try:
                ts=int(float(r[0])); vals=tuple(float(r[i]) for i in (1,2,3,4,7))
                if START_TS-2*86_400_000<=ts<END_TS and all(math.isfinite(x) for x in vals) and vals[0]>0 and vals[4]>=0:
                    out[ts]=vals
            except (ValueError,IndexError):
                if r and r[0].strip().lower() in {"open_time","open time"}:continue
                raise
    return out

def load_metrics(s):
    out={};d=START-dt.timedelta(days=2)
    while d<=END:
        ds=d.isoformat();key=f"data/futures/um/daily/metrics/{s}/{s}-metrics-{ds}.zip"
        try:rows=archive(key)
        except urllib.error.HTTPError as e:
            if e.code==404:
                MISSING_ARCHIVES.append({"key":key,"reason":"HTTP 404"})
                d+=dt.timedelta(days=1)
                continue
            raise
        for r in rows:
            if not r or r[0].strip().lower() in {"create_time","create time"}:continue
            try:
                label=dt.datetime.strptime(r[0].strip(),"%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.timezone.utc)
                # UM metrics convention for this period: OI at T+5m; delay availability accordingly.
                effective=int(label.timestamp()*1000)+FIVE
                oi=float(r[3])
                if oi>0 and math.isfinite(oi):out[effective]=oi
            except (ValueError,IndexError):raise RuntimeError(f"bad metrics row {s} {ds}: {r[:8]}")
        d+=dt.timedelta(days=1)
    return out

def load_funding(s):
    out=[]
    for ym in months():
        key=f"data/futures/um/monthly/fundingRate/{s}/{s}-fundingRate-{ym}.zip"
        try:rows=archive(key)
        except urllib.error.HTTPError as e:
            if e.code==404:
                MISSING_ARCHIVES.append({"key":key,"reason":"HTTP 404"})
                continue
            raise
        for r in rows:
            try:
                ts=int(float(r[0]));rate=float(r[2])
                if abs(rate)>.05:raise ValueError("funding outside sanity bound")
                if START_TS<=ts<END_TS:out.append((ts,rate))
            except (ValueError,IndexError):
                if r and r[0].strip().lower()=="calc_time":continue
                raise
    return sorted(set(out))

def daily_universe(daily,day):
    ranked=[]
    for s,bars in daily.items():
        vals=[bars.get(day-dt.timedelta(days=k)) for k in range(1,31)]
        if all(v is not None and v[4]>0 for v in vals):
            med=statistics.median(v[4] for v in vals)
            if med>0:ranked.append((s,med))
    ranked.sort(key=lambda x:(-x[1],x[0]))
    return [s for s,_ in ranked[:TOP_N]]

def make_signals(trade,mark,index,metrics,daily,threshold):
    signals=defaultdict(list);diag={"candidate_events":0,"missing_feature_rows":0,"days_with_universe":0,"selected_symbol_days":0}
    day=START
    while day<=END:
        names=daily_universe(daily,day)
        diag["days_with_universe"]+=bool(names);diag["selected_symbol_days"]+=len(names)
        ds=int(dt.datetime.combine(day,dt.time(),tzinfo=dt.timezone.utc).timestamp()*1000)
        for close_ts in range(ds+72*FIVE,ds+86_400_000-FIVE,FIVE):
            cand=[]
            for s in names:
                t=close_ts-FIVE
                if t not in trade.get(s,{}) or t not in mark.get(s,{}) or t not in index.get(s,{}) or close_ts not in metrics.get(s,{}) or close_ts-15*FIVE not in metrics.get(s,{}):
                    diag["missing_feature_rows"]+=1;continue
                ts4=[t-3*FIVE,t-2*FIVE,t-FIVE,t]
                if any(x not in trade[s] for x in ts4):continue
                ret15=trade[s][ts4[-1]][3]/trade[s][ts4[0]][3]-1
                oi_change=metrics[s][close_ts]/metrics[s][close_ts-15*FIVE]-1
                hist_vol=[trade[s][x][4] for x in range(t-72*FIVE,t,FIVE) if x in trade[s]]
                if len(hist_vol)<60:continue
                vol_ratio=trade[s][t][4]/statistics.median(hist_vol) if statistics.median(hist_vol)>0 else 0
                hist_ret=[]
                for j in range(1,73):
                    a,b=t-(j+3)*FIVE,t-j*FIVE
                    if a in trade[s] and b in trade[s] and trade[s][a][3]>0:
                        hist_ret.append(abs(trade[s][b][3]/trade[s][a][3]-1))
                if len(hist_ret)<50:continue
                base_vol=statistics.median(hist_ret)
                vol_shock=abs(ret15)/base_vol if base_vol>0 else 0
                ix=index[s][t][3];basis=mark[s][t][3]/ix-1 if ix>0 else 0
                old=t-15*FIVE
                old_basis=mark[s][old][3]/index[s][old][3]-1 if old in mark[s] and old in index[s] and index[s][old][3]>0 else 0
                disloc=max(abs(basis),abs(basis-old_basis))
                if oi_change>-threshold["oi_drop"] or vol_ratio<threshold["volume_ratio"] or abs(ret15)<threshold["abs_return"] or vol_shock<threshold["vol_ratio"] or disloc<threshold["basis"]:continue
                score=(-oi_change/threshold["oi_drop"])*math.log1p(vol_ratio)*(vol_shock/threshold["vol_ratio"])*(disloc/threshold["basis"])
                cand.append({"symbol":s,"side":1 if ret15>0 else -1,"score":score,"oi_change":oi_change,
                             "ret15":ret15,"volume_ratio":vol_ratio,"volatility_ratio":vol_shock,"basis":basis})
            cand.sort(key=lambda x:(-x["score"],x["symbol"]))
            diag["candidate_events"]+=len(cand)
            signals[close_ts]=cand[:MAX_POS]
        day+=dt.timedelta(days=1)
    return signals,diag

def replay(label,lev,signals,trade,mark,funding):
    eq=INITIAL;peak=INITIAL;maxdd=0.;positions={};fees=slip_cost=price_pnl=funding_pnl=turnover=liquidation_fee=0.
    fund={s:dict(a) for s,a in funding.items()};daily_start={};daily_end={};daily_peak={};daily_trough={}
    fills=[];liquidated=False;liq_ts=None;fund_count=0
    times=sorted({t for s in trade for t in trade[s] if START_TS<=t<END_TS})
    for ts in times:
        day=dt.datetime.fromtimestamp(ts/1000,dt.timezone.utc).date()
        daily_start.setdefault(day,eq)
        # Funding is charged at settlement to positions open at that timestamp.
        for s,p in list(positions.items()):
            if ts in fund.get(s,{}):
                cash=-p["side"]*p["qty"]*mark[s][ts][0]*fund[s][ts]
                eq+=cash;funding_pnl+=cash;fund_count+=1
        # Process existing positions. SL has priority if SL and TP both touched in one bar.
        for s,p in list(positions.items()):
            if ts not in mark.get(s,{}):raise RuntimeError(f"missing mark while position open: {s} {ts}")
            o,h,l,c,_=mark[s][ts];exit_px=reason=None
            if p["side"]>0:
                if l<=p["entry_mark"]*(1-STOP):exit_px,reason=p["entry_mark"]*(1-STOP),"stop"
                elif h>=p["entry_mark"]*(1+TAKE):exit_px,reason=p["entry_mark"]*(1+TAKE),"take"
            else:
                if h>=p["entry_mark"]*(1+STOP):exit_px,reason=p["entry_mark"]*(1+STOP),"stop"
                elif l<=p["entry_mark"]*(1-TAKE):exit_px,reason=p["entry_mark"]*(1-TAKE),"take"
            p["held"]+=1
            if exit_px is None and p["held"]>=HOLD_BARS:exit_px,reason=c,"time"
            if exit_px is not None:
                fill=exit_px*(1-SLIP if p["side"]>0 else 1+SLIP)
                pnl=p["side"]*p["qty"]*(fill-p["entry_fill"]);fee=abs(p["qty"]*fill)*FEE
                eq+=pnl-fee;price_pnl+=pnl;fees+=fee;slip_cost+=abs(p["qty"]*exit_px)*SLIP;turnover+=abs(p["qty"]*fill)
                fills.append({"symbol":s,"side":p["side"],"exit_ms":ts,"reason":reason,"net_pnl":pnl-fee})
                del positions[s]
        # New entries occur at this bar open, after the previous bar close generated the signal.
        cand=[x for x in signals.get(ts,[]) if x["symbol"] not in positions and ts in mark.get(x["symbol"],{})]
        cand.sort(key=lambda x:(-x["score"],x["symbol"]))
        for sig in cand[:max(0,MAX_POS-len(positions))]:
            s,side=sig["symbol"],sig["side"];entry_mark=mark[s][ts][0]
            if eq<=0 or entry_mark<=0:continue
            notional=eq*lev/MAX_POS;entry_fill=entry_mark*(1+SLIP if side>0 else 1-SLIP)
            qty=notional/entry_fill;fee=notional*FEE;eq-=fee;fees+=fee;slip_cost+=notional*SLIP;turnover+=notional
            positions[s]={"side":side,"qty":qty,"entry_mark":entry_mark,"entry_fill":entry_fill,"held":0}
            fills.append({"symbol":s,"side":side,"entry_ms":ts,"score":sig["score"],"oi_change":sig["oi_change"],
                          "volume_ratio":sig["volume_ratio"],"volatility_ratio":sig["volatility_ratio"],"basis":sig["basis"]})
            # The entry bar's high/low occurs AFTER its open and must be checked too.
            _,eh,el,ec,_=mark[s][ts];immediate_px=immediate_reason=None
            if side>0:
                if el<=entry_mark*(1-STOP):immediate_px,immediate_reason=entry_mark*(1-STOP),"stop"
                elif eh>=entry_mark*(1+TAKE):immediate_px,immediate_reason=entry_mark*(1+TAKE),"take"
            else:
                if eh>=entry_mark*(1+STOP):immediate_px,immediate_reason=entry_mark*(1+STOP),"stop"
                elif el<=entry_mark*(1-TAKE):immediate_px,immediate_reason=entry_mark*(1-TAKE),"take"
            if immediate_px is not None:
                exit_fill=immediate_px*(1-SLIP if side>0 else 1+SLIP)
                pnl=side*qty*(exit_fill-entry_fill);exit_fee=abs(qty*exit_fill)*FEE
                eq+=pnl-exit_fee;price_pnl+=pnl;fees+=exit_fee;slip_cost+=abs(qty*immediate_px)*SLIP
                turnover+=abs(qty*exit_fill)
                fills.append({"symbol":s,"side":side,"exit_ms":ts,"reason":immediate_reason,"net_pnl":pnl-exit_fee})
                del positions[s]
        # Aggregate adverse/favorable open-position marks.
        adverse_eq=favorable_eq=eq
        for s,p in positions.items():
            if ts in mark.get(s,{}):
                _,h,l,c,_=mark[s][ts];adv=l if p["side"]>0 else h;fav=h if p["side"]>0 else l
                adverse_eq+=p["side"]*p["qty"]*(adv-p["entry_fill"])
                favorable_eq+=p["side"]*p["qty"]*(fav-p["entry_fill"])
        peak=max(peak,eq,favorable_eq)
        maxdd=min(maxdd,(adverse_eq/peak-1)*100 if peak else -100)
        gross=sum(abs(p["qty"]*mark[s][ts][0]) for s,p in positions.items() if ts in mark.get(s,{}))
        if gross and adverse_eq<=gross*(MMR+LIQ_FEE):
            liqfee=min(max(eq,0),gross*LIQ_FEE);eq=max(0,eq-liqfee);liquidation_fee+=liqfee;liquidated=True;liq_ts=ts;positions.clear();break
        # Force-flat at UTC day close: daily returns are realized, not marked-to-market estimates.
        if (ts+FIVE)%86_400_000==0:
            for s,p in list(positions.items()):
                px=mark[s][ts][3];fill=px*(1-SLIP if p["side"]>0 else 1+SLIP)
                pnl=p["side"]*p["qty"]*(fill-p["entry_fill"]);fee=abs(p["qty"]*fill)*FEE
                eq+=pnl-fee;price_pnl+=pnl;fees+=fee;slip_cost+=abs(p["qty"]*px)*SLIP;turnover+=abs(p["qty"]*fill)
                fills.append({"symbol":s,"side":p["side"],"exit_ms":ts,"reason":"day_end","net_pnl":pnl-fee})
                del positions[s]
        daily_end[day]=eq
        daily_peak[day]=max(daily_peak.get(day,eq),favorable_eq)
        daily_trough[day]=min(daily_trough.get(day,eq),adverse_eq)
    # If data ended unexpectedly, close any residual positions at last available mark close.
    if positions:
        last=times[-1]
        for s,p in list(positions.items()):
            px=mark[s][last][3];fill=px*(1-SLIP if p["side"]>0 else 1+SLIP)
            pnl=p["side"]*p["qty"]*(fill-p["entry_fill"]);fee=abs(p["qty"]*fill)*FEE
            eq+=pnl-fee;price_pnl+=pnl;fees+=fee;slip_cost+=abs(p["qty"]*px)*SLIP;turnover+=abs(p["qty"]*fill)
            del positions[s]
    days=[];d=START;prev=INITIAL
    while d<=END:
        start=daily_start.get(d,prev);end=daily_end.get(d,eq if d==END else start)
        days.append({"date":d.isoformat(),"start_equity":start,"end_equity":end,
                     "net_return_pct":(end/start-1)*100 if start else -100,
                     "hit_plus_10pct":end>=start*1.10})
        prev=end;d+=dt.timedelta(days=1)
    hit=sum(x["hit_plus_10pct"] for x in days)
    return {"variant":label,"gross_leverage":lev,"final_equity_usdt":eq,"net_return_pct":(eq/INITIAL-1)*100,
            "max_drawdown_5m_adverse_mark_pct":max(-100,maxdd),"days":len(days),
            "positive_days":sum(x["net_return_pct"]>0 for x in days),"days_hit_plus_10pct":hit,
            "daily_hit_rate_pct":hit/len(days)*100,"best_daily_return_pct":max(x["net_return_pct"] for x in days),
            "worst_daily_return_pct":min(x["net_return_pct"] for x in days),
            "average_daily_return_pct":statistics.mean(x["net_return_pct"] for x in days),
            "turnover_usdt":turnover,"commission_usdt":fees,"slippage_usdt":slip_cost,
            "price_pnl_usdt":price_pnl,"funding_pnl_usdt":funding_pnl,"funding_events":fund_count,"liquidation_fee_proxy_usdt":liquidation_fee,
            "entries":sum("entry_ms" in x for x in fills),
            "stop_exits":sum(x.get("reason")=="stop" for x in fills),
            "take_exits":sum(x.get("reason")=="take" for x in fills),
            "time_exits":sum(x.get("reason")=="time" for x in fills),
            "day_end_exits":sum(x.get("reason")=="day_end" for x in fills),
            "liquidated_proxy":liquidated,"liquidation_time_ms":liq_ts,"daily_results":days,"fills_sample":fills[:100]}

def main():
    CACHE.mkdir(parents=True,exist_ok=True)
    symbols=universe.symbols();daily={};errors=[]
    with cf.ThreadPoolExecutor(max_workers=24) as pool:
        jobs={pool.submit(universe.load_daily,s):s for s in symbols}
        for f in cf.as_completed(jobs):
            s=jobs[f]
            try:daily[s]=f.result()
            except Exception as e:errors.append({"symbol":s,"error":repr(e)})
    selected=set();per_day={}
    d=START
    while d<=END:
        names=daily_universe(daily,d);per_day[d]=names;selected.update(names);d+=dt.timedelta(days=1)
    selected=sorted(selected)
    if len(selected)<10:raise RuntimeError(f"only {len(selected)} selected symbols; insufficient cross-section")
    trade={};mark={};index={};metrics={};funding={}
    def load_one(s):
        return s,load_intraday(s,"klines"),load_intraday(s,"markPriceKlines"),load_intraday(s,"indexPriceKlines"),load_metrics(s),load_funding(s)
    with cf.ThreadPoolExecutor(max_workers=12) as pool:
        jobs={pool.submit(load_one,s):s for s in selected}
        for f in cf.as_completed(jobs):
            s,tr,mk,ix,mt,fu=f.result();trade[s]=tr;mark[s]=mk;index[s]=ix;metrics[s]=mt;funding[s]=fu
    coverage={s:{"trade_5m":sum(START_TS<=t<END_TS for t in trade[s]),
                 "mark_5m":sum(START_TS<=t<END_TS for t in mark[s]),
                 "index_5m":sum(START_TS<=t<END_TS for t in index[s]),
                 "metrics_5m":sum(START_TS<=t<END_TS for t in metrics[s]),
                 "funding_events":len(funding[s])} for s in selected}
    results=[];diagnostics={}
    for name,th in VARIANTS.items():
        sig,diag=make_signals(trade,mark,index,metrics,daily,th);diagnostics[name]=diag
        for lev in LEVERAGES:results.append(replay(name+"_SL1_TP2_60m",lev,sig,trade,mark,funding))
    passes=[r for r in results if r["net_return_pct"]>BASELINE["net_return_pct"] and r["max_drawdown_5m_adverse_mark_pct"]>BASELINE["max_drawdown_pct"]]
    out={"experiment":"EXP-076","status":"completed_replay","period_start_utc":START.isoformat(),"period_end_utc":END.isoformat(),
         "initial_equity_usdt":INITIAL,"strategy":"Top-15 daily liquid USD-M coins by prior 30d median quote volume; OI contraction + 15m price shock + 5m volume spike + realized-volatility expansion + mark/index dislocation; enter next 5m open following price direction; top 3 scores; 1% stop, 2% take, 60m max hold; force-flat at UTC day end.",
         "liquidation_data_limitation":"Historical Binance USD-M liquidationSnapshot archive is retired. OI contraction is a proxy, not actual forced-liquidation prints.",
         "metrics_alignment":"For 2026-08..2026-10, metrics create_time T treated as OI snapshot T+5m; signals delayed to T+5m. Based on public archive issue #491; not an official Binance guarantee.",
         "universe":{"archive_symbols":len(symbols),"daily_symbols_loaded":len(daily),"selected_union_count":len(selected),"selected_union_symbols":selected,"top_n_per_day":TOP_N,"days_with_full_rank":sum(bool(x) for x in per_day.values())},
         "coverage":coverage,"missing_archives_count":len(MISSING_ARCHIVES),"missing_archives_sample":MISSING_ARCHIVES[:200],"daily_universe_errors":errors,"signal_diagnostics":diagnostics,"thresholds":VARIANTS,
         "leverage_grid":LEVERAGES,"stop_pct":STOP,"take_pct":TAKE,"max_hold_minutes":HOLD_BARS*5,
         "costs":{"commission_per_side_bps":5,"slippage_per_side_bps":2},"meaflow72_frozen_comparator":BASELINE,
         "results":results,"strict_dual_gate_passes":passes,
         "limitations":["No actual historical liquidation prints; OI drop is only a proxy.","Metrics timestamp convention changed; alignment based on community evidence.","Archive-based universe does not prove historical listing eligibility; possible non-crypto instruments remain.","Static margin/liquidation proxy is simplified.","5m OHLC cannot resolve intrabar stop/target order; stop is prioritized.","One 90-day sample only; chronological OOS required before promotion."]}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(out,indent=2,sort_keys=True),encoding="utf-8")
    print(json.dumps({k:out[k] for k in ("experiment","universe","signal_diagnostics","meaflow72_frozen_comparator","results","strict_dual_gate_passes")},indent=2))

if __name__=="__main__":main()
