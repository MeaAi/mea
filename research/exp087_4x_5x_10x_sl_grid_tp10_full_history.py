#!/usr/bin/env python3
"""EXP-087: full-history 4x/5x/10x SL grid paired with fixed TP10."""
import json
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
import funding_carry_liquidation as sim

SYMBOLS = ["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
POLICY = {"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}
LEVERAGES = [4.0, 5.0, 10.0]
STOP_LEVELS = [5.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0]
TAKE_PROFIT = 10.0

def compact(v):
    keys = ("leverage","end_equity_usdt","net_return_pct","max_drawdown_pct",
            "stop_loss_exits","take_profit_exits","liquidated","liquidation_time_utc",
            "price_pnl_usdt","funding_pnl_usdt","trading_fees_usdt","slippage_usdt",
            "rebalance_count","hourly_adverse_checks","market_regime_attribution")
    return {k:v.get(k) for k in keys}

def main():
    months = list(sim.months_between("2022-12", "2026-10"))
    start_ms = int(datetime(2023,1,1,tzinfo=timezone.utc).timestamp()*1000)
    end_ms = int(datetime(2026,11,1,tzinfo=timezone.utc).timestamp()*1000)
    root = Path("research-output/exp086-full-history-cache")
    loaded, errors = {}, {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(sim.load_symbol, s, months, root):s for s in SYMBOLS}
        for future in as_completed(futures):
            sym = futures[future]
            try:
                _, funding, marks = future.result()
                if not funding or not marks:
                    raise RuntimeError("empty funding or mark archive")
                loaded[sym] = {"fund":funding,"marks":marks}
                print("LOADED",sym,"funding",len(funding),"mark_bars",len(marks),flush=True)
            except Exception as exc:
                errors[sym] = str(exc)
    if errors or len(loaded) != len(SYMBOLS):
        raise RuntimeError("Incomplete fixed MEAFLOW72 universe; aborting rather than silently changing symbols: "+json.dumps(errors))
    data = {s:loaded[s] for s in SYMBOLS}
    events = sorted(t for s in SYMBOLS for t in data[s]["fund"]
                    if start_ms <= t < end_ms
                    and sum(t in data[z]["fund"] and t in data[z]["marks"] for z in SYMBOLS) >= 10)
    if len(events) < 100:
        raise RuntimeError("Insufficient aligned funding events")
    period = (start_ms, end_ms - 1)
    report = {
        "experiment":"EXP-087 — MEAFLOW72 copy, 4x/5x/10x SL5/40/50/60/70/80/90 paired with fixed TP10, full-history replay",
        "protected_parent_sha":"a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1",
        "code_base":"Copied from EXP-081 full-history driver and same frozen simulator; only SL grid and report/cache labels changed.",
        "period_utc":{"start":"2023-01-01T00:00:00+00:00","end_exclusive":"2026-11-01T00:00:00+00:00","scoring_days":1400},
        "warmup":"December 2022 archives supply trailing 30-day BTC regime history and 7-day funding lookback.",
        "symbols":SYMBOLS,"initial_equity_usdt":100.0,"leverages":LEVERAGES,
        "costs":{"commission_bp_one_way":5,"slippage_bp_one_way":2},
        "regime_policy":POLICY,"sideways_action":"hold",
        "regime_definition":"Trailing 30-day BTC mark-price return > +5% bull, < -5% bear, otherwise sideways; insufficient history unknown.",
        "threshold_definition":"SL/TP are ROE percentages of position initial margin, not raw underlying price percentages.",
        "execution":"Hourly mark-price OHLC; liquidation stress check first; SL uses adverse extreme; TP uses favorable extreme; SL wins if both thresholds touched in same hourly candle; exit includes one-way slippage and commission.",
        "acceptance":"Each SLx+TP10 candidate must improve both net return and max adverse-mark drawdown versus the no-SL/no-TP baseline at the same leverage.",
        "results":{},"comparisons":{}
    }
    for lev in LEVERAGES:
        lev_label = f"{lev:g}x"
        common = dict(lev=lev, fee_bp=5, slip_bp=2,
                      regime_policy=POLICY, sideways_action="hold")
        configs = [(f"{lev_label}_baseline_no_SL_no_TP", None, None)]
        configs += [(f"{lev_label}_SL{int(sl)}_TP10", sl, TAKE_PROFIT) for sl in STOP_LEVELS]
        baseline = None
        for name, sl, tp in configs:
            result = sim.run(data, period, stop_loss_roe=sl, take_profit_roe=tp, **common)
            report["results"][name] = result
            if sl is None and tp is None:
                baseline = result
            print("EXP087_RESULT",name,json.dumps(compact(result),separators=(",",":")),flush=True)
        for name, _, _ in configs[1:]:
            result = report["results"][name]
            report["comparisons"][name] = {
                "matched_baseline": f"{lev_label}_baseline_no_SL_no_TP",
                "delta_final_equity_usdt":round(result["end_equity_usdt"]-baseline["end_equity_usdt"],6),
                "delta_net_return_pp":round(result["net_return_pct"]-baseline["net_return_pct"],4),
                "max_drawdown_improvement_pp":round(result["max_drawdown_pct"]-baseline["max_drawdown_pct"],4),
                "passes_dual_gate":result["net_return_pct"]>baseline["net_return_pct"] and result["max_drawdown_pct"]>baseline["max_drawdown_pct"]
            }
    report["limitations"] = [
        "Research replay only; not live trading or an exchange execution guarantee.",
        "Hourly OHLC cannot reconstruct intrabar order or gap fills.",
        "Static 0.5% maintenance margin and 1% liquidation-fee proxy are not Binance symbol-specific leverage brackets or its exact liquidation engine.",
        "Cross-portfolio margin approximation; historical symbol-specific margin tiers are not reconstructed.",
        "Fixed 13-symbol universe may contain survivorship/listing-history bias.",
        "Full historical window is an in-sample aggregate; no candidate is promoted without chronological out-of-sample validation and accounting audit."
    ]
    Path("research-results").mkdir(exist_ok=True)
    out = Path("research-results/exp087_4x_5x_10x_sl_grid_tp10_full_history.json")
    out.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("REPORT",out,flush=True)

if __name__ == "__main__":
    main()
