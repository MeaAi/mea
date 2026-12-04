#!/usr/bin/env python3
"""PUMP-12 historical ablation diagnostic on an existing PUMP-10 feature artifact.

This is an exploratory component-ablation, not a threshold search or promotion test.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

RULES = {
    "volume_p95_only": lambda g: g.qv_6h.ge(g.qv_6h_baseline_p95),
    "decline15_only": lambda g: g.drawdown_7d.le(-0.15),
    "rule1_decline15_volume_p95": lambda g: (
        g.drawdown_7d.le(-0.15) & g.qv_6h.ge(g.qv_6h_baseline_p95)
    ),
    "rule2_decline15_recovery_volume": lambda g: (
        g.drawdown_7d.le(-0.15)
        & g.ret_6h.between(-0.02, 0.05)
        & g.qv_6h.ge(g.qv_6h_baseline_p95)
    ),
}


def positive_episode_starts(g):
    g = g.sort_values("time").reset_index(drop=True)
    labels = g["label_pump_48h_20pct"]
    valid = labels.notna()
    positive = labels.eq(1) & valid
    starts, active = [], None
    previous_valid_time = None
    for i, t in enumerate(g.time):
        is_positive = bool(positive.iloc[i])
        contiguous = previous_valid_time is not None and (
            t - previous_valid_time == pd.Timedelta(hours=1)
        )
        if is_positive and (active is None or not contiguous):
            if active is not None:
                starts.append(active)
            active = t
        elif not is_positive and active is not None:
            starts.append(active)
            active = None
        previous_valid_time = t if valid.iloc[i] else None
    if active is not None:
        starts.append(active)
    return starts, int(valid.sum())


def evaluate_year(frame, year):
    sub = frame[frame.time.dt.year == year].copy()
    output = []
    for rule_name, predicate in RULES.items():
        total_alerts = total_episodes = total_hits = total_coin_days = 0
        all_leads = []
        per_symbol = {}
        for symbol, g in sub.groupby("symbol"):
            g = g.sort_values("time").reset_index(drop=True)
            valid = g.label_pump_48h_20pct.notna()
            signal = (predicate(g).fillna(False) & valid).to_numpy()
            alerts, last_alert = [], None
            for t, active in zip(g.time, signal):
                if active and (
                    last_alert is None
                    or t - last_alert >= pd.Timedelta(hours=24)
                ):
                    alerts.append(t)
                    last_alert = t

            episodes, valid_hours = positive_episode_starts(g)
            used_alert_indices, leads = set(), []
            for onset in episodes:
                eligible = [
                    (i, alert_time)
                    for i, alert_time in enumerate(alerts)
                    if i not in used_alert_indices
                    and pd.Timedelta(0) < onset - alert_time
                    <= pd.Timedelta(hours=48)
                ]
                if eligible:
                    i, alert_time = max(eligible, key=lambda item: item[1])
                    used_alert_indices.add(i)
                    leads.append((onset - alert_time).total_seconds() / 3600)

            hits = len(leads)
            unmatched = len(alerts) - hits
            coin_days = valid_hours / 24
            per_symbol[symbol] = {
                "alerts": len(alerts),
                "episodes": len(episodes),
                "episodes_hit": hits,
                "unmatched_alerts": unmatched,
                "eligible_coin_days": round(coin_days, 4),
            }
            total_alerts += len(alerts)
            total_episodes += len(episodes)
            total_hits += hits
            total_coin_days += coin_days
            all_leads.extend(leads)

        unmatched = total_alerts - total_hits
        output.append({
            "year": year,
            "rule": rule_name,
            "alerts": total_alerts,
            "episodes": total_episodes,
            "episodes_hit": total_hits,
            "episode_recall": total_hits / total_episodes if total_episodes else None,
            "matched_alert_precision": total_hits / total_alerts if total_alerts else None,
            "unmatched_alerts": unmatched,
            "unmatched_alerts_per_coin_day": unmatched / total_coin_days if total_coin_days else None,
            "median_lead_hours": float(np.median(all_leads)) if all_leads else None,
            "eligible_coin_days": total_coin_days,
            "per_symbol": per_symbol,
        })
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--features", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    frame = pd.read_csv(args.features, parse_dates=["time"])
    required = {
        "time", "symbol", "drawdown_7d", "ret_6h", "qv_6h",
        "qv_6h_baseline_p95", "label_pump_48h_20pct",
    }
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    results = []
    for year in (2025, 2026):
        results.extend(evaluate_year(frame, year))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
    for row in results:
        print(json.dumps({k: v for k, v in row.items() if k != "per_symbol"}, sort_keys=True))


if __name__ == "__main__":
    main()
