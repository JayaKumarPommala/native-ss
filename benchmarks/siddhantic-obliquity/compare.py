"""Compare fixed SS and historical secant with Swiss (not fitted to Swiss)."""
import csv
import json
import logging
import math
from pathlib import Path
import statistics
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"optimized"))
import siddhantic_obliquity as h
from physical_obliquity import calendar_jd_tt, swiss_obliquity
import swisseph as swe

OUT=ROOT/"research/siddhantic-obliquity"

def metrics(rows, key):
    e=[r[key] for r in rows]
    return {"n":len(e),"mean_signed_arcsec":statistics.mean(e),
            "rmse_arcsec":math.sqrt(statistics.mean(x*x for x in e)),
            "max_abs_arcsec":max(map(abs,e))}


def lunar_geometry():
    # Modern computed coordinates, NOT historical measurements or fitting data.
    # NONUT ensures ecliptic and equatorial plane of date use the mean tilt.
    flags=swe.FLG_MOSEPH|swe.FLG_NONUT|swe.FLG_TRUEPOS
    counts={"UNIQUE":0,"AMBIGUOUS":0,"INCONSISTENT":0,"UNDERDETERMINED":0}
    nearest_residuals=[]
    projection_residuals=[]
    for year in range(2000,2031):
        for month in range(1,13):
            jd=calendar_jd_tt(year,month,1)
            ec,_=swe.calc(jd,swe.MOON,flags)
            eq,_=swe.calc(jd,swe.MOON,flags|swe.FLG_EQUATORIAL)
            mean=swiss_obliquity(jd)["mean_deg"]
            r=h.infer_tilt_from_declination(ec[0],ec[1],eq[1])
            counts[r["status"]]+=1
            if r["solutions_deg"]:
                nearest_residuals.append(min(abs(x-mean)*3600 for x in r["solutions_deg"]))
            projection_residuals.append(abs(h.declination(ec[0],ec[1],mean)-eq[1])*3600)
    return {"samples":sum(counts.values()),"counts":counts,
            "max_nearest_solution_minus_swiss_arcsec":max(nearest_residuals),
            "max_forward_declination_arcsec":max(projection_residuals),
            "qualification":"Modern same-model synthetic coordinate check; ambiguous cases not resolved using Swiss. No observational evidence."}


def main():
    logging.basicConfig(level=logging.INFO)
    report=h.research(range(1500,2031),True)
    rows=report.pop("epochs")
    by_period={}
    for name,subset in (("all_1500_2030",rows),("interpolation_1500_1729",[r for r in rows if r["status"]=="INTERPOLATION"]),
                        ("extrapolation_1730_2030",[r for r in rows if r["status"]=="EXTRAPOLATION"])):
        by_period[name]={"source_secant":metrics(subset,"historical_minus_swiss_arcsec"),
                         "native_fixed":metrics(subset,"ss_fixed_minus_swiss_arcsec")}
    report["swiss_version"]=swe.version
    report["benchmark"]=by_period
    report["lunar_coordinate_check"]=lunar_geometry()
    report["key_epochs"]=h.research([1370,1436,1438,1500,1572,1644,1729,1730,1900,2000,2026,2030],True)["epochs"]
    a,b=h.anchor_pair(h.load_records()[1])
    report["nominal_year_sensitivity_rates_arcsec_per_century"]=[
        {"year0":y0,"year1":y1,"rate":float((h.arcsec(b["value_dms"])-h.arcsec(a["value_dms"]))*100/(y1-y0))}
        for y0 in a["alternative_year_labels"] for y1 in b["alternative_year_labels"]]
    report["epoch_rule"]="Jan 1 Gregorian TT for Swiss, nominal civil-year axis for secant; no actual observation date claimed."
    report["historical_observation_certified"]=False
    with (OUT/"ANNUAL_COMPARISON.csv").open("w",encoding="utf-8",newline="") as f:
        keys=["year","status","jd_tt","mean_proxy_deg","swiss_mean_deg","historical_minus_swiss_arcsec",
              "ss_fixed_minus_swiss_arcsec","display_rounding_lower_deg","display_rounding_upper_deg"]
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader()
        for r in rows:
            values={k:r[k] for k in keys[:7]}
            values[keys[7]],values[keys[8]]=r["display_rounding_scenario_bounds_deg"]
            w.writerow(values)
    (OUT/"SUMMARY.json").write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({"benchmark":by_period,"lunar_coordinate_check":report["lunar_coordinate_check"],
                      "sensitivity":report["nominal_year_sensitivity_rates_arcsec_per_century"]},indent=2))

if __name__=="__main__":main()
