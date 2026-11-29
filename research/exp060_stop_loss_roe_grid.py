#!/usr/bin/env python3
"""EXP-060: isolated hourly ROE stop-loss grid for protected MEAFLOW-72."""
import json
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
import funding_carry_liquidation as sim

SYMBOLS=["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
POLICY={"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}
STOP_LEVELS=[5.0,10.0,15.0,20.0,30.0]

def main():
    months=list(sim.months_between("2023-01","2026-10"))
    root=Path("research-output/exp060-shared-cache")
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
    common=dict(lev=1.0,fee_bp=5,slip_bp=2,regime_policy=POLICY,sideways_action="hold")
    baseline=sim.run(data,period,**common)
    results={}
    for level in STOP_LEVELS:
        result=sim.run(data,period,**common,stop_loss_roe=level)
        result["comparison"]={
            "final_equity_delta_usdt":round(result["end_equity_usdt"]-baseline["end_equity_usdt"],6),
            "net_return_delta_percentage_points":round(result["net_return_pct"]-baseline["net_return_pct"],4),
            "max_drawdown_improvement_percentage_points":round(result["max_drawdown_pct"]-baseline["max_drawdown_pct"],4),
            "passes_dual_gate":result["net_return_pct"]>baseline["net_return_pct"] and result["max_drawdown_pct"]>baseline["max_drawdown_pct"]
        }
        results[f"stop_{level:g}_pct_roe"]=result
        print("EXP060_RESULT",level,json.dumps(result,separators=(",",":")),flush=True)
    out={
        "experiment":"EXP-060","parent_strategy_sha":"a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1",
        "branch":"research/exp060-stop-loss-roe-grid",
        "period_utc":{"start":datetime.fromtimestamp(period[0]/1000,timezone.utc).isoformat(),
                      "end":datetime.fromtimestamp(period[-1]/1000,timezone.utc).isoformat()},
        "symbols":SYMBOLS,"initial_equity_usdt":100,"leverage":1.0,
        "costs":{"commission_bp_one_way":5,"slippage_bp_one_way":2},
        "policy":POLICY,"sideways_action":"hold",
        "regime_definition":"Trailing 30-day BTC mark-price return > +5% bull, < -5% bear, otherwise sideways; insufficient history unknown.",
        "baseline_no_stop":baseline,"stop_loss_results":results,
        "method":"Stop-loss threshold is a positive ROE percentage of position initial margin. For longs trigger on hourly mark low; for shorts trigger on hourly mark high. Exit at stop threshold with adverse one-way slippage and exit commission. Liquidation stress check has priority. Same dataset/cache and event timestamps for baseline and all candidates.",
        "limitations":["Hourly OHLC cannot reconstruct intrabar ordering or guarantee stop fill at threshold during gaps.",
                       "Static 0.5% maintenance margin and 1% liquidation fee proxy, not Binance symbol/leverage brackets.",
                       "Cross-portfolio simulator approximation; no exchange-specific margin engine.",
                       "Fixed universe may carry survivorship/listing-history bias.",
                       "Full-history results are in-sample; any apparent winner requires chronological OOS validation.",
                       "Hourly adverse drawdown is recorded using the full adverse candle extreme before stop execution, conservatively penalizing stop candidates."]
    }
    Path("research-results").mkdir(exist_ok=True)
    Path("research-results/exp060_stop_loss_roe_grid.json").write_text(json.dumps(out,indent=2))
    print("REPORT research-results/exp060_stop_loss_roe_grid.json",flush=True)

if __name__=="__main__": main()
