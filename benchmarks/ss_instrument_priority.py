#!/usr/bin/env python3
"""Summarize existing SS–Swiss diagnostics; does not modify either model."""
import csv
import json
import sys

DATES = ("2018-01-31", "2018-07-27", "2022-05-16", "2022-11-08")


def summarize(path):
    with open(path, newline="", encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    selected = {}
    for row in rows:
        if row["date"] in DATES:
            if row["date"] in selected:
                raise ValueError("duplicate date: " + row["date"])
            selected[row["date"]] = row
    if set(selected) != set(DATES):
        raise ValueError("four expected comparison dates are required")
    results = []
    for date in DATES:
        row = selected[date]
        results.append({
            "date": date,
            "ss_minus_swiss_opposition_minutes": float(row["source_minus_reference_opposition_minutes"]),
            "ss_minus_swiss_latitude_arcmin": float(row["ss_latitude_arcmin"]) - float(row["swiss_latitude_arcmin"]),
            "ss_node_latitude_sensitivity_arcmin_per_degree": float(row["ss_node_latitude_sensitivity_arcmin_per_deg"]),
            "ss_lunar_anomaly_degrees": float(row["ss_lunar_anomaly_deg"]),
        })
    residuals = [r["ss_minus_swiss_opposition_minutes"] for r in results]
    low, high = min(residuals), max(residuals)
    return {
        "comparison": "existing SS and Swiss modeled opposition results; not observed contacts",
        "events": results,
        "diagnostic_only_minimax_common_shift_minutes": -(high + low) / 2,
        "minimum_maximum_residual_after_common_shift_minutes": (high - low) / 2,
        "qualification": "Uniform shift is a mathematical diagnostic only, not a clock fix. "
        "Clock and reference-plane equivalence remain assumed. Node sensitivity is local "
        "and is not a causal attribution or a correction.",
    }


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: ss_instrument_priority.py existing-phase-holdout.csv")
    print(json.dumps(summarize(sys.argv[1]), indent=2, allow_nan=False))
