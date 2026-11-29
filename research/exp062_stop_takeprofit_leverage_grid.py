#!/usr/bin/env python3
"""EXP-062 matched stop-loss / take-profit / leverage grid for MEAFLOW-72."""
import json
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
import funding_carry_liquidation as sim

SYMBOLS=["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
POLICY={"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}
LEVERAGES=[1.5]
STOP_LEVELS=[10.0,30.0]
TP_LEVELS=[10.0,30.0]

def compact(v):
    keys=("leverage","end_equity_usdt","net_return_pct","max_drawdown_pct","stop_loss_exits","take_profit_exits","liquidated","price_pnl_usdt","funding_pnl_usdt","trading_fees_usdt","slippage_usdt","market_regime_attribution")
    return {k:v[k] for k in keys}

def main():
    months=list(sim.months_between("2023-01","2026-10"))
    root=Path("research-output/exp062-shared-cache")
    data={}; errors={}
    with ThreadPoolExecutor(max_workers=8) as ex:
        futures={ex.submit(sim.load_symbol,s,months,root):s for s in SYMBOLS}
        for f in as_completed(futures):
            s=futures[f]
            try:
                _,fund,marks=f.result()
                if not fund or not marks: raise RuntimeError("empty funding or mark data")
                data[s]={"fund":fund,"marks":marks}
                print("LOADED",s,"funding",len(fund),"mark_bars",len(marks),flush=True)
            except Exception as e: errors[s]=str(e)
    if errors or len(data)!=len(SYMBOLS):
        raise RuntimeError("Incomplete frozen universe; aborting: "+json.dumps(errors))
    events=sorted(t for s in data for t in data[s]["fund"]
                  if sum(t in data[z]["fund"] and t in data[z]["marks"] for z in data)>=10)
    if len(events)<100: raise RuntimeError("Insufficient aligned funding events")
    period=(events[0],events[-1])
    common=dict(fee_bp=5,slip_bp=2,regime_policy=POLICY,sideways_action="hold")
    report={"experiment":"EXP-066 deterministic recheck","parent_strategy_sha":"a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1",
      "branch":"research/exp066-1p5x-deterministic-recheck",
      "period_utc":{"start":datetime.fromtimestamp(period[0]/1000,timezone.utc).isoformat(),
                    "end":datetime.fromtimestamp(period[-1]/1000,timezone.utc).isoformat()},
      "symbols":SYMBOLS,"initial_equity_usdt":100,"leverage_levels":LEVERAGES,
      "costs":{"commission_bp_one_way":5,"slippage_bp_one_way":2},
      "policy":POLICY,"sideways_action":"hold",
      "regime_definition":"Trailing 30-day BTC mark-price return > +5% bull, < -5% bear, otherwise sideways; insufficient history unknown.",
      "grid_definition":{"stop_only_roe_pct":STOP_LEVELS,"take_profit_only_roe_pct":TP_LEVELS,
        "combined_stop_and_tp_roe_pct":[[s,t] for s in STOP_LEVELS for t in TP_LEVELS],
        "control":"No stop and no take-profit at each leverage"},
      "results":{},"comparisons":{},"determinism_note":"Loaded data dictionary is rebuilt in sorted symbol order before any simulator loops; symbol ranking tie-breaks use deterministic lexical symbol order."}
    for lev in LEVERAGES:
        baseline=sim.run(data,period,lev=lev,**common)
        baseline_key=f"{lev:g}x|baseline_no_SL_no_TP"
        report["results"][baseline_key]=baseline
        variants=[]
        for s in STOP_LEVELS:
            variants.append((f"SL{s:g}_only",s,None))
        for t in TP_LEVELS:
            variants.append((f"TP{t:g}_only",None,t))
        for s in STOP_LEVELS:
            for t in TP_LEVELS:
                variants.append((f"SL{s:g}_TP{t:g}",s,t))
        for name,sl,tp in variants:
            v=sim.run(data,period,lev=lev,stop_loss_roe=sl,take_profit_roe=tp,**common)
            key=f"{lev:g}x|{name}"
            v["comparison_to_same_leverage_baseline"]={
              "final_equity_delta_usdt":round(v["end_equity_usdt"]-baseline["end_equity_usdt"],6),
              "net_return_delta_percentage_points":round(v["net_return_pct"]-baseline["net_return_pct"],4),
              "max_drawdown_improvement_percentage_points":round(v["max_drawdown_pct"]-baseline["max_drawdown_pct"],4),
              "passes_dual_gate":v["net_return_pct"]>baseline["net_return_pct"] and v["max_drawdown_pct"]>baseline["max_drawdown_pct"]}
            report["results"][key]=v
            variants.append if False else None
            print("EXP061_RESULT",key,json.dumps(compact(v),separators=(",",":")),flush=True)
    # Same rule across leverage levels: compare each candidate to its own leverage baseline,
    # and expose the 1x/3x risk-return contrast without treating 3x as a free return multiplier.
    for lev in LEVERAGES:
        base=report["results"][f"{lev:g}x|baseline_no_SL_no_TP"]
        for key,v in report["results"].items():
            if not key.startswith(f"{lev:g}x|") or key.endswith("baseline_no_SL_no_TP"): continue
            report["comparisons"][key]={"passes_dual_gate":v["comparison_to_same_leverage_baseline"]["passes_dual_gate"],
              "delta_final_equity_usdt":v["comparison_to_same_leverage_baseline"]["final_equity_delta_usdt"],
              "delta_net_return_pp":v["comparison_to_same_leverage_baseline"]["net_return_delta_percentage_points"],
              "max_drawdown_improvement_pp":v["comparison_to_same_leverage_baseline"]["max_drawdown_improvement_percentage_points"]}
    report["method"]="Same frozen Binance Vision dataset and event timestamps for all candidates. SL/TP thresholds are ROE percentages of position initial margin. SL checks hourly adverse mark (long low/short high); TP checks favorable mark (long high/short low). If both thresholds are touched in the same hourly candle, SL executes first (conservative OHLC ambiguity rule). Exit fill includes adverse one-way slippage and commission. Liquidation stress check precedes both exits."
    report["limitations"]=["Hourly OHLC cannot reconstruct intrabar ordering or guarantee threshold fills through gaps.",
      "Static 0.5% maintenance margin and 1% liquidation fee proxy; not Binance symbol/leverage brackets.",
      "Cross-portfolio margin simulator approximation; not exchange liquidation engine.",
      "Fixed 13-symbol universe may carry survivorship/listing-history bias.",
      "Full-history results are in-sample; any apparent winner requires chronological OOS validation.",
      "A stop/target exit can be followed by a later strategy rebalance; no same-candle re-entry occurs in the hourly exit loop."]
    Path("research-results").mkdir(exist_ok=True)
    Path("research-results/exp066_1p5x_deterministic_recheck.json").write_text(json.dumps(report,indent=2))
    print("REPORT research-results/exp066_1p5x_deterministic_recheck.json",flush=True)

if __name__=="__main__": main()
