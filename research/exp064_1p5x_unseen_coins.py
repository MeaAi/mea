#!/usr/bin/env python3
"""EXP-064: 1.5x SL30+TP10 on an unseen-altcoin universe; BTC is benchmark only."""
import json, math
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
import funding_carry_liquidation as sim

# None of these tradable symbols appeared in the earlier 13-symbol research universe.
TRADE_SYMBOLS = ["ARBUSDT","SUIUSDT","SEIUSDT","TIAUSDT","WIFUSDT","1000PEPEUSDT","JUPUSDT","ONDOUSDT"]
# BTC is loaded only for the causal market-regime benchmark and is never traded.
START_MONTH = {
    "BTCUSDT":"2023-01",
    "ARBUSDT":"2023-03",
    "SUIUSDT":"2023-05",
    "SEIUSDT":"2023-08",
    "TIAUSDT":"2023-10",
    "WIFUSDT":"2023-12",
    "1000PEPEUSDT":"2023-05",
    "JUPUSDT":"2024-01",
    "ONDOUSDT":"2024-01",
}
END_MONTH = "2026-10"
SYMBOLS = ["BTCUSDT"] + TRADE_SYMBOLS
POLICY = {"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}
LEVERAGE, STOP_ROE, TP_ROE = 1.5, 30.0, 10.0

def load_available_months(symbol, end_month, root):
    funding, marks, successful = {}, {}, []
    months = list(sim.months_between(START_MONTH[symbol], end_month))
    for month in months:
        fn=f"{symbol}-fundingRate-{month}.zip"
        fp=root/"cache"/symbol/"funding"/fn
        mn=f"{symbol}-1h-{month}.zip"
        mp=root/"cache"/symbol/"mark"/mn
        try:
            sim.verified_download(f"{sim.BASE}/fundingRate/{symbol}/{fn}",fp)
            sim.verified_download(f"{sim.BASE}/markPriceKlines/{symbol}/1h/{mn}",mp)
            f=sim.readzip(fp,"fund"); m=sim.readzip(mp,"mark")
            if f and m:
                funding.update(f); marks.update(m); successful.append(month)
        except Exception as exc:
            # Listing-month archives can be absent/partial. Missing months are
            # tolerated only if the final common event window remains adequate.
            print("MONTH_UNAVAILABLE",symbol,month,str(exc)[:180],flush=True)
            fp.unlink(missing_ok=True); mp.unlink(missing_ok=True)
    if len(funding)<100 or len(marks)<100:
        raise RuntimeError(f"Insufficient history for {symbol}: funding={len(funding)} marks={len(marks)}")
    return symbol, funding, marks, successful

def pack(v):
    keys=("leverage","end_equity_usdt","net_return_pct","max_drawdown_pct",
          "stop_loss_exits","take_profit_exits","liquidated","liquidation_time_utc",
          "price_pnl_usdt","funding_pnl_usdt","trading_fees_usdt","slippage_usdt",
          "market_regime_attribution","symbol_attribution")
    return {k:v.get(k) for k in keys}

def main():
    root=Path("research-output/exp064-unseen-cache")
    loaded, errors, month_coverage = {}, {}, {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures={pool.submit(load_available_months,s,END_MONTH,root):s for s in SYMBOLS}
        for future in as_completed(futures):
            symbol=futures[future]
            try:
                _,fund,marks,months=future.result()
                loaded[symbol]={"fund":fund,"marks":marks}
                month_coverage[symbol]={"first_month":months[0],"last_month":months[-1],"months_loaded":len(months)}
                print("LOADED",symbol,"funding",len(fund),"mark_bars",len(marks),flush=True)
            except Exception as exc:
                errors[symbol]=str(exc)
    if errors or len(loaded)!=len(SYMBOLS):
        raise RuntimeError("Incomplete unseen universe; aborting: "+json.dumps(errors))
    # Fixed insertion order regardless of asynchronous download completion.
    data={s:loaded[s] for s in SYMBOLS}
    min_count=math.ceil(.8*len(SYMBOLS))
    aligned=sorted(t for t in set().union(*(set(data[s]["fund"]) for s in SYMBOLS))
                   if sum(t in data[s]["fund"] and t in data[s]["marks"] for s in SYMBOLS)>=min_count)
    if len(aligned)<100: raise RuntimeError("Insufficient common funding events")
    period=(aligned[0],aligned[-1])
    common=dict(fee_bp=5,slip_bp=2,regime_policy=POLICY,sideways_action="hold",
                trade_universe=TRADE_SYMBOLS)
    baseline=sim.run(data,period,lev=LEVERAGE,**common)
    candidate=sim.run(data,period,lev=LEVERAGE,stop_loss_roe=STOP_ROE,
                      take_profit_roe=TP_ROE,**common)
    comparison={
      "final_equity_delta_usdt":round(candidate["end_equity_usdt"]-baseline["end_equity_usdt"],6),
      "net_return_delta_percentage_points":round(candidate["net_return_pct"]-baseline["net_return_pct"],4),
      "max_drawdown_improvement_percentage_points":round(candidate["max_drawdown_pct"]-baseline["max_drawdown_pct"],4),
      "passes_dual_gate":candidate["net_return_pct"]>baseline["net_return_pct"] and candidate["max_drawdown_pct"]>baseline["max_drawdown_pct"]
    }
    report={
      "experiment":"EXP-064","branch":"research/exp064-1p5x-unseen-coins",
      "parent_strategy_sha":"a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1",
      "source_experiment":"EXP-063 deterministic simulator; unseen tradable universe",
      "period_utc":{"start":datetime.fromtimestamp(period[0]/1000,timezone.utc).isoformat(),
                    "end":datetime.fromtimestamp(period[1]/1000,timezone.utc).isoformat()},
      "initial_equity_usdt":100,"leverage":LEVERAGE,"stop_loss_roe_pct":STOP_ROE,
      "take_profit_roe_pct":TP_ROE,"fee_bp_one_way":5,"slippage_bp_one_way":2,
      "trade_symbols":TRADE_SYMBOLS,"benchmark_only_symbols":["BTCUSDT"],
      "symbol_month_coverage":month_coverage,"aligned_event_count":len(aligned),
      "minimum_symbols_per_event":min_count,"regime_policy":POLICY,
      "baseline":pack(baseline),"candidate":pack(candidate),"comparison":comparison,
      "data_source":"Official public Binance Vision USD-M monthly fundingRate and 1h markPriceKlines",
      "limitations":["BTC is used only as the regime benchmark, not traded.",
        "Historical window begins when at least 80% of the nine loaded symbols have aligned funding and mark data; not all assets existed in 2023.",
        "Hourly OHLC execution and static 0.5% maintenance-margin/1% liquidation-fee proxy are approximate, not Binance's exact liquidation engine.",
        "In-sample historical test; unseen means absent from prior experiment universes, not future out-of-sample data.",
        "No spread/market-impact model beyond fixed 2 bp one-way slippage."]
    }
    Path("research-results").mkdir(exist_ok=True)
    out=Path("research-results/exp064_1p5x_unseen_coins.json")
    out.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("FINAL_REPORT",out,flush=True)
    print(json.dumps({"period":report["period_utc"],"baseline":report["baseline"],
                      "candidate":report["candidate"],"comparison":comparison},separators=(",",":")),flush=True)

if __name__=="__main__": main()
