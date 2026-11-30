#!/usr/bin/env python3
"""EXP-090: matched 3x SL60 TP10 comparison of 13-symbol and 5-symbol universes."""
import json
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
import funding_carry_liquidation as sim

ALL_SYMBOLS = ["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","LTCUSDT","BCHUSDT","DOTUSDT","TRXUSDT","AVAXUSDT"]
FIVE_SYMBOLS = ["BTCUSDT","ETHUSDT","LTCUSDT","BCHUSDT","TRXUSDT"]
POLICY = {"bull":"both","bear":"short_only","sideways":"hold","unknown":"flat"}
LEVERAGE = 3.0
SL = 60.0
TP = 10.0

def compact(v):
    keys = ("leverage","end_equity_usdt","net_return_pct","max_drawdown_pct",
            "stop_loss_exits","take_profit_exits","liquidated","liquidation_time_utc",
            "price_pnl_usdt","funding_pnl_usdt","trading_fees_usdt","slippage_usdt",
            "rebalance_count","hourly_adverse_checks","market_regime_attribution",
            "symbol_attribution")
    return {k:v.get(k) for k in keys}

def main():
    months = list(sim.months_between("2022-12", "2026-10"))
    start_ms = int(datetime(2023,1,1,tzinfo=timezone.utc).timestamp()*1000)
    end_ms = int(datetime(2026,11,1,tzinfo=timezone.utc).timestamp()*1000)
    root = Path("research-output/exp090-full-history-cache")
    loaded, errors = {}, {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(sim.load_symbol, s, months, root):s for s in ALL_SYMBOLS}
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
    if errors or len(loaded) != len(ALL_SYMBOLS):
        raise RuntimeError("Incomplete common 13-symbol dataset; aborting: "+json.dumps(errors))
    data = {s:loaded[s] for s in ALL_SYMBOLS}
    aligned = sorted(t for s in ALL_SYMBOLS for t in data[s]["fund"]
                     if start_ms <= t < end_ms
                     and sum(t in data[z]["fund"] and t in data[z]["marks"] for z in ALL_SYMBOLS) >= 10)
    if len(aligned) < 100:
        raise RuntimeError("Insufficient aligned funding events")
    period = (start_ms, end_ms - 1)
    common = dict(lev=LEVERAGE, fee_bp=5, slip_bp=2,
                  regime_policy=POLICY, sideways_action="hold",
                  stop_loss_roe=SL, take_profit_roe=TP)
    report = {
        "experiment":"EXP-090 — matched 3x SL60 TP10 universe comparison",
        "protected_parent_sha":"a1e5293e9e7b7258ab43b6c95ff13bfeefe2abb1",
        "period_utc":{"start":"2023-01-01T00:00:00+00:00","end_exclusive":"2026-11-01T00:00:00+00:00","scoring_days":1400},
        "warmup":"December 2022 for trailing 30-day BTC regime and 7-day funding lookback.",
        "all_symbols":ALL_SYMBOLS,"candidate_symbols":FIVE_SYMBOLS,
        "initial_equity_usdt":100.0,"leverage":LEVERAGE,
        "costs":{"commission_bp_one_way":5,"slippage_bp_one_way":2},
        "regime_policy":POLICY,"sideways_action":"hold",
        "regime_definition":"Trailing 30-day BTC mark-price return > +5% bull, < -5% bear, otherwise sideways; insufficient history unknown.",
        "threshold_definition":"SL/TP are ROE percentages of each position's initial margin, not raw underlying price percentages.",
        "execution":"Hourly mark-price OHLC; liquidation stress first; SL adverse extreme; TP favorable extreme; SL wins if both thresholds touched in the same hourly candle.",
        "method":"Both runs use identical downloaded 13-symbol data, timestamps, simulator, starting equity, leverage, fees, slippage and regime policy. Control trades all 13 symbols. Candidate only scores/selects among BTC, ETH, LTC, BCH and TRX; BTC remains the regime benchmark.",
        "results":{},"comparison":{}
    }
    control = sim.run(data, period, trade_universe=ALL_SYMBOLS, **common)
    candidate = sim.run(data, period, trade_universe=FIVE_SYMBOLS, **common)
    report["results"]["control_13_symbols"] = control
    report["results"]["candidate_5_symbols"] = candidate
    report["comparison"] = {
        "delta_final_equity_usdt":round(candidate["end_equity_usdt"]-control["end_equity_usdt"],6),
        "delta_net_return_pp":round(candidate["net_return_pct"]-control["net_return_pct"],4),
        "max_drawdown_improvement_pp":round(candidate["max_drawdown_pct"]-control["max_drawdown_pct"],4),
        "passes_dual_gate":candidate["net_return_pct"]>control["net_return_pct"] and candidate["max_drawdown_pct"]>control["max_drawdown_pct"],
        "candidate_minus_control_stop_exits":candidate["stop_loss_exits"]-control["stop_loss_exits"],
        "candidate_minus_control_take_profit_exits":candidate["take_profit_exits"]-control["take_profit_exits"]
    }
    report["compact_results"] = {
        "control_13_symbols":compact(control),
        "candidate_5_symbols":compact(candidate)
    }
    report["limitations"] = [
        "Research backtest only; not a live trading or execution guarantee.",
        "Hourly OHLC cannot resolve intrabar ordering or gap fills.",
        "Static 0.5% maintenance margin and 1% liquidation-fee proxy are not Binance's exact symbol-specific liquidation engine.",
        "Cross-portfolio margin is approximate; historical symbol-specific margin tiers are not reconstructed.",
        "Fixed historical symbol universe may contain survivorship/listing-history bias.",
        "Full window is in-sample; a dual-gate pass still requires chronological out-of-sample validation and accounting audit."
    ]
    Path("research-results").mkdir(exist_ok=True)
    out = Path("research-results/exp090_3x_sl60_tp10_5coin_universe.json")
    out.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("EXP090_CONTROL",json.dumps(compact(control),separators=(",",":")),flush=True)
    print("EXP090_CANDIDATE",json.dumps(compact(candidate),separators=(",",":")),flush=True)
    print("EXP090_COMPARISON",json.dumps(report["comparison"],separators=(",",":")),flush=True)
    print("REPORT",out,flush=True)

if __name__ == "__main__":
    main()
