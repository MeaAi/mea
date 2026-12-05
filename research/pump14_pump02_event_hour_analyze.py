#!/usr/bin/env python3
"""Validate PUMP-02 hourly first-crossing timestamps with minute aggTrades."""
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

        # PUMP-02 event ts is the Binance 1h kline OPEN time. Its label compares
        # this hour's high against the close of the 1h candle 24 rows earlier.
        # That reference candle closes at anchor - 23h.
        def inspect_anchor(anchor: pd.Timestamp):
            reference_close_time = anchor - pd.Timedelta(hours=23)
            ref_rows = x.loc[:reference_close_time-pd.Timedelta(minutes=1), "close"].dropna()
            if ref_rows.empty:
                return None
            reference_close = float(ref_rows.iloc[-1])
            threshold = reference_close * 1.20
            prior = x.loc[anchor-pd.Timedelta(hours=1):anchor-pd.Timedelta(minutes=1)]
            prior_cross = prior[prior["high"] >= threshold]
            event_hour = x.loc[anchor:anchor+pd.Timedelta(hours=1)-pd.Timedelta(minutes=1)]
            event_cross = event_hour[event_hour["high"] >= threshold]
            onset = event_cross.index[0] if len(event_cross) else pd.NaT
            return dict(reference_close=reference_close, threshold=threshold,
                        prior_cross=(prior_cross.index[0] if len(prior_cross) else pd.NaT),
                        onset=onset, prior_ok=len(prior_cross)==0)

        em = inspect_anchor(p["event_time_utc"])
        cm = inspect_anchor(p["control_time_utc"])
        if em is None or cm is None:
            validations.append(dict(pair_id=pair_id, symbol=sym, event_valid=False,
                                    control_valid=False, reason="reference_price_missing"))
            continue
        event_valid = bool(em["prior_ok"] and pd.notna(em["onset"]))
        control_valid = bool(cm["prior_ok"] and pd.isna(cm["onset"]))
        event_offset = ((em["onset"]-p["event_time_utc"]).total_seconds()/60
                        if pd.notna(em["onset"]) else np.nan)
        control_anchor = (p["control_time_utc"]+pd.Timedelta(minutes=event_offset)
                          if event_valid else pd.NaT)
        reason = "valid" if event_valid and control_valid else ";".join(
            name for name, ok in [("event_hour_no_first_crossing", event_valid),
                                  ("control_hour_not_negative", control_valid)] if not ok
        )
        validations.append(dict(
            pair_id=pair_id, symbol=sym,
            event_time_utc=p["event_time_utc"], event_reference_close=em["reference_close"],
            event_threshold=em["threshold"], event_prior_cross_utc=em["prior_cross"],
            event_onset_utc=em["onset"], event_offset_minutes=event_offset,
            event_valid=event_valid,
            control_time_utc=p["control_time_utc"], control_reference_close=cm["reference_close"],
            control_threshold=cm["threshold"], control_prior_cross_utc=cm["prior_cross"],
            control_hour_cross_utc=cm["onset"], control_valid=control_valid,
            control_anchor_aligned_utc=control_anchor, reason=reason
        ))
        if event_valid and control_valid:
            valid_pairs.append(dict(pair_id=pair_id, symbol=sym,
                                    event_anchor=em["onset"], control_anchor=control_anchor,
                                    event_offset_minutes=event_offset))

    pd.DataFrame(validations).to_csv(args.output / "pair_validation_event_hour.csv", index=False)

    rows = []
    for p in valid_pairs:
        x = by_symbol[p["symbol"]]
        for kind, anchor in [("event", p["event_anchor"]), ("control", p["control_anchor"])]:
            for decision_lead in (0, 15, 30, 60):
                decision_time = anchor-pd.Timedelta(minutes=decision_lead)
                metrics = {}
                complete = True
                for hours in (3, 12):
                    start = decision_time-pd.Timedelta(hours=hours)
                    end = decision_time-pd.Timedelta(minutes=1)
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
                accel = metrics["rush_quote_share_3h"]-metrics["rush_quote_share_12h"]
                rows.append(dict(
                    pair_id=p["pair_id"], symbol=p["symbol"], kind=kind,
                    anchor_time=anchor, decision_time=decision_time,
                    decision_minutes_before_onset=decision_lead,
                    event_offset_minutes=p["event_offset_minutes"],
                    burstiness_acceleration_3h_minus_12h=accel,
                    **metrics
                ))

    features = pd.DataFrame(rows)
    features.to_csv(args.output / "event_hour_features.csv", index=False)
    if len(features):
        paired = features.pivot_table(
            index=["pair_id", "symbol", "decision_minutes_before_onset"],
            columns="kind",
            values=["burstiness_acceleration_3h_minus_12h", "rush_quote_share_3h",
                    "rush_quote_share_12h", "rush_imbalance_3h", "buy_imbalance_3h"],
            aggfunc="first"
        )
        paired.to_csv(args.output / "paired_event_hour.csv")
    else:
        (args.output / "paired_event_hour.csv").write_text("no_valid_pairs\n")

    summary = [
        f"candidate_pairs={len(pairs)}",
        f"valid_matched_pairs={len(valid_pairs)}",
        f"excluded_pairs={len(pairs)-len(valid_pairs)}",
        f"minute_feature_rows={len(data)}",
        "event_rule=PUMP-02 first 1h high crossing +20% vs close of 1h candle 24 rows earlier",
        "event_timestamp=1h kline open time; minute onset searched in [anchor, anchor+1h)",
        "control_rule=no prior-hour or current-hour crossing at the matched control anchor",
        "primary_feature=trailing 3h rush_quote_share minus trailing 12h rush_quote_share",
        "decision_times=actual minute onset, 15m, 30m, 60m before onset",
        "no threshold optimization or live signal",
    ]
    (args.output / "event_hour_summary.txt").write_text("\n".join(summary)+"\n")
    print("\n".join(summary))
    print(pd.DataFrame(validations).to_string(index=False))
    print(features.to_string(index=False))


if __name__ == "__main__":
    main()
