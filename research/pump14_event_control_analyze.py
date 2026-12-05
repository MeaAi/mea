#!/usr/bin/env python3
"""Revalidate PUMP14 hourly-close event anchors against minute aggTrades bars."""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd


def load_data(path: Path) -> pd.DataFrame:
    data = pd.read_csv(path, parse_dates=["time"])
    data["time"] = pd.to_datetime(data["time"], utc=True)
    return data.sort_values(["symbol", "time"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--minute-features", required=True, type=Path)
    ap.add_argument("--pairs", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    data = load_data(args.minute_features)
    pairs = pd.read_csv(args.pairs, parse_dates=["event_time_utc", "control_time_utc"])
    pairs["event_time_utc"] = pd.to_datetime(pairs["event_time_utc"], utc=True)
    pairs["control_time_utc"] = pd.to_datetime(pairs["control_time_utc"], utc=True)

    by_symbol = {s: g.set_index("time").sort_index() for s, g in data.groupby("symbol")}
    valid_pairs: list[dict] = []
    validations: list[dict] = []

    # Hourly panel timestamps are candle CLOSE times. Minute onset is inside
    # [hour_close - 1h, hour_close], not after the hourly timestamp.
    for pair_id, p in pairs.iterrows():
        sym = p["symbol"]
        x = by_symbol.get(sym)
        if x is None:
            validations.append(dict(pair_id=pair_id, symbol=sym, event_valid=False,
                                    control_valid=False, reason="symbol_missing"))
            continue
        event_t = p["event_time_utc"]
        control_t = p["control_time_utc"]

        event_base_rows = x.loc[: event_t - pd.Timedelta(hours=24), "close"].dropna()
        if event_base_rows.empty:
            validations.append(dict(pair_id=pair_id, symbol=sym, event_valid=False,
                                    control_valid=False, reason="event_baseline_missing"))
            continue
        event_base = float(event_base_rows.iloc[-1])
        event_threshold = event_base * 1.20
        event_hist = x.loc[event_t - pd.Timedelta(hours=24):event_t]
        event_cross = event_hist[event_hist["high"] >= event_threshold]
        event_onset = event_cross.index[0] if len(event_cross) else pd.NaT
        event_valid = bool(pd.notna(event_onset) and event_onset >= event_t - pd.Timedelta(hours=1))

        control_base_rows = x.loc[: control_t - pd.Timedelta(hours=24), "close"].dropna()
        if control_base_rows.empty:
            validations.append(dict(pair_id=pair_id, symbol=sym, event_valid=event_valid,
                                    control_valid=False, reason="control_baseline_missing"))
            continue
        control_base = float(control_base_rows.iloc[-1])
        control_threshold = control_base * 1.20
        control_check = x.loc[control_t - pd.Timedelta(hours=24):control_t + pd.Timedelta(hours=48)]
        control_cross = control_check[control_check["high"] >= control_threshold]
        control_valid = len(control_cross) == 0

        if event_valid:
            offset = event_t - event_onset
            control_anchor = control_t - offset
        else:
            offset = pd.NaT
            control_anchor = pd.NaT

        reason = "valid" if event_valid and control_valid else ";".join(
            [r for r, ok in [("event_not_crossed_in_preceding_hour", event_valid),
                             ("control_crossed_within_exclusion_window", control_valid)] if not ok]
        )
        validations.append(dict(
            pair_id=pair_id, symbol=sym, event_time_utc=event_t,
            event_reference_close=event_base, event_threshold=event_threshold,
            event_first_cross_utc=event_onset,
            event_lead_minutes=(offset.total_seconds()/60 if pd.notna(offset) else np.nan),
            event_valid=event_valid, control_time_utc=control_t,
            control_anchor_utc=control_anchor, control_reference_close=control_base,
            control_threshold=control_threshold,
            control_first_cross_utc=(control_cross.index[0] if len(control_cross) else pd.NaT),
            control_valid=control_valid, reason=reason
        ))
        if event_valid and control_valid:
            valid_pairs.append(dict(pair_id=pair_id, symbol=sym, pair_time=event_t,
                                    event_anchor=event_onset, control_anchor=control_anchor,
                                    event_lead_minutes=offset.total_seconds()/60))

    pd.DataFrame(validations).to_csv(args.output / "pair_validation_corrected.csv", index=False)

    rows: list[dict] = []
    for p in valid_pairs:
        x = by_symbol[p["symbol"]]
        for kind, anchor in [("event", p["event_anchor"]), ("control", p["control_anchor"])]:
            for hours in (1, 3, 6, 12, 24):
                window_start = anchor - pd.Timedelta(hours=hours)
                window_end = anchor - pd.Timedelta(minutes=1)
                if len(x.index) == 0 or window_start < x.index.min():
                    continue
                w = x.loc[window_start:window_end]
                q = float(w["quote_volume"].sum())
                buy = float(w["buy_quote"].sum())
                sell = float(w["sell_quote"].sum())
                rush_buy = float(w["rush_buy_quote"].sum())
                rush_sell = float(w["rush_sell_quote"].sum())
                rows.append(dict(
                    pair_id=p["pair_id"], symbol=p["symbol"], pair_time=p["pair_time"],
                    kind=kind, anchor_time=anchor, event_lead_minutes=p["event_lead_minutes"],
                    lead_window_hours=hours, quote_volume=q,
                    buy_imbalance=(buy-sell)/q if q else np.nan,
                    trades=int(w["trades"].sum()),
                    max_minute_quote_share=float(w["quote_volume"].max()/q) if q else np.nan,
                    window_return=(float(w["close"].iloc[-1]/w["close"].iloc[0]-1) if len(w)>1 else np.nan),
                    rush_buy_quote=rush_buy, rush_sell_quote=rush_sell,
                    rush_imbalance=((rush_buy-rush_sell)/(rush_buy+rush_sell) if rush_buy+rush_sell else np.nan),
                    rush_clusters=int(w["rush_clusters"].sum()),
                    rush_quote_share=((rush_buy+rush_sell)/q if q else np.nan)
                ))

    features = pd.DataFrame(rows)
    features.to_csv(args.output / "event_control_lead_features_corrected.csv", index=False)
    if len(features):
        values = ["quote_volume", "buy_imbalance", "trades", "max_minute_quote_share",
                  "window_return", "rush_imbalance", "rush_clusters", "rush_quote_share"]
        paired = features.pivot_table(index=["pair_id", "symbol", "pair_time", "lead_window_hours"],
                                      columns="kind", values=values, aggfunc="first")
        paired.to_csv(args.output / "paired_event_control_corrected.csv")
    else:
        (args.output / "paired_event_control_corrected.csv").write_text("no_valid_pairs\n")

    # Measure the rule at earlier decision times. A lookback length is not
    # itself lead time; decision_lead_minutes is measured from true 1m onset.
    lead_rows: list[dict] = []
    lead_minutes = (0, 15, 30, 60, 180, 360, 720)
    lookbacks = (1, 3, 6, 12, 24)
    for p in valid_pairs:
        x = by_symbol[p["symbol"]]
        for kind, anchor in [("event", p["event_anchor"]), ("control", p["control_anchor"])]:
            for lead in lead_minutes:
                decision_time = anchor - pd.Timedelta(minutes=lead)
                for hours in lookbacks:
                    window_start = decision_time - pd.Timedelta(hours=hours)
                    window_end = decision_time - pd.Timedelta(minutes=1)
                    if len(x.index) == 0 or window_start < x.index.min():
                        continue
                    w = x.loc[window_start:window_end]
                    q = float(w["quote_volume"].sum())
                    buy = float(w["buy_quote"].sum())
                    sell = float(w["sell_quote"].sum())
                    rush_buy = float(w["rush_buy_quote"].sum())
                    rush_sell = float(w["rush_sell_quote"].sum())
                    lead_rows.append(dict(
                        pair_id=p["pair_id"], symbol=p["symbol"], pair_time=p["pair_time"],
                        kind=kind, event_lead_minutes=p["event_lead_minutes"],
                        decision_lead_minutes=lead, lookback_hours=hours,
                        rush_imbalance=((rush_buy-rush_sell)/(rush_buy+rush_sell) if rush_buy+rush_sell else np.nan),
                        rush_quote_share=((rush_buy+rush_sell)/q if q else np.nan),
                        buy_imbalance=((buy-sell)/q if q else np.nan),
                        quote_volume=q,
                        window_return=(float(w["close"].iloc[-1]/w["close"].iloc[0]-1) if len(w)>1 else np.nan)
                    ))
    lead_df = pd.DataFrame(lead_rows)
    lead_df.to_csv(args.output / "lead_snapshots_corrected.csv", index=False)

    signal_rows = []
    if len(lead_df):
        for lookback in lookbacks:
            for lead in lead_minutes:
                subset = lead_df[(lead_df.lookback_hours == lookback) &
                                 (lead_df.decision_lead_minutes == lead)]
                ev = subset[subset.kind == "event"]
                co = subset[subset.kind == "control"]
                signal_rows.append(dict(
                    lookback_hours=lookback, decision_lead_minutes=lead,
                    threshold_rush_imbalance=0.08,
                    event_hits=int((ev.rush_imbalance >= 0.08).sum()), event_n=len(ev),
                    control_hits=int((co.rush_imbalance >= 0.08).sum()), control_n=len(co),
                    event_median_rush_imbalance=float(ev.rush_imbalance.median()) if len(ev) else np.nan,
                    control_median_rush_imbalance=float(co.rush_imbalance.median()) if len(co) else np.nan
                ))
    pd.DataFrame(signal_rows).to_csv(args.output / "exploratory_rush_threshold_counts.csv", index=False)

    summary = [
        f"candidate_pairs={len(pairs)}",
        f"valid_matched_pairs={len(valid_pairs)}",
        f"excluded_pairs={len(pairs)-len(valid_pairs)}",
        f"minute_feature_rows={len(data)}",
        "event_rule=first minute high >= close at hourly-label-time minus 24h * 1.20, with first crossing inside the preceding hour",
        "control_rule=no such crossing from control hourly-label-time minus 24h through control label time plus 48h",
        "control_anchor=control hourly-label-time minus event label-to-onset offset",
        "exploratory_candidate=3h lookback rush_imbalance >= 0.08; not validated and not a production rule",
    ]
    (args.output / "corrected_analysis_summary.txt").write_text("\n".join(summary) + "\n")
    print("\n".join(summary))
    print(f"Corrected feature rows: {len(features)}; lead snapshot rows: {len(lead_df)}")
    print(pd.DataFrame(validations).to_string(index=False))
    print(features.to_string(index=False))
    print(pd.DataFrame(signal_rows).to_string(index=False))


if __name__ == "__main__":
    main()
