#!/usr/bin/env python3
"""EXP-063 matched 3x SL30+TP10 test, isolated from protected MEAFLOW-72."""
import json
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
import funding_carry_liquidation as sim

SYMBOLS = ["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
POLICY = {"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}
LEVERAGE = 3.0
STOP_ROE = 30.0
TP_ROE = 10.0

def summarize(v):
    keys = ("leverage","end_equity_usdt","net_return_pct","max_drawdown_pct",
            "stop_loss_exits","take_profit_exits","liquidated","liquidation_time_utc",
            "price_pnl_usdt","funding_pnl_usdt","trading_fees_usdt","slippage_usdt",
            "market_regime_attribution")
    return {k:v.get(k) for k in keys}

def main():
    months = list(sim.months_between("2023-01","2026-10"))
    root = Path("research-output/exp063-shared-cache")
    loaded, errors = {}, {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(sim.load_symbol,s,months,root):s for s in SYMBOLS}
        for future in as_completed(futures):
            symbol = futures[future]
            try:
                _, funding, marks = future.result()
                if not funding or not marks:
                    raise RuntimeError("empty funding or mark data")
                loaded[symbol] = {"fund":funding,"marks":marks}
                print("LOADED",symbol,"funding",len(funding),"mark_bars",len(marks),flush=True)
            except Exception as exc:
                errors[symbol] = str(exc)
    if errors or len(loaded) != len(SYMBOLS):
        raise RuntimeError("Incomplete frozen universe; aborting: " + json.dumps(errors))
    # Deterministic symbol insertion order: avoids asynchronous load-order tie breaks.
    data = {symbol:loaded[symbol] for symbol in SYMBOLS}
    aligned = sorted(t for t in set().union(*(set(data[s]["fund"]) for s in SYMBOLS))
                     if sum(t in data[s]["fund"] and t in data[s]["marks"] for s in SYMBOLS) >= 10)
    if len(aligned) < 100:
        raise RuntimeError("Insufficient aligned funding events")
    period = (aligned[0], aligned[-1])
    common = dict(fee_bp=5, slip_bp=2, regime_policy=POLICY, sideways_action="hold")
    baseline = sim.run(data,period,lev=LEVERAGE,**common)
    candidate = sim.run(data,period,lev=LEVERAGE,stop_loss_roe=STOP_ROE,
                        take_profit_roe=TP_ROE,**common)
    comparison = {
        "final_equity_delta_usdt": round(candidate["end_equity_usdt"]-baseline["end_equity_usdt"],6),
        "net_return_delta_percentage_points": round(candidate["net_return_pct"]-baseline["net_return_pct"],4),
        "max_drawdown_improvement_percentage_points": round(candidate["max_drawdown_pct"]-baseline["max_drawdown_pct"],4),
        "passes_dual_gate": candidate["net_return_pct"] > baseline["net_return_pct"] and candidate["max_drawdown_pct"] > baseline["max_drawdown_pct"]
    }
    report = {
        "experiment":"EXP-063",
        "branch":"research/exp063-3x-sl30-tp10",
        "parent_strategy_sha":"a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1",
        "source_experiment":"EXP-062; isolated copy, deterministic symbol ordering applied",
        "period_utc":{"start":datetime.fromtimestamp(period[0]/1000,timezone.utc).isoformat(),
                      "end":datetime.fromtimestamp(period[1]/1000,timezone.utc).isoformat()},
        "symbols":SYMBOLS,"initial_equity_usdt":100,"leverage":LEVERAGE,
        "costs":{"commission_bp_one_way":5,"slippage_bp_one_way":2},
        "policy":POLICY,"sideways_action":"hold",
        "regime_definition":"Trailing 30-day BTC mark-price return > +5% bull, < -5% bear, otherwise sideways; insufficient history unknown.",
        "candidate":{"stop_loss_roe_pct":STOP_ROE,"take_profit_roe_pct":TP_ROE},
        "baseline":baseline,"candidate_result":candidate,"matched_comparison":comparison,
        "summary":{"baseline":summarize(baseline),"candidate":summarize(candidate)},
        "accounting_check":{
            "baseline_reconciled":abs(baseline["end_equity_usdt"]-(100+baseline["price_pnl_usdt"]+baseline["funding_pnl_usdt"]-baseline["trading_fees_usdt"]-baseline["slippage_usdt"]))<0.02,
            "candidate_reconciled":abs(candidate["end_equity_usdt"]-(100+candidate["price_pnl_usdt"]+candidate["funding_pnl_usdt"]-candidate["trading_fees_usdt"]-candidate["slippage_usdt"]))<0.02
        },
        "method":"Matched same-leverage baseline and SL30+TP10 candidate on identical frozen Binance Vision data, aligned event window and deterministic symbol order. SL/TP thresholds are ROE percentages of position initial margin. Liquidation stress is checked before exits; SL uses adverse hourly mark extreme, TP favorable hourly extreme; if both touched in one hourly candle, SL executes first. Exit fills include adverse slippage and commission.",
        "limitations":["Hourly OHLC cannot establish exact intrabar ordering or gap fills.",
          "Static 0.5% maintenance-margin and 1% liquidation-fee proxy; not Binance symbol/leverage brackets.",
          "Cross-portfolio margin simulator approximation, not the exchange liquidation engine.",
          "Fixed 13-symbol universe may contain survivorship/listing-history bias.",
          "Full-history result is in-sample; no promotion without independent audit and chronological OOS validation."]
    }
    Path("research-results").mkdir(exist_ok=True)
    out=Path("research-results/exp063_3x_sl30_tp10.json")
    out.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("EXP063_BASELINE",json.dumps(summarize(baseline),separators=(",",":")),flush=True)
    print("EXP063_CANDIDATE",json.dumps(summarize(candidate),separators=(",",":")),flush=True)
    print("EXP063_COMPARISON",json.dumps(comparison,separators=(",",":")),flush=True)
    print("REPORT",str(out),flush=True)

if __name__ == "__main__":
    main()
