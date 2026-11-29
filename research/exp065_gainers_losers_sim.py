#!/usr/bin/env python3
"""EXP-065 archive-universe daily Binance USD-M top/bottom return portfolio.

EXP-065 simulation driver; deterministic sort order is enforced.\n\nThis is explicitly a historical archive proxy: daily kline presence is used to
infer listing availability; historical exchangeInfo/perpetual status is not
available in this dataset. DD uses adverse daily OHLC, not hourly mark prices.
"""
from __future__ import annotations
import concurrent.futures as cf
import csv, datetime as dt, io, json, math, os, time, urllib.parse, urllib.request, zipfile
from collections import defaultdict
from pathlib import Path

BASE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
START = dt.date(2026, 8, 3)
END = dt.date(2026, 10, 31)
INITIAL = 100.0
N_SIDE = 10
LEVERAGE = 1.5
SL_ROE = 0.30
TP_ROE = 0.10
SL_MOVE = SL_ROE / LEVERAGE
TP_MOVE = TP_ROE / LEVERAGE
FEE = 0.0005
SLIP = 0.0002
OUT = Path("research-results/exp065_gainers_losers_results.json")
CACHE = Path("/tmp/exp065-cache")
STABLE_BASES = {"USDC","BUSD","TUSD","FDUSD","USDP","DAI","USDE","UST","USTC","EUR","USDS"}

def months():
    d = START.replace(day=1)
    last = END.replace(day=1)
    while d <= last:
        yield d.strftime("%Y-%m")
        d = (d.replace(year=d.year+1, month=1) if d.month == 12 else d.replace(month=d.month+1))

def http(url, tries=4):
    err = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent":"MEAFLOW-EXP065/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            err = e
            time.sleep(1.0 + i)
    raise err

def list_symbols():
    ns = {"s3":"http://s3.amazonaws.com/doc/2006-03-01/"}
    token, prefixes = None, []
    while True:
        q = {"list-type":"2","prefix":"data/futures/um/monthly/klines/","delimiter":"/","max-keys":"1000"}
        if token: q["continuation-token"] = token
        import xml.etree.ElementTree as ET
        root = ET.fromstring(http(BASE+"?"+urllib.parse.urlencode(q)))
        prefixes.extend(x.text for x in root.findall("s3:CommonPrefixes/s3:Prefix",ns) if x.text)
        if root.findtext("s3:IsTruncated",default="false",namespaces=ns)!="true": break
        token = root.findtext("s3:NextContinuationToken",namespaces=ns)
    out=[]
    for p in prefixes:
        s=p.rstrip("/").split("/")[-1]
        if not s.endswith("USDT") or "_" in s: continue
        base=s[:-4]
        if base in STABLE_BASES: continue
        out.append(s)
    return sorted(set(out))

def get_zip_csv(key):
    path=CACHE/(key.replace("/","__"))
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists(): data=path.read_bytes()
    else:
        data=http(BASE+"/"+key)
        path.write_bytes(data)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names=sorted(n for n in z.namelist() if n.lower().endswith(".csv"))
        if not names: return []
        raw=z.read(names[0]).decode("utf-8-sig")
    return list(csv.reader(io.StringIO(raw)))

def load_daily(symbol):
    rows=[]
    for ym in months():
        key=f"data/futures/um/monthly/klines/{symbol}/1d/{symbol}-1d-{ym}.zip"
        try: data=get_zip_csv(key)
        except Exception: continue
        for r in data:
            if len(r)<6: continue
            try:
                ts=int(float(r[0])); op=float(r[1]); hi=float(r[2]); lo=float(r[3]); cl=float(r[4])
                day=dt.datetime.fromtimestamp(ts/1000,dt.timezone.utc).date()
                if START-dt.timedelta(days=3) <= day <= END+dt.timedelta(days=1) and min(op,hi,lo,cl)>0:
                    rows.append((day,op,hi,lo,cl))
            except Exception: continue
    rows.sort(key=lambda x:x[0])
    # deterministic de-duplication by day
    return {r[0]:r[1:] for r in rows}

def load_funding(symbol):
    out=[]
    for ym in months():
        key=f"data/futures/um/monthly/fundingRate/{symbol}/{symbol}-fundingRate-{ym}.zip"
        try: data=get_zip_csv(key)
        except Exception: continue
        for r in data:
            # Binance USD-M fundingRate schema:
            # calc_time, funding_interval_hours, last_funding_rate
            if len(r)<3: continue
            try:
                ts=int(float(r[0]))
                interval_hours=float(r[1])
                rate=float(r[2])
                if interval_hours <= 0 or abs(rate) > 0.05:
                    raise ValueError(f"implausible funding row: {r[:3]}")
                out.append((ts,rate))
            except (ValueError, TypeError, IndexError):
                # Header rows are expected; malformed numeric rows are rejected
                # by the caller's data-quality audit rather than misread as rates.
                if r and r[0].strip().lower() not in ("calc_time",):
                    raise
    return sorted(set(out))

def main():
    t0=time.time()
    symbols=list_symbols()
    print(f"symbols={len(symbols)}; loading daily archives",flush=True)
    daily={}
    errors=[]
    with cf.ThreadPoolExecutor(max_workers=32) as ex:
        fut={ex.submit(load_daily,s):s for s in symbols}
        for i,f in enumerate(cf.as_completed(fut),1):
            s=fut[f]
            try:
                x=f.result()
                if x: daily[s]=x
            except Exception as e: errors.append({"symbol":s,"error":repr(e)})
            if i%100==0: print(f"daily loaded {i}/{len(symbols)}",flush=True)
    days=[]; d=START
    while d<=END:
        days.append(d); d+=dt.timedelta(days=1)
    # ranking: trailing 24h close-to-close return known before today's open.
    rankings={}
    selected=set(["BTCUSDT"])
    for day in days:
        prev=day-dt.timedelta(days=1); prev2=day-dt.timedelta(days=2)
        vals=[]
        for s,series in daily.items():
            a=series.get(prev); b=series.get(prev2); today=series.get(day)
            if a and b and today and b[3]>0 and today[0]>0:
                vals.append((s,a[3]/b[3]-1.0))
        vals.sort(key=lambda z:(-z[1],z[0]))
        if len(vals)<2*N_SIDE: continue
        longs=[s for s,r in vals[:N_SIDE]]
        shorts=[s for s,r in vals[-N_SIDE:]]
        rankings[day]=(longs,shorts)
        selected.update(longs); selected.update(shorts)
    print(f"rankings={len(rankings)} selected_union={len(selected)}; loading funding",flush=True)
    funding={}
    with cf.ThreadPoolExecutor(max_workers=24) as ex:
        fut={ex.submit(load_funding,s):s for s in sorted(selected)}
        for i,f in enumerate(cf.as_completed(fut),1):
            s=fut[f]
            try: funding[s]=f.result()
            except Exception as e: errors.append({"funding_symbol":s,"error":repr(e)})
            if i%50==0: print(f"funding loaded {i}/{len(selected)}",flush=True)

    equity=INITIAL; peak=INITIAL; maxdd=0.0
    prev_weights={}; turnover=fees=slippage=funding_pnl=0.0
    maintenance_margin_rate=0.005; liquidation_fee_rate=0.01
    liquidated=False; liquidation_day=None; liquidation_equity=None; liquidation_fees=0.0
    daily_curve=[]; rebalances=0; long_contrib=defaultdict(float); short_contrib=defaultdict(float)
    sl_exits=0; tp_exits=0; stop_tp_exit_costs=0.0
    holdings_count=0; equity_by_day={}; funding_events=0; funding_rate_min=None; funding_rate_max=None
    for day in days:
        if liquidated or equity <= 0: break
        if day not in rankings: continue
        longs,shorts=rankings[day]
        # Need today's OHLC and next day's open to calculate a full holding interval.
        nextday=day+dt.timedelta(days=1)
        if any(day not in daily.get(s,{}) or nextday not in daily.get(s,{}) for s in longs+shorts): continue
        weights={s:0.075 for s in longs}  # 1.5x gross: 0.75x long + 0.75x short
        weights.update({s:-0.075 for s in shorts})
        # Daily rebalance trades from previous target to today's target.
        names=set(prev_weights)|set(weights)
        traded=sum(abs(weights.get(s,0)-prev_weights.get(s,0))*equity for s in names)
        turnover+=traded
        fee=traded*FEE; slip=traded*SLIP
        if traded < -1e-10 or fee < -1e-10 or slip < -1e-10:
            raise AssertionError("negative turnover/commission/slippage")
        equity-=fee+slip; fees+=fee; slippage+=slip
        if equity <= 0:
            equity=0.0; liquidated=True; liquidation_day=day.isoformat(); liquidation_equity=0.0
            break
        # Funding cashflow during this UTC day, signed from position holder perspective.
        day_start=int(dt.datetime.combine(day,dt.time(),tzinfo=dt.timezone.utc).timestamp()*1000)
        day_end=day_start+86400000
        fp=0.0
        for s,w in weights.items():
            if not w: continue
            notion=abs(w)*equity
            for ts,rate in funding.get(s,[]):
                if day_start <= ts < day_end:
                    # Positive funding: longs pay, shorts receive.
                    fp += (-1 if w>0 else 1)*notion*rate
                    funding_events += 1
                    funding_rate_min = rate if funding_rate_min is None else min(funding_rate_min,rate)
                    funding_rate_max = rate if funding_rate_max is None else max(funding_rate_max,rate)
        equity+=fp; funding_pnl+=fp
        # Funding is a cashflow: insolvency/maintenance must be checked BEFORE
        # calculating PnL from prices, otherwise negative equity flips notionals.
        if equity <= 0:
            equity=0.0; liquidated=True; liquidation_day=day.isoformat()
            liquidation_equity=0.0; prev_weights={}
            daily_curve.append({"date":day.isoformat(),"equity":0.0,"adverse_equity":0.0})
            break
        gross_after_funding=sum(abs(w)*equity for w in weights.values())
        if equity <= gross_after_funding*maintenance_margin_rate:
            liquidation_fees=min(equity,max(0.0,gross_after_funding*liquidation_fee_rate))
            equity=max(0.0,equity-liquidation_fees)
            liquidated=True; liquidation_day=day.isoformat(); liquidation_equity=equity
            prev_weights={}
            daily_curve.append({"date":day.isoformat(),"equity":round(equity,10),"adverse_equity":round(equity,10)})
            break
        # Daily OHLC stop/target proxy. ROE thresholds are converted to price moves
        # by leverage; if both SL and TP are touched in one candle, SL wins.
        adverse_pnl=0.0; close_pnl=0.0
        exited_today=set()
        for s,w in weights.items():
            o,h,l,c=daily[s][day]
            no,_,_,_ = daily[s][nextday]  # non-overlapping open-to-open holding interval
            notion=abs(w)*equity
            if w>0:
                sl_hit = l <= o*(1.0-SL_MOVE)
                tp_hit = h >= o*(1.0+TP_MOVE)
                adverse_ret=max(l/o-1.0,-SL_MOVE)
                if sl_hit:
                    ret=-SL_MOVE; sl_exits+=1; exited_today.add(s)
                elif tp_hit:
                    ret=TP_MOVE; tp_exits+=1; exited_today.add(s)
                else:
                    ret=no/o-1.0
                adverse_pnl += notion*adverse_ret
                p=notion*ret
                long_contrib[s]+=p
            else:
                sl_hit = h >= o*(1.0+SL_MOVE)
                tp_hit = l <= o*(1.0-TP_MOVE)
                adverse_ret=max(o/h-1.0,-SL_MOVE)
                if sl_hit:
                    ret=-SL_MOVE; sl_exits+=1; exited_today.add(s)
                elif tp_hit:
                    ret=TP_MOVE; tp_exits+=1; exited_today.add(s)
                else:
                    ret=o/no-1.0
                adverse_pnl += notion*adverse_ret
                p=notion*ret
                short_contrib[s]+=p
            close_pnl += p
        if exited_today:
            exit_notional=sum(abs(weights[s])*equity for s in exited_today)
            exit_cost=exit_notional*(FEE+SLIP)
            equity-=exit_cost; fees+=exit_notional*FEE; slippage+=exit_notional*SLIP
            stop_tp_exit_costs+=exit_cost
        adverse_equity=equity+adverse_pnl
        active_weights={s:w for s,w in weights.items() if s not in exited_today}
        gross_notional=sum(abs(w)*equity for w in active_weights.values())
        peak=max(peak,equity,adverse_equity)
        maxdd=min(maxdd,adverse_equity/peak-1 if peak else 0)
        maintenance= gross_notional*maintenance_margin_rate
        if adverse_equity <= maintenance:
            liquidation_fees=max(0.0,gross_notional*liquidation_fee_rate)
            equity=max(0.0,adverse_equity-liquidation_fees)
            liquidated=True; liquidation_day=day.isoformat(); liquidation_equity=equity
        else:
            close_equity=equity+close_pnl
            if close_equity <= gross_notional*maintenance_margin_rate:
                liquidation_fees=max(0.0,gross_notional*liquidation_fee_rate)
                equity=max(0.0,close_equity-liquidation_fees)
                liquidated=True; liquidation_day=day.isoformat(); liquidation_equity=equity
            else:
                equity=close_equity
        peak=max(peak,equity)
        maxdd=min(maxdd,equity/peak-1 if peak else 0)
        daily_curve.append({"date":day.isoformat(),"equity":round(equity,10),"adverse_equity":round(adverse_equity,10)})
        if liquidated:
            prev_weights={}
            break
        equity_by_day[day]=equity
        prev_weights=active_weights
        rebalances+=1; holdings_count+=len(weights)
    # Close remaining exposure at end, charging exit costs.
    if prev_weights and not liquidated and equity > 0:
        exit_notional=sum(abs(w)*equity for w in prev_weights.values())
        exit_cost=exit_notional*(FEE+SLIP)
        equity-=exit_cost; fees+=exit_notional*FEE; slippage+=exit_notional*SLIP
    # BTC buy-and-hold reference using first/last available daily open.
    btc=daily.get("BTCUSDT",{})
    btc_days=sorted(d for d in btc if START<=d<=END)
    btc_final=INITIAL*(btc[btc_days[-1]][3]/btc[btc_days[0]][0]) if len(btc_days)>1 else None
    # Deterministic selection sanity benchmark: rotate sorted universe by day index.
    # Kept as a reference only; not used for acceptance.
    result={
      "experiment":"EXP-067","method":"daily top-10 gainers long / bottom-10 losers short; 1.5x; SL30% ROE / TP10% ROE",
      "status":"completed" if rebalances else "no_complete_rebalances",
      "archive_universe_proxy":True,"historical_exchangeInfo_verified":False,
      "period_start":START.isoformat(),"period_end":END.isoformat(),"initial_equity_usdt":INITIAL,
      "symbols_discovered":len(symbols),"symbols_with_daily_data":len(daily),
      "symbols_selected_at_least_once":len(selected),"ranking_days":len(rankings),"executed_rebalances":rebalances,
      "leverage":LEVERAGE,"stop_loss_roe_pct":SL_ROE*100,"take_profit_roe_pct":TP_ROE*100,
      "stop_loss_price_move_pct":SL_MOVE*100,"take_profit_price_move_pct":TP_MOVE*100,
      "stop_loss_exits":sl_exits,"take_profit_exits":tp_exits,"stop_tp_exit_costs_usdt":stop_tp_exit_costs,
      "average_holdings":holdings_count/rebalances if rebalances else None,
      "final_equity_usdt":max(0.0,equity),"net_return_pct":(max(0.0,equity)/INITIAL-1)*100,
      "liquidated":liquidated,"liquidation_day":liquidation_day,"liquidation_equity_usdt":liquidation_equity,
      "maintenance_margin_rate_proxy":maintenance_margin_rate,"liquidation_fee_rate_proxy":liquidation_fee_rate,
      "liquidation_fees_usdt":liquidation_fees,
      "accounting_invariants":{"equity_nonnegative":equity>=-1e-9,"turnover_nonnegative":turnover>=-1e-9,"commission_nonnegative":fees>=-1e-9,"slippage_nonnegative":slippage>=-1e-9},
      "max_drawdown_daily_adverse_ohlc_pct":maxdd*100,
      "drawdown_frequency":"daily adverse OHLC approximation; NOT hourly mark-price DD",
      "turnover_usdt":turnover,"commission_usdt":fees,"slippage_usdt":slippage,
      "funding_pnl_usdt":funding_pnl,"funding_coverage_symbols":sum(bool(x) for x in funding.values()),
      "funding_events_applied":funding_events,"funding_rate_min":funding_rate_min,"funding_rate_max":funding_rate_max,
      "funding_schema":"calc_time,funding_interval_hours,last_funding_rate; rate parsed from column index 2",
      "btc_buy_hold_final_usdt":btc_final,
      "long_price_pnl_total_usdt":sum(long_contrib.values()),
      "short_price_pnl_total_usdt":sum(short_contrib.values()),
      "long_symbol_price_pnl_usdt":[{"symbol":s,"price_pnl_usdt":p} for s,p in sorted(long_contrib.items(),key=lambda x:(-x[1],x[0]))],
      "short_symbol_price_pnl_usdt":[{"symbol":s,"price_pnl_usdt":p} for s,p in sorted(short_contrib.items(),key=lambda x:(-x[1],x[0]))],
      "top_long_contributors":sorted(long_contrib.items(),key=lambda x:(-x[1],x[0]))[:10],
      "worst_long_contributors":sorted(long_contrib.items(),key=lambda x:(x[1],x[0]))[:10],
      "top_short_contributors":sorted(short_contrib.items(),key=lambda x:(-x[1],x[0]))[:10],
      "worst_short_contributors":sorted(short_contrib.items(),key=lambda x:(x[1],x[0]))[:10],
      "daily_curve":daily_curve,"data_errors":errors[:100],
      "limitations":[
        "Liquidation is a conservative portfolio-level proxy using 0.5% maintenance margin and 1% liquidation fee; historical symbol-specific Binance risk tiers are unavailable.",
        "After liquidation the portfolio is frozen and no further rebalances are opened.",
        "Archive symbol presence is used as a listing proxy; historical exchangeInfo and exact perpetual contract status are not verified.",
        "Daily kline OHLC is used for adverse drawdown; it is not comparable to hourly adverse mark-price DD.",
        "Funding files are applied only for symbols selected in the portfolio; missing archive rows are treated as unavailable, not zero certainty.",
        "Daily candle close-to-close return ranks signals known before today's open; trades execute at today's open.",
        "No deterministic random control was implemented in this first executable pass."
      ],
      "runtime_seconds":round(time.time()-t0,2)
    }
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k not in ("daily_curve","top_long_contributors","top_short_contributors","data_errors","limitations")},indent=2),flush=True)
    if rebalances<80: raise SystemExit(f"Insufficient completed rebalances: {rebalances}; expected at least 80 for a 90-day smoke test")
if __name__=="__main__": main()
