#!/usr/bin/env python3
"""Evaluate the preregistered PUMP28 base + activity confirmation at 6h lead."""
import argparse
from pathlib import Path
import pandas as pd

BASE_RETURN = 0.0115
ACTIVITY_ACCEL = 1.0
LEAD_MINUTES = 360

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--diagnostics", type=Path, required=True)
    ap.add_argument("--validation", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)

    v = pd.read_csv(a.validation)
    try:
        d = pd.read_csv(a.diagnostics)
    except pd.errors.EmptyDataError:
        d = pd.DataFrame()
    if d.empty:
        reasons = v.loc[~v["valid"].astype(str).str.lower().isin(["true", "1"]), "reason"].value_counts().to_dict()
        summary = ["PUMP28 frozen rule evaluated at 360-minute lead",
                   "valid_pairs=0", "event_count=0", "control_count=0",
                   "decision=INCONCLUSIVE_INVALID_EVENT_LABEL",
                   "invalid_reason_counts=" + str(reasons),
                   "No signal metrics counted; replacement must follow frozen hash rank."]
        (a.output / "pump28_rule_summary.txt").write_text("\\n".join(summary) + "\\n", encoding="utf-8")
        print("\\n".join(summary))
        return
    d = d[d["decision_lead_minutes"] == LEAD_MINUTES].copy()
    v = v[v["valid"].astype(str).str.lower().isin(["true", "1"])].copy()
    d = d.merge(v[["pair_id", "event_onset_utc", "control_label_open_utc",
                   "aligned_control_decision_utc"]], on="pair_id", how="inner")
    if d.empty:
        raise RuntimeError("No valid 6-hour PUMP28 snapshots")
    for kind in ("event", "control"):
        ret = d[kind + "_return_12h"]
        accel = d[kind + "_quote_volume_acceleration"]
        d[kind + "_base_signal"] = ret >= BASE_RETURN
        d[kind + "_confirmation"] = accel >= ACTIVITY_ACCEL
        d[kind + "_combined_signal"] = d[kind + "_base_signal"] & d[kind + "_confirmation"]

    # Event rows are repeated once per matched control. Count each unique event onset once.
    ev = d.drop_duplicates(["symbol", "event_onset_utc"])[[
        "symbol", "event_onset_utc", "event_return_12h",
        "event_quote_volume_acceleration", "event_base_signal",
        "event_confirmation", "event_combined_signal"]].copy()
    co = d[["pair_id", "symbol", "control_label_open_utc",
            "aligned_control_decision_utc", "control_return_12h",
            "control_quote_volume_acceleration", "control_base_signal",
            "control_confirmation", "control_combined_signal"]].copy()
    ev.to_csv(a.output / "pump28_event_decisions.csv", index=False)
    co.to_csv(a.output / "pump28_control_decisions.csv", index=False)

    event_n = len(ev)
    control_n = len(co)
    base_event = int(ev.event_base_signal.sum())
    combined_event = int(ev.event_combined_signal.sum())
    base_control = int(co.control_base_signal.sum())
    combined_control = int(co.control_combined_signal.sum())
    base_precision = base_event / (base_event + base_control) if base_event + base_control else float("nan")
    combined_precision = combined_event / (combined_event + combined_control) if combined_event + combined_control else float("nan")
    summary = [
        "PUMP28 frozen rule evaluated at 360-minute lead",
        "base_rule: trailing_12h_return >= 0.0115",
        "confirmation: 4 * quote_volume_3h / quote_volume_12h >= 1.0",
        "combined_rule: base AND confirmation",
        "event_count=" + str(event_n),
        "control_count=" + str(control_n),
        "base_event_hits=" + str(base_event) + "/" + str(event_n),
        "base_control_alerts=" + str(base_control) + "/" + str(control_n),
        "base_matched_precision=" + format(base_precision, ".4f"),
        "combined_event_hits=" + str(combined_event) + "/" + str(event_n),
        "combined_control_alerts=" + str(combined_control) + "/" + str(control_n),
        "combined_matched_precision=" + format(combined_precision, ".4f"),
        "interpretation=KITE single-event batch only; matched precision is not natural deployment precision",
        "no live alerts or orders"
    ]
    (a.output / "pump28_rule_summary.txt").write_text("\n".join(summary) + "\n", encoding="utf-8")
    print("\n".join(summary))
    print("EVENT_DECISIONS")
    print(ev.to_string(index=False))
    print("CONTROL_DECISIONS")
    print(co.to_string(index=False))

if __name__ == "__main__":
    main()
