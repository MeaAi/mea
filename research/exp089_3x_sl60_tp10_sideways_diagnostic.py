#!/usr/bin/env python3
"""EXP-089: isolate sideways handling for 3x SL60+TP10."""
import json
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
import funding_carry_liquidation as sim

SYMBOLS = ["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
POLICIES = {
    "hold_existing_positions": ({"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}, "hold"),
    "flat_at_regime_rebalance": ({"bull":"both","bear":"short_only","sideways":"flat","unknown":"flat"}, "flat"),
    "immediate_flat_on_first_sideways_hour": ({"bull":"both","bear":"short_only","sideways":"flat","unknown":"flat"}, "immediate_flat"),
}
def compact(v):
    keys=("end_equity_usdt","net_return_pct","max_drawdown_pct","stop_loss_exits","take_profit_exits",
          "liquidated","liquidation_time_utc","price_pnl_usdt","funding_pnl_usdt","trading_fees_usdt",
          "slippage_usdt","rebalance_count","hourly_adverse_checks","hourly_sideways_exits",
          "market_regime_attribution","entry_regime_attribution")
    return {k:v.get(k) for k in keys}

def main():
    months=list(sim.months_between("2022-12","2026-10"))
    start_ms=int(datetime(2023,1,1,tzinfo=timezone.utc).timestamp()*1000)
    end_ms=int(datetime(2026,11,1,tzinfo=timezone.utc).timestamp()*1000)
    root=Path("research-output/exp089-full-history-cache")
    loaded,errors={},{}
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures={pool.submit(sim.load_symbol,s,months,root):s for s in SYMBOLS}
        for f in as_completed(futures):
            s=futures[f]
            try:
                _,fund,marks=f.result()
                if not fund or not marks: raise RuntimeError("empty funding or mark archive")
                loaded[s]={"fund":fund,"marks":marks}
                print("LOADED",s,"funding",len(fund),"mark_bars",len(marks),flush=True)
            except Exception as e: errors[s]=str(e)
    if errors or len(loaded)!=len(SYMBOLS):
        raise RuntimeError("Incomplete fixed universe; aborting: "+json.dumps(errors))
    data={s:loaded[s] for s in SYMBOLS}
    report={
      "experiment":"EXP-089 3x SL60 TP10 sideways-policy causal diagnostic",
      "period_utc":{"start":"2023-01-01T00:00:00+00:00","end_exclusive":"2026-11-01T00:00:00+00:00","scoring_days":1400},
      "warmup":"December 2022",
      "symbols":SYMBOLS,"initial_equity_usdt":100.0,"leverage":3.0,
      "costs":{"commission_bp_one_way":5,"slippage_bp_one_way":2},
      "common_strategy":{"stop_loss_roe":60.0,"take_profit_roe":10.0,"lookback_days":7,"rebalance_days":7,"tail_fraction":0.20},
      "regime_definition":"Trailing 30-day BTC mark-price return > +5% bull, < -5% bear, otherwise sideways; insufficient history unknown.",
      "execution":"Hourly mark-price OHLC; liquidation stress first; SL adverse extreme; TP favorable extreme; SL wins same-candle conflict.",
      "results":{}
    }
    common=dict(lev=3.0,fee_bp=5,slip_bp=2,stop_loss_roe=60.0,take_profit_roe=10.0)
    for name,(policy,sideways_action) in POLICIES.items():
        v=sim.run(data,(start_ms,end_ms-1),regime_policy=policy,sideways_action=sideways_action,**common)
        report["results"][name]=v
        print("EXP089_RESULT",name,json.dumps(compact(v),separators=(",",":")),flush=True)
    out=Path("research-results/exp089_3x_sl60_tp10_sideways_diagnostic.json")
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("REPORT",out,flush=True)
if __name__=="__main__": main()
