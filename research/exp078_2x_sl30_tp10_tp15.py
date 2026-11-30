#!/usr/bin/env python3
"""EXP-078: 2x MEAFLOW-72 copy, SL30 with TP10 vs TP15."""
import json
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
import funding_carry_liquidation as sim

SYMBOLS = ["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
POLICY = {"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}
LEVERAGE = 2.0
STOP_ROE = 30.0
TAKE_PROFITS = [10.0, 15.0]

def compact(v):
    keys = ("leverage","end_equity_usdt","net_return_pct","max_drawdown_pct",
            "stop_loss_exits","take_profit_exits","liquidated","liquidation_time_utc",
            "price_pnl_usdt","funding_pnl_usdt","trading_fees_usdt","slippage_usdt",
            "rebalance_count","hourly_adverse_checks","market_regime_attribution")
    return {k:v.get(k) for k in keys}

def main():
    months = ["2026-07","2026-08","2026-09","2026-10"]
    start_ms = int(datetime(2026,8,3,tzinfo=timezone.utc).timestamp()*1000)
    end_ms = int(datetime(2026,11,1,tzinfo=timezone.utc).timestamp()*1000)
    root = Path("research-output/exp078-shared-cache")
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
        raise RuntimeError("Incomplete frozen MEAFLOW72 universe; aborting: "+json.dumps(errors))
    data = {s:loaded[s] for s in SYMBOLS}
    events = sorted(t for s in SYMBOLS for t in data[s]["fund"]
                    if start_ms <= t < end_ms
                    and sum(t in data[z]["fund"] and t in data[z]["marks"] for z in SYMBOLS) >= 10)
    if len(events) < 100:
        raise RuntimeError("Insufficient aligned funding events")
    period = (start_ms, end_ms - 1)
    common = dict(lev=LEVERAGE, fee_bp=5, slip_bp=2,
                  regime_policy=POLICY, sideways_action="hold")
    configs = [
        ("2x_baseline_no_SL_no_TP", None, None),
        ("2x_SL30_only", STOP_ROE, None),
        ("2x_SL30_TP10", STOP_ROE, 10.0),
        ("2x_SL30_TP15", STOP_ROE, 15.0),
    ]
    report = {
        "experiment":"EXP-078 — MEAFLOW72 isolated-copy 2x SL30 TP10 vs TP15",
        "protected_parent_sha":"a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1",
        "code_base":"isolated EXP-062 SL/TP-capable simulator; strategy logic and symbol universe retained",
        "warmup":"July 2026 archives loaded to supply trailing 30-day BTC regime history and 7-day funding lookback before 2026-08-03.",
        "period_utc":{"start":"2026-08-03T00:00:00+00:00","end_exclusive":"2026-11-01T00:00:00+00:00","scoring_days":90},
        "symbols":SYMBOLS,"initial_equity_usdt":100.0,"leverage":LEVERAGE,
        "costs":{"commission_bp_one_way":5,"slippage_bp_one_way":2},
        "regime_policy":POLICY,"sideways_action":"hold",
        "regime_definition":"Trailing 30-day BTC mark-price return > +5% bull, < -5% bear, otherwise sideways; insufficient history unknown.",
        "threshold_definition":"SL and TP are ROE percentages of position initial margin (30% SL; 10% or 15% TP), not raw underlying price percentages.",
        "execution":"Hourly mark-price OHLC; liquidation stress check first; SL uses adverse extreme; TP uses favorable extreme; SL wins if both thresholds touched in same hourly candle; exit includes one-way slippage and commission.",
        "acceptance":"Compare SL30+TP10 and SL30+TP15 against the same 2x no-SL/no-TP baseline. Both net return must increase and max drawdown must become less negative to pass the strict dual gate. SL30-only is a diagnostic control.",
        "results":{},"comparisons":{}
    }
    baseline = None
    for name, sl, tp in configs:
        result = sim.run(data, period, stop_loss_roe=sl, take_profit_roe=tp, **common)
        report["results"][name] = result
        if name == "2x_baseline_no_SL_no_TP":
            baseline = result
        print("EXP078_RESULT",name,json.dumps(compact(result),separators=(",",":")),flush=True)
    for name, _, _ in configs[1:]:
        result = report["results"][name]
        report["comparisons"][name] = {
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
        "Full-history results are in-sample; no candidate is promoted without chronological OOS validation and accounting audit."
    ]
    Path("research-results").mkdir(exist_ok=True)
    out = Path("research-results/exp078_2x_sl30_tp10_tp15.json")
    out.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("REPORT",out,flush=True)

if __name__ == "__main__":
    main()

# Workflow trigger commit: EXP-078 preregistered driver ready.
