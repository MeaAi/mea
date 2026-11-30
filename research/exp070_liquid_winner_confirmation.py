#!/usr/bin/env python3
"""EXP-070: liquid-winner continuation confirmation; isolated research replay."""
from __future__ import annotations
import concurrent.futures as cf, csv, datetime as dt, io, json, math, time, urllib.parse, urllib.request, zipfile
from pathlib import Path
from collections import defaultdict

BASE="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
START=dt.date(2026,8,3); END=dt.date(2026,10,31)
INITIAL=100.0; N=10; FEE=.0005; SLIP=.0002; MMR=.005; LIQ_FEE=.01
CACHE=Path("/tmp/exp070-cache"); OUT=Path("research-results/exp070_liquid_winner_confirmation.json")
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
        try: rows=archive(f"data/futures/um/monthly/klines/{s}/1d/{s}-1d-{ym}.zip")
        except Exception: continue
        for r in rows:
            try:
                day=dt.datetime.fromtimestamp(int(r[0])/1000,dt.timezone.utc).date()
                if START-dt.timedelta(days=35)<=day<=END+dt.timedelta(days=1):
                    out[day]=(float(r[1]),float(r[2]),float(r[3]),float(r[4]),float(r[7]))
            except Exception: pass
    return out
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
def make_ranks(daily, day):
    prev=day-dt.timedelta(days=1); p2=day-dt.timedelta(days=2); p8=day-dt.timedelta(days=8)
    diag={"universe_symbols":len(daily),"return_history_symbols":0,"full_30d_symbols":0,
          "positive_liquidity_symbols":0,"liquid_quartile_symbols":0,"positive_7d_symbols":0}
    eligible=[]
    for s,rows in daily.items():
        if all(x in rows for x in (prev,p2,p8)):
            diag["return_history_symbols"]+=1
            hist=[rows.get(day-dt.timedelta(days=k)) for k in range(1,31)]
            if all(x is not None and x[4]>0 for x in hist):
                diag["full_30d_symbols"]+=1
                liqvals=sorted(x[4] for x in hist); liq=(liqvals[14]+liqvals[15])/2
                r24=rows[prev][3]/rows[p2][3]-1
                r7=rows[prev][3]/rows[p8][3]-1
                if liq>0: eligible.append((s,liq,r24,r7))
    diag["positive_liquidity_symbols"]=len(eligible)
    if len(eligible)<4:
        diag["reason"]="fewer_than_4_eligible"
        return [],[],diag
    eligible.sort(key=lambda x:(-x[1],x[0]))
    liquid=eligible[:max(1,math.ceil(len(eligible)*.25))]
    diag["liquid_quartile_symbols"]=len(liquid)
    diag["positive_7d_symbols"]=sum(x[3]>0 for x in liquid)
    control=[x[0] for x in sorted(liquid,key=lambda x:(-x[2],x[0]))[:N]]
    candidate=[x[0] for x in sorted((x for x in liquid if x[3]>0),key=lambda x:(-x[2],x[0]))[:N]]
    diag["control_selected"]=len(control); diag["candidate_selected"]=len(candidate)
    diag["reason"]="ok" if candidate and control else "no_positive_7d_confirmation" if control else "no_control_symbols"
    return candidate,control,diag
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
        else: target={s:1/len(names) for s in names}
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
        active={s:{"w":w,"notion":w*eq,"entry":hourly[s][stamps[0]][0],"prev":hourly[s][stamps[0]][0]} for s,w in target.items()}
        for ts in stamps:
            start_eq=eq; delta=adverse=favorable=funddelta=pricedelta=0.; exits=[]
            for s,p in list(active.items()):
                o,h,l,c=hourly[s][ts]; mo,mh,ml,mc=marks[s][ts]; prev=p["prev"]; entry=p["entry"]; n=p["notion"]
                adverse+=n*(min(ml,prev)-prev)/entry
                favorable+=n*(max(mh,prev)-prev)/entry
                delta_p=pnl(1,n,entry,prev,c); delta+=delta_p; pricedelta+=delta_p
                # No SL/TP: mark adverse extremes are used for DD/liquidation, close for PnL.
            for s,p in active.items():
                for fts,rate in funding.get(s,[]):
                    if ts<=fts<ts+3600000:
                        cash=-p["notion"]*rate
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
        n=sum(w*eq for w in prevw.values()); fees+=n*FEE; slips+=n*SLIP; eq-=n*(FEE+SLIP)
    residual=eq-(INITIAL+pricepnl+fpnl-fees-slips-liqfee)
    return {"label":label,"final_equity_usdt":eq,"net_return_pct":(eq/INITIAL-1)*100,
      "max_drawdown_hourly_adverse_mark_pct":max(-100.,maxdd*100),"rebalances":reb,
      "selected_symbol_days":sum(counts.values()),"unique_symbols":len(counts),"turnover_usdt":turnover,
      "commission_usdt":fees,"slippage_usdt":slips,"funding_pnl_usdt":fpnl,"price_pnl_usdt":pricepnl,
      "liquidated_proxy":liq,"liquidation_day":liqday,"liquidation_fee_proxy_usdt":liqfee,
      "accounting_residual_usdt":residual,"regime_attribution":dict(regimes),"symbol_days":dict(counts),
      "hourly_curve":curve,"funding_events":f_events,"funding_ambiguous_skipped":ambiguous,"skipped_day_diagnostics":skip_diagnostics}
def main():
    t0=time.time(); syms=symbols(); print("discovered",len(syms),flush=True)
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
    cand={}; ctrl={}; used=set(); rank_diagnostics=[]
    for day in days:
        a,b,diag=make_ranks(daily,day); cand[day]=a; ctrl[day]=b; used.update(a);used.update(b)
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
    a=replay("candidate_7d_confirmed",cand,daily,hourly,marks,funding)
    b=replay("control_top_24h",ctrl,daily,hourly,marks,funding)
    result={"experiment":"EXP-070","period_start":START.isoformat(),"period_end":END.isoformat(),
      "initial_equity_usdt":INITIAL,"costs":{"commission_per_side_bps":5,"slippage_per_side_bps":2},
      "liquidity_method":"top quartile by median trailing 30 completed daily quote-asset volume",
      "candidate":a,"matched_control":b,
      "candidate_minus_control":{"final_equity_usdt":a["final_equity_usdt"]-b["final_equity_usdt"],
        "net_return_pp":a["net_return_pct"]-b["net_return_pct"],
        "max_drawdown_pp":a["max_drawdown_hourly_adverse_mark_pct"]-b["max_drawdown_hourly_adverse_mark_pct"]},
      "acceptance_pass":a["final_equity_usdt"]>b["final_equity_usdt"] and a["max_drawdown_hourly_adverse_mark_pct"]>b["max_drawdown_hourly_adverse_mark_pct"],
      "data_symbols":len(daily),"intraday_symbols":len(used),"data_errors":errors[:100],
      "rank_diagnostics":rank_diagnostics,
      "rank_diagnostic_summary":{"days":len(rank_diagnostics),
        "candidate_days":sum(bool(x.get("candidate_selected",0)) for x in rank_diagnostics),
        "control_days":sum(bool(x.get("control_selected",0)) for x in rank_diagnostics),
        "zero_candidate_days":[x["date"] for x in rank_diagnostics if not x.get("candidate_selected",0)],
        "zero_control_days":[x["date"] for x in rank_diagnostics if not x.get("control_selected",0)]},
      "runtime_seconds":round(time.time()-t0,2),
      "limitations":["Archive presence is only a proxy for historical contract eligibility.","Hourly mark OHLC cannot resolve intrahour event order or exact liquidation fills.","Portfolio maintenance margin 0.5% and liquidation fee 1% are simplified proxies.","Hourly close PnL and adverse mark extremes are approximations; funding cash flows use event timestamps.","No position stop/target is used; full gross exposure is long-only 1.0x."]}
    OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k not in ("candidate","matched_control","data_errors","rank_diagnostics")},indent=2),flush=True)
    print("CANDIDATE",json.dumps({k:v for k,v in a.items() if k not in ("hourly_curve","symbol_days","regime_attribution")},indent=2),flush=True)
    print("CONTROL",json.dumps({k:v for k,v in b.items() if k not in ("hourly_curve","symbol_days","regime_attribution")},indent=2),flush=True)
    if min(a["rebalances"],b["rebalances"])<80:raise SystemExit("fewer than 80 complete daily rebalances")
    if abs(a["accounting_residual_usdt"])>.02 or abs(b["accounting_residual_usdt"])>.02:raise SystemExit("accounting reconciliation failed")
if __name__=="__main__":main()
