#!/usr/bin/env python3
"""Describe existing SS–Swiss residuals in lunar-anomaly bins, without fitting."""
import csv
import json
import math
import statistics
import sys

SPLITS = ("2000–2012", "2013–2026")


def summarize(path):
    groups = {(s, b): [] for s in SPLITS for b in range(8)}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            group = row["split"]
            if group not in SPLITS:
                raise ValueError("unexpected period")
            angle = float(row["ss_lunar_anomaly_deg"])
            residual = float(row["source_minus_reference_opposition_minutes"])
            if not (math.isfinite(angle) and 0 <= angle < 360 and math.isfinite(residual)):
                raise ValueError("invalid angle or residual")
            groups[group, int(angle // 45)].append(residual)
    output = []
    for index in range(8):
        periods = {}
        for group in SPLITS:
            values = groups[group, index]
            if not values:
                raise ValueError("empty anomaly bin")
            periods[group] = {"n": len(values), "mean_minutes": statistics.fmean(values)}
        output.append({"anomaly_start_deg": index * 45, "anomaly_end_deg": (index + 1) * 45,
                       "periods": periods})
    return {"comparison": "Existing SS versus Swiss model opposition times, not observations",
            "bins": output, "count": sum(len(v) for v in groups.values()),
            "qualification": "Descriptive same-model temporal split, not independent observations, a fitted correction, or causal proof."}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: ss_phase_anomaly_bins.py existing-holdout.csv")
    print(json.dumps(summarize(sys.argv[1]), indent=2, ensure_ascii=False, allow_nan=False))
