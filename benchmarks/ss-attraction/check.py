"""Annual diagnostic sample on the repository's nominal Gregorian date axis."""
from collections import Counter
import csv
import json
from pathlib import Path
from ss_accuracy import attraction as a, obliquity_history as history


def sweep(log):
    totals = Counter()
    for year in range(1500, 2031):
        y = history.epoch_year(dict(axis="PROLEPTIC_GREGORIAN_DATE", year=year, month=1, day=1))
        day = (y-history.KALI)*a.YEAR
        for w in a.ss.WITNESSES:
            aya = a.ss.ayanamsa(day, first_correction="SUBTRACT")["ayanamsa_deg"]
            for b in a.BODIES:
                r = a.graha(day, b, w, "TRIJYA", aya)
                s = a.graha(day, b, w, "COSINE_FINAL_SIGHRA", aya)
                totals["body_traces"] += 2
                for key in ("longitude_deg", "viksepa_arcmin", "native_declination_deg", "karna_jya"):
                    if r[key] != s[key]:
                        raise ArithmeticError((year, w, b, key))
                totals["paired_checks"] += 1
                if r["motion_direction"] != s["motion_direction"]:
                    totals["direction_disagreements"] += 1
                    totals["different_direction_"+b] += 1
                    # Compare both recipes against the same longitude construction
                    # over one centred native day. This is an internal sign check.
                    before, after = [a.ss.planet_state(day+offset, b, w, motion_radius="TRIJYA")
                                     ["true_longitude_deg"] for offset in (-a.Q(1,2), a.Q(1,2))]
                    daily = a.ss.wrap(after-before)*60
                    sign = "DIRECT" if daily > 0 else "RETROGRADE" if daily < 0 else "STATIONARY"
                    winner = ("TRIJYA" if r["motion_direction"] == sign else
                              "COSINE_FINAL_SIGHRA" if s["motion_direction"] == sign else "NEITHER")
                    totals["centred_day_agrees_"+winner] += 1
                    log.writerow([year, w, b, r["motion_arcmin_day"], s["motion_arcmin_day"],
                                  float(daily), winner])
                if r["motion_arcmin_day"] != s["motion_arcmin_day"]:
                    totals["different_rates"] += 1
        totals["year_labels"] += 1
    return {"sample": "January 1, 1500–2030, nominal repository Gregorian day axis, SUBTRACT",
            "witnesses": list(a.ss.WITNESSES), "counts": dict(totals),
            "qualification": "Paired motion-radius choices. Internal diagnostics only, no observed positions or force measurements."}


if __name__ == "__main__":
    with Path(__file__).with_name("disagreements.csv").open("w", newline="", encoding="utf-8") as f:
        log = csv.writer(f, lineterminator="\n")
        log.writerow(["year", "witness", "body", "trijya_arcmin_day", "cosine_arcmin_day",
                      "centred_delta_arcmin_day", "direction_agrees"])
        print(json.dumps(sweep(log), indent=2))
