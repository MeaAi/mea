#!/usr/bin/env python3
"""EXP-071: spot-perpetual basis cross-section; isolated research replay."""
from __future__ import annotations
import concurrent.futures as cf, csv, datetime as dt, io, json, math, time, urllib.parse, urllib.request, zipfile
from pathlib import Path
from collections import defaultdict

BASE="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
START=dt.date(2026,8,3); END=dt.date(2026,10,31)
INITIAL=100.0; N=3; FEE=.0005; SLIP=.0002; MMR=.005; LIQ_FEE=.01
CACHE=Path("/tmp/exp071-cache"); OUT=Path("research-results/exp071_spot_perp_basis.json")
STABLE={"USDC","BUSD","TUSD","FDUSD","USDP","DAI","USDE","UST","USTC","EUR","USDS"}

def http(url):
    err=None
    for i in range(4):
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"MEAFLOW-EXP070/1.0"})
            with urllib.request.urlopen(req,timeout=60) as r:return r.read()
        except Exception as e: err=e; time.sleep(i+1)
    raise err

def months():
    # Include the month containing the earliest required lookback day.
    # START-35 is used by load_daily; omitting this month silently removes
    # the 30 completed daily bars needed for early-period liquidity ranks.
    d=(START-dt.timedelta(days=35)).replace(day=1)
    while d<=END.replace(day=1):
        yield d.strftime("%Y-%m")
        d=d.replace(year=d.year+1,month=1) if d.month==12 else d.replace(month=d.month+1)
def archive(key):
    p=CACHE/key.replace("/","__"); p.parent.mkdir(parents=True,exist_ok=True)
    raw=p.read_bytes() if p.exists() else http(BASE+"/"+key)
    if not p.exists(): p.write_bytes(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        name=next((x for x in sorted(z.namelist()) if x.endswith(".csv")),None)
        return [] if not name else list(csv.reader(io.StringIO(z.read(name).decode("utf-8-sig"))))
def symbols():
    # Fixed, predeclared major-coin universe with both spot and USD-M perpetual markets.
    return ["ADAUSDT","AVAXUSDT","BCHUSDT","BNBUSDT","BTCUSDT","DOGEUSDT","DOTUSDT",
            "ETHUSDT","LINKUSDT","LTCUSDT","SOLUSDT","TRXUSDT","XRPUSDT"]
def load_daily(s):
    out={}
    for ym in months():
        try: rows=archive(f"data/futures/um/monthly/klines/{s}/1d/{s}-1d-{ym}.zip")
        except Exception: continue
        for r in rows:
            try:
                day=dt.datetime.fromtimestamp(int(r[0])/1000,dt.timezone.utc).date()
                if START-dt.timedelta(days=35)<=day<=END+dt.timedelta(days=1):
                    out[day]=(float(r[1]),float(r[2]),float(r[3]),float(r[4]),float(r[7]))
            except Exception: pass
    return out
def spot_day_from_timestamp(value):
    ts=int(value)
    # Binance Spot archive timestamps changed from milliseconds to microseconds on 2025-01-01.
    scale=1_000_000 if ts>=100_000_000_000_000 else 1_000
    return dt.datetime.fromtimestamp(ts/scale,dt.timezone.utc).date()
def load_spot_daily(s):
    # Public Spot REST klines are used here because the monthly Spot ZIP coverage
    # returned only two filtered rows per symbol in the archive diagnostic.
    start=int(dt.datetime.combine(START-dt.timedelta(days=2),dt.time(),tzinfo=dt.timezone.utc).timestamp()*1000)
    end=int(dt.datetime.combine(END+dt.timedelta(days=1),dt.time(),tzinfo=dt.timezone.utc).timestamp()*1000)
    q=urllib.parse.urlencode({"symbol":s,"interval":"1d","startTime":start,"endTime":end,"limit":1000})
    failures=[]; raw=None
    for host in ("https://data-api.binance.vision","https://api.binance.com","https://api1.binance.com"):
        try:
            raw=http(host+"/api/v3/klines?"+q)
            break
        except Exception as e: failures.append((host,repr(e)))
    if raw is None: return {},failures
    out={}
    for r in json.loads(raw.decode("utf-8")):
        try:
            day=dt.datetime.fromtimestamp(int(r[0])/1000,dt.timezone.utc).date()
            if START-dt.timedelta(days=2)<=day<=END+dt.timedelta(days=1):
                out[day]=(float(r[1]),float(r[2]),float(r[3]),float(r[4]),float(r[7]))
        except Exception: pass
    return out,failures
def load_intraday(s,kind):
    out={}
    for ym in months():
        try: rows=archive(f"data/futures/um/monthly/{kind}/{s}/1h/{s}-1h-{ym}.zip")
        except Exception: continue
        for r in rows:
            try:
                ts=int(r[0]); day=dt.datetime.fromtimestamp(ts/1000,dt.timezone.utc).date()
                if START<=day<=END: out[ts]=tuple(map(float,r[1:5]))
            except Exception: pass
    return out
def load_funding(s):
    out=[]
    for ym in months():
        try: rows=archive(f"data/futures/um/monthly/fundingRate/{s}/{s}-fundingRate-{ym}.zip")
        except Exception: continue
        for r in rows:
            try:
                ts=int(float(r[0])); rate=float(r[2])
                if abs(rate)>.05: raise ValueError("funding rate out of bounds")
                out.append((ts,rate))
            except (ValueError,IndexError):
                if r and r[0].strip().lower()!="calc_time": raise
    return sorted(set(out))
def make_ranks(daily, spot, day):
    prev=day-dt.timedelta(days=1)
    ranked=[]
    for s in sorted(daily):
        if prev in daily[s] and prev in spot.get(s,{}):
            perp=daily[s][prev][3]; spotpx=spot[s][prev][3]
            if perp>0 and spotpx>0:
                # Positive basis means spot trades above the perpetual price.
                ranked.append((s,spotpx/perp-1.0))
    if len(ranked)<6:
        return {},{},{"eligible":len(ranked),"reason":"fewer_than_6_aligned_spot_perp_pairs"}
    ranked.sort(key=lambda x:(-x[1],x[0]))
    longs=[s for s,_ in ranked[:N]]
    shorts=[s for s,_ in ranked[-N:]]
    candidate={s:1/(2*N) for s in longs}
    candidate.update({s:-1/(2*N) for s in shorts})
    # Deterministic date-specific pseudo-random matched control; same 3 long/3 short and 1x gross.
    import hashlib
    shuffled=sorted(s for s,_ in ranked)
    shuffled.sort(key=lambda s:hashlib.sha256((day.isoformat()+"|"+s+"|EXP071").encode()).hexdigest())
    control={s:1/(2*N) for s in shuffled[:N]}
    control.update({s:-1/(2*N) for s in shuffled[N:2*N]})
    return candidate,control,{"eligible":len(ranked),"longs":longs,"shorts":shorts,
      "basis_long_mean":sum(v for s,v in ranked if s in longs)/N,
      "basis_short_mean":sum(v for s,v in ranked if s in shorts)/N,"reason":"ok"}
def pnl(side,notional,entry,previous,current):
    return notional*((current-previous) if side>0 else (previous-current))/entry
def regime(daily,day):
    btc=daily.get("BTCUSDT",{}); a=day-dt.timedelta(days=1); b=day-dt.timedelta(days=31)
    if a not in btc or b not in btc:return "unknown"
    r=btc[a][3]/btc[b][3]-1
    return "bull" if r>.05 else "bear" if r<-.05 else "sideways"
def replay(label,targets_by_day,daily,hourly,marks,funding):
    eq=INITIAL; peak=INITIAL; maxdd=0.; turnover=fees=slips=fpnl=pricepnl=liqfee=0.
    prevw={}; prevclose={}; reb=0; liq=False; liqday=None; f_events=ambiguous=0
    curve=[]; regimes=defaultdict(lambda:{"days":0,"pnl":0.}); counts=defaultdict(int)
    skip_diagnostics=[]
    days=[]; d=START
    while d<=END: days.append(d); d+=dt.timedelta(days=1)
    for day in days:
        if liq or eq<=0:break
        names=targets_by_day.get(day,[])
        if not names: target={}
        else: target=names
        stamp0=int(dt.datetime.combine(day,dt.time(),tzinfo=dt.timezone.utc).timestamp()*1000)
        stamps=[stamp0+h*3600000 for h in range(24)]
        allnames=set(target)|set(prevw)
        missing={}
        for s in sorted(allnames):
            trade_missing=sum(t not in hourly.get(s,{}) for t in stamps)
            mark_missing=sum(t not in marks.get(s,{}) for t in stamps)
            if trade_missing or mark_missing:
                missing[s]={"trade_missing_hours":trade_missing,"mark_missing_hours":mark_missing}
        if missing:
            # Diagnostic only: preserve the original conservative all-or-nothing
            # replay rule until missing-position liquidation semantics are audited.
            skip_diagnostics.append({"date":day.isoformat(),"missing_symbols":missing})
            continue
        before=eq
        # Overnight gap PnL on existing holdings.
        gap=0.
        for s,w in prevw.items():
            op=hourly[s][stamps[0]][0]
            gap+=w*eq*(op/prevclose[s]-1)
        eq+=gap; pricepnl+=gap
        if eq<=0: eq=0.; liq=True; liqday=day.isoformat(); break
        traded=sum(abs(target.get(s,0)-prevw.get(s,0))*eq for s in allnames)
        turnover+=traded; c=traded*FEE; z=traded*SLIP; fees+=c; slips+=z; eq-=c+z
        active={s:{"w":w,"notion":abs(w)*eq,"side":1 if w>0 else -1,"entry":hourly[s][stamps[0]][0],"prev":hourly[s][stamps[0]][0]} for s,w in target.items()}
        for ts in stamps:
            start_eq=eq; delta=adverse=favorable=funddelta=pricedelta=0.; exits=[]
            for s,p in list(active.items()):
                o,h,l,c=hourly[s][ts]; mo,mh,ml,mc=marks[s][ts]; prev=p["prev"]; entry=p["entry"]; n=p["notion"]
                adverse+=n*((min(ml,prev)-prev) if p["side"]>0 else (prev-max(mh,prev)))/entry
                favorable+=n*((max(mh,prev)-prev) if p["side"]>0 else (prev-min(ml,prev)))/entry
                delta_p=pnl(p["side"],n,entry,prev,c); delta+=delta_p; pricedelta+=delta_p
                # No SL/TP: mark adverse extremes are used for DD/liquidation, close for PnL.
            for s,p in active.items():
                for fts,rate in funding.get(s,[]):
                    if ts<=fts<ts+3600000:
                        cash=-p["side"]*p["notion"]*rate
                        funddelta+=cash; f_events+=1
            delta+=funddelta; fpnl+=funddelta
            eq+=delta; pricepnl+=pricedelta
            adverse_eq=start_eq+adverse+funddelta
            peak=max(peak,eq,start_eq+favorable+funddelta)
            maxdd=min(maxdd,adverse_eq/peak-1 if peak else -1.)
            gross=sum(p["notion"] for p in active.values())
            if eq<=gross*MMR:
                liqfee=min(max(0.,eq),gross*LIQ_FEE); eq=max(0.,eq-liqfee); liq=True; liqday=day.isoformat()
            for s,p in active.items():p["prev"]=hourly[s][ts][3]
            if liq:break
        prevw={s:p["w"] for s,p in active.items()} if not liq else {}
        prevclose={s:p["prev"] for s,p in active.items()} if not liq else {}
        if target: reb+=1
        r=regime(daily,day); regimes[r]["days"]+=1; regimes[r]["pnl"]+=eq-before
        for s in target:counts[s]+=1
        curve.append({"date":day.isoformat(),"equity":round(eq,10),"positions":len(target)})
    if prevw and eq>0:
        n=sum(abs(w)*eq for w in prevw.values()); fees+=n*FEE; slips+=n*SLIP; eq-=n*(FEE+SLIP)
    residual=eq-(INITIAL+pricepnl+fpnl-fees-slips-liqfee)
    return {"label":label,"final_equity_usdt":eq,"net_return_pct":(eq/INITIAL-1)*100,
      "max_drawdown_hourly_adverse_mark_pct":max(-100.,maxdd*100),"rebalances":reb,
      "selected_symbol_days":sum(counts.values()),"unique_symbols":len(counts),"turnover_usdt":turnover,
      "commission_usdt":fees,"slippage_usdt":slips,"funding_pnl_usdt":fpnl,"price_pnl_usdt":pricepnl,
      "liquidated_proxy":liq,"liquidation_day":liqday,"liquidation_fee_proxy_usdt":liqfee,
      "accounting_residual_usdt":residual,"regime_attribution":dict(regimes),"symbol_days":dict(counts),
      "hourly_curve":curve,"funding_events":f_events,"funding_ambiguous_skipped":ambiguous,"skipped_day_diagnostics":skip_diagnostics}
def main():
    t0=time.time(); syms=symbols(); print("fixed universe",len(syms),flush=True)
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
    spot={}
    with cf.ThreadPoolExecutor(max_workers=16) as ex:
        fs={ex.submit(load_spot_daily,s):s for s in syms}
        for f in cf.as_completed(fs):
            s=fs[f]
            try:
                spot[s],failed=f.result()
                if failed: errors.append({"spot_symbol":s,"archive_failures":failed[:5]})
            except Exception as e: errors.append({"spot_symbol":s,"error":repr(e)})
    print("spot symbols with rows", {s:len(v) for s,v in spot.items()}, flush=True)
    print("spot date ranges", {s:(min(v).isoformat(),max(v).isoformat()) for s,v in spot.items() if v}, flush=True)
    print("spot archive errors", [x for x in errors if "spot_symbol" in x], flush=True)
    aligned=sorted(s for s in daily if daily[s] and spot.get(s))
    print("spot/futures aligned symbols",aligned,flush=True)
    cand={}; ctrl={}; used=set(syms); rank_diagnostics=[]
    for day in days:
        a,b,diag=make_ranks(daily,spot,day); cand[day]=a; ctrl[day]=b
        rank_diagnostics.append({"date":day.isoformat(),**diag})
    used.add("BTCUSDT"); print("daily symbols",len(daily),"intraday union",len(used),flush=True)
    hourly={}; marks={}; funding={}
    with cf.ThreadPoolExecutor(max_workers=24) as ex:
        fs={ex.submit(load_intraday,s,"klines"):("trade",s) for s in sorted(used)}
        fs.update({ex.submit(load_intraday,s,"markPriceKlines"):("mark",s) for s in sorted(used)})
        fs.update({ex.submit(load_funding,s):("fund",s) for s in sorted(used)})
        for i,f in enumerate(cf.as_completed(fs),1):
            kind,s=fs[f]
            try:
                x=f.result()
                if kind=="trade":hourly[s]=x
                elif kind=="mark":marks[s]=x
                else:funding[s]=x
            except Exception as e:errors.append({kind+"_symbol":s,"error":repr(e)})
            if i%100==0:print("intraday",i,flush=True)
    a=replay("high_basis_long_low_basis_short",cand,daily,hourly,marks,funding)
    b=replay("deterministic_random_long_short",ctrl,daily,hourly,marks,funding)
    result={"experiment":"EXP-071","period_start":START.isoformat(),"period_end":END.isoformat(),
      "initial_equity_usdt":INITIAL,"costs":{"commission_per_side_bps":5,"slippage_per_side_bps":2},
      "signal":"prior completed daily spot/perpetual basis = spot close / perpetual close - 1; long top 3, short bottom 3",
      "matched_control":"deterministic date-specific pseudo-random 3 long + 3 short from same 13-symbol universe",
      "candidate":a,"matched_control":b,
      "candidate_minus_control":{"final_equity_usdt":a["final_equity_usdt"]-b["final_equity_usdt"],
        "net_return_pp":a["net_return_pct"]-b["net_return_pct"],
        "max_drawdown_pp":a["max_drawdown_hourly_adverse_mark_pct"]-b["max_drawdown_hourly_adverse_mark_pct"]},
      "acceptance_pass":a["final_equity_usdt"]>b["final_equity_usdt"] and a["max_drawdown_hourly_adverse_mark_pct"]>b["max_drawdown_hourly_adverse_mark_pct"],
      "data_symbols":len(daily),"intraday_symbols":len(used),"data_errors":errors[:100],
      "rank_diagnostics":rank_diagnostics,
      "rank_diagnostic_summary":{"days":len(rank_diagnostics),
        "candidate_days":sum(x.get("reason")=="ok" for x in rank_diagnostics),
        "control_days":sum(x.get("reason")=="ok" for x in rank_diagnostics),
        "zero_candidate_days":[x["date"] for x in rank_diagnostics if x.get("reason")!="ok"],
        "zero_control_days":[x["date"] for x in rank_diagnostics if x.get("reason")!="ok"]},
      "runtime_seconds":round(time.time()-t0,2),
      "limitations":["Archive presence is only a proxy for historical contract eligibility.","Hourly mark OHLC cannot resolve intrahour event order or exact liquidation fills.","Portfolio maintenance margin 0.5% and liquidation fee 1% are simplified proxies.","Hourly close PnL and adverse mark extremes are approximations; funding cash flows use event timestamps.","No position stop/target is used; gross exposure is 1.0x (0.5x long and 0.5x short). Daily signal uses prior completed spot and perpetual closes."]}
    OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k not in ("candidate","matched_control","data_errors","rank_diagnostics")},indent=2),flush=True)
    print("CANDIDATE",json.dumps({k:v for k,v in a.items() if k not in ("hourly_curve","symbol_days","regime_attribution")},indent=2),flush=True)
    print("CONTROL",json.dumps({k:v for k,v in b.items() if k not in ("hourly_curve","symbol_days","regime_attribution")},indent=2),flush=True)
    if min(a["rebalances"],b["rebalances"])<80:raise SystemExit("fewer than 80 complete daily rebalances")
    if any(x.get("eligible",0)<6 for x in rank_diagnostics): raise SystemExit("insufficient aligned spot/perpetual universe on one or more days")
    if abs(a["accounting_residual_usdt"])>.02 or abs(b["accounting_residual_usdt"])>.02:raise SystemExit("accounting reconciliation failed")
if __name__=="__main__":main()
