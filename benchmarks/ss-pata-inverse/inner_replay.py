"""Replay failed inner-planet observations. Only this benchmark uses Swiss data."""
import argparse
import csv
import json
from collections import Counter
from contextlib import nullcontext
from pathlib import Path

import numpy as np
import swisseph as swe

from native_model import RATE, wrap
from ss_accuracy import diagnostics
from ss_accuracy.pata_inverse import BODIES, recover_pata
from replay import CENTER, DAYS, SITE, WITNESS, coordinates, crossings, observation


def neighbors(body, jd):
    """One centered SS synodic revolution sampled daily, omitting the test point."""
    half = int(180/(RATE[BODIES[body-1]+"S"]-RATE["Sun"]))
    return [{"offset_days": d, "longitude_deg": coordinates(jd+d, body)[0]}
            for d in range(-half, half+1) if d]


def diagnose(body, t, ascending, args, sign):
    with diagnostics.trace("inner_pata", body=args["body"], ayana_sign=sign) as trace:
        primary = recover_pata(**args, ayana_sign=sign)
        trace["direct"] = primary["status"]
        if primary["status"] in ("BELOW_HORIZON", "UNIQUE"):
            return primary["status"], None
        recovery = primary["recovery"]
        if len(recovery["candidates"]) > 1:
            recovery = recover_pata(**args, ayana_sign=sign,
                                    neighbor_longitudes=neighbors(body, t))["recovery"]
        limits = primary["elongation_range"]
        trace["outcome"] = recovery["status"]
        row = dict(body=args["body"], ayana_sign=sign, jd_ut=t, direct=primary["status"],
                   outside_deg=round(limits["outside_by_deg"], 9),
                   excluded=limits.get("excluded_by_bounds"), outcome=recovery["status"],
                   candidates=len(recovery["candidates"]), ranked_by=recovery["ranked_by"],
                   longitude_error_deg=None, change_error_deg=None, node_error_deg=None)
        index = recovery["selected_index"]
        if index is not None:
            candidate = recovery["candidates"][index]
            # No heliocentric or reference-node information enters either inversion.
            reference = coordinates(t, body, swe.FLG_HELCTR)[0] - (0 if ascending else 180)
            row.update(longitude_error_deg=round(candidate["longitude_error_deg"], 9),
                       change_error_deg=round(candidate["motion_error_deg"], 9),
                       node_error_deg=round(float(wrap(candidate["node_tropical_deg"]-reference)), 9))
        return primary["status"], row


def summary(counts, rows):
    scored = [row for row in rows if row["node_error_deg"] is not None]
    gaps = [r["outside_deg"] for r in rows if r["excluded"]]
    result = dict(direct=dict(counts), excluded_by_bounds=len(gaps),
                  gap_range_deg=[min(gaps), max(gaps)] if gaps else [],
                  recovery=dict(Counter(r["outcome"] for r in rows)), scored=len(scored))
    if scored:
        for field in ("longitude_error_deg", "node_error_deg"):
            values = [abs(r[field]) for r in scored]
            result[field] = dict(mae=round(float(np.mean(values)), 6), maximum=max(values))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ephe", required=True, type=Path)
    parser.add_argument("--log", type=Path)
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    swe.set_ephe_path(str(args.ephe.resolve()))
    coordinates(CENTER, swe.MOON)
    report = dict(swiss_version=swe.version, center_jd_ut=CENTER, days=DAYS,
                  site_east_north_m=SITE, witness=WITNESS)
    ledger = []
    with diagnostics.json_log(args.log) if args.log else nullcontext():
        for body in (swe.MERCURY, swe.VENUS):
            events = [(t, up, observation(body, t, up)) for t, up in crossings(body)]
            report[BODIES[body-1]] = block = {}
            for sign in (1, -1):
                counts, rows = Counter(), []
                for t, up, request in events:
                    status, row = diagnose(body, t, up, request, sign)
                    counts[status] += 1
                    if row:
                        rows.append(row)
                block[str(sign)] = summary(counts, rows)
                ledger.extend(rows)
    if args.csv and ledger:
        with args.csv.open("x", encoding="utf8", newline="") as stream:
            writer = csv.DictWriter(stream, ledger[0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(ledger)
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
