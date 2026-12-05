#!/usr/bin/env python3
"""PUMP14 forward-24h event/control test on new symbols."""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--minute-features", required=True, type=Path)
    ap.add_argument("--pairs", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    data = pd.read_csv(args.minute_features, parse_dates=["time"])
    data["time"] = pd.to_datetime(data["time"], utc=True)
    pairs = pd.read_csv(args.pairs, parse_dates=["event_time_utc", "control_time_utc"])
    pairs["event_time_utc"] = pd.to_datetime(pairs["event_time_utc"], utc=True)
    pairs["control_time_utc"] = pd.to_datetime(pairs["control_time_utc"], utc=True)
    by_symbol = {s: g.set_index("time").sort_index() for s, g in data.groupby("symbol")}

    validations = []
    valid_pairs = []
    for pair_id, p in pairs.iterrows():
        sym = p["symbol"]
        x = by_symbol.get(sym)
        if x is None or x.empty:
            validations.append(dict(pair_id=pair_id, symbol=sym, event_valid=False,
                                    control_valid=False, reason="symbol_missing"))
            continue

        checks = {}
        event_meta = {}
        control_meta = {}
        for kind, anchor in [("event", p["event_time_utc"]), ("control", p["control_time_utc"])]:
            base_rows = x.loc[:anchor-pd.Timedelta(minutes=1), "close"].dropna()
            if base_rows.empty:
                checks[kind] = False
                continue
            base = float(base_rows.iloc[-1])
            threshold = base * 1.20
            prior = x.loc[anchor-pd.Timedelta(minutes=60):anchor-pd.Timedelta(minutes=1)]
            prior_cross = prior[prior["high"] >= threshold]
            future = x.loc[anchor:anchor+pd.Timedelta(hours=24)-pd.Timedelta(minutes=1)]
            future_cross = future[future["high"] >= threshold]
            onset = future_cross.index[0] if len(future_cross) else pd.NaT
            if kind == "event":
                checks[kind] = bool(len(prior_cross) == 0 and pd.notna(onset))
                event_meta = dict(event_reference_close=base, event_threshold=threshold,
                                  event_prior_cross_utc=(prior_cross.index[0] if len(prior_cross) else pd.NaT),
                                  event_onset_utc=onset,
                                  event_onset_lead_minutes=((onset-anchor).total_seconds()/60 if pd.notna(onset) else np.nan))
            else:
                checks[kind] = bool(len(prior_cross) == 0 and len(future_cross) == 0)
                control_meta = dict(control_reference_close=base, control_threshold=threshold,
                                    control_prior_cross_utc=(prior_cross.index[0] if len(prior_cross) else pd.NaT),
                                    control_future_cross_utc=(future_cross.index[0] if len(future_cross) else pd.NaT))

        ev_ok = checks.get("event", False)
        co_ok = checks.get("control", False)
        reason = "valid" if ev_ok and co_ok else ";".join(
            name for name, ok in [("event_target_or_prior-window_invalid", ev_ok),
                                  ("control_not_negative", co_ok)] if not ok
        )
        validations.append(dict(pair_id=pair_id, symbol=sym,
                                event_time_utc=p["event_time_utc"],
                                control_time_utc=p["control_time_utc"],
                                event_valid=ev_ok, control_valid=co_ok,
                                reason=reason, **event_meta, **control_meta))
        if ev_ok and co_ok:
            valid_pairs.append(dict(pair_id=pair_id, symbol=sym,
                                    event_anchor=p["event_time_utc"],
                                    control_anchor=p["control_time_utc"],
                                    event_onset=event_meta["event_onset_utc"],
                                    event_onset_lead_minutes=event_meta["event_onset_lead_minutes"]))

    pd.DataFrame(validations).to_csv(args.output / "pair_validation_forward24h.csv", index=False)

    rows = []
    for p in valid_pairs:
        x = by_symbol[p["symbol"]]
        for kind, anchor in [("event", p["event_anchor"]), ("control", p["control_anchor"])]:
            for decision_lead in (0, 60):
                decision_time = anchor - pd.Timedelta(minutes=decision_lead)
                metrics = {}
                complete = True
                for hours in (3, 12):
                    start = decision_time - pd.Timedelta(hours=hours)
                    end = decision_time - pd.Timedelta(minutes=1)
                    if start < x.index.min():
                        complete = False
                        break
                    w = x.loc[start:end]
                    q = float(w["quote_volume"].sum())
                    rb = float(w["rush_buy_quote"].sum())
                    rs = float(w["rush_sell_quote"].sum())
                    b = float(w["buy_quote"].sum())
                    s = float(w["sell_quote"].sum())
                    metrics[f"rush_quote_share_{hours}h"] = (rb+rs)/q if q else np.nan
                    metrics[f"rush_imbalance_{hours}h"] = (rb-rs)/(rb+rs) if rb+rs else np.nan
                    metrics[f"buy_imbalance_{hours}h"] = (b-s)/q if q else np.nan
                    metrics[f"quote_volume_{hours}h"] = q
                    metrics[f"trades_{hours}h"] = int(w["trades"].sum())
                if not complete:
                    continue
                accel = metrics["rush_quote_share_3h"] - metrics["rush_quote_share_12h"]
                rows.append(dict(
                    pair_id=p["pair_id"], symbol=p["symbol"], kind=kind,
                    anchor_time=anchor, decision_time=decision_time,
                    decision_minutes_before_anchor=decision_lead,
                    event_onset_utc=(p["event_onset"] if kind=="event" else pd.NaT),
                    event_onset_lead_from_anchor_minutes=(p["event_onset_lead_minutes"] if kind=="event" else np.nan),
                    event_onset_lead_from_decision_minutes=(p["event_onset_lead_minutes"]+decision_lead if kind=="event" else np.nan),
                    burstiness_acceleration_3h_minus_12h=accel,
                    **metrics
                ))

    features = pd.DataFrame(rows)
    features.to_csv(args.output / "forward24h_features.csv", index=False)
    if len(features):
        paired = features.pivot_table(index=["pair_id", "symbol", "decision_minutes_before_anchor"],
                                      columns="kind",
                                      values=["burstiness_acceleration_3h_minus_12h",
                                              "rush_quote_share_3h", "rush_quote_share_12h",
                                              "rush_imbalance_3h", "buy_imbalance_3h",
                                              "quote_volume_3h", "event_onset_lead_from_decision_minutes"],
                                      aggfunc="first")
        paired.to_csv(args.output / "paired_forward24h.csv")
    else:
        (args.output / "paired_forward24h.csv").write_text("no_valid_pairs\n")

    summary = [
        f"candidate_pairs={len(pairs)}",
        f"valid_matched_pairs={len(valid_pairs)}",
        f"excluded_pairs={len(pairs)-len(valid_pairs)}",
        f"minute_feature_rows={len(data)}",
        "target=first minute high >= 1.20 * last close before hourly anchor within next 24h",
        "prior_exclusion=no same threshold crossing in 60m before anchor",
        "primary_feature=trailing 3h rush_quote_share minus trailing 12h rush_quote_share",
        "primary_decision=anchor time; secondary=60m before anchor",
        "no live signal or threshold optimization",
    ]
    (args.output / "forward24h_summary.txt").write_text("\n".join(summary)+"\n")
    print("\n".join(summary))
    print(pd.DataFrame(validations).to_string(index=False))
    print(features.to_string(index=False))


if __name__ == "__main__":
    main()
