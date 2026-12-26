"""Independent model benchmark. Run from repo root with optional pinned Swiss installed."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
from importlib.metadata import version
import json
import logging
import math
from pathlib import Path
import statistics
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"optimized"))
import physical_obliquity as p
from ss_accuracy import obliquity_history as ss, birth_calendar as c
import swisseph as swe

LOG=logging.getLogger("physical_obliquity.benchmark")
SS_CONTINUOUS=math.degrees(math.asin(1397/3438))
# This is a nominal mapping from the SS calendar anchor, not an ancient TT observation.
NATIVE_ZERO_NOMINAL_JD=Fraction(c.EPOCH)-Fraction(1,2)-Fraction(str(c.REFERENCE_LONGITUDE_DEG))/360


def row(label,jd):
    x=p.evaluate(jd,True)
    a,b=(x["external_models"][k] for k in ("LASKAR_1986","LASKAR_2004_REDUCED"))
    swiss=x["swiss"]
    mean=swiss["mean_deg"]
    return {"epoch":label,"jd_tt":jd,"julian_years_from_j2000":x["julian_years_from_j2000"],
            "ss_fixed_deg":24.0,"ss_continuous_deg":SS_CONTINUOUS,
            "laskar1986_mean_deg":a["mean_deg"],"laskar1986_rate_arcsec_century":a["rate_arcsec_per_julian_century"],
            "la2004_reduced_mean_deg":b["mean_deg"],"la2004_reduced_rate_arcsec_century":b["rate_arcsec_per_julian_century"],
            "swiss_mean_deg":mean,"swiss_true_deg":swiss.get("true_deg"),
            "swiss_nutation_obliquity_deg":swiss.get("nutation_obliquity_deg"),
            "swiss_flags":swiss.get("return_flags"),
            "laskar1986_minus_swiss_arcsec":a.get("minus_swiss_mean_arcsec"),
            "la2004_reduced_minus_swiss_arcsec":b.get("minus_swiss_mean_arcsec"),
            "ss_fixed_minus_swiss_arcsec":(24-mean)*3600 if mean is not None else None,
            "ss_continuous_minus_swiss_arcsec":(SS_CONTINUOUS-mean)*3600 if mean is not None else None}


def write_csv(path,rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader()
        for r in rows:
            writer.writerow({k:f"{v:.10f}" if isinstance(v,float) else v for k,v in r.items()})


def stats(rows,key):
    items=[(r,r[key]) for r in rows if r[key] is not None]
    if not items:return None
    arr=[v for _,v in items]
    maxrow,maxval=max(items,key=lambda x:abs(x[1]))
    return {"count":len(arr),"mean_signed_arcsec":statistics.fmean(arr),
            "mae_arcsec":statistics.fmean(map(abs,arr)),
            "rmse_arcsec":math.sqrt(statistics.fmean(x*x for x in arr)),
            "max_abs_arcsec":abs(maxval),"max_signed_arcsec":maxval,
            "max_epoch":maxrow["epoch"],"max_jd_tt":maxrow["jd_tt"]}


def grid_stats(rows):
    return {k:stats(rows,k+"_minus_swiss_arcsec")
            for k in ("laskar1986","la2004_reduced","ss_fixed","ss_continuous")}


def annual(year):
    label=f"{year} CE" if year>0 else f"{1-year} BCE"
    jd=p.calendar_jd_tt(year,1,1)
    assert jd==swe.julday(year,1,1,0,swe.GREG_CAL)
    return row(label,jd)


def relative(years):
    return row(f"J2000 {years:+d} Julian years", p.J2000+p.JULIAN_YEAR_DAYS*years)


def native_scope():
    counts=Counter()
    records=[]
    for year,labels in ss.epoch_boundaries():
        counts["total"]+=1
        if year<ss.CREATION:
            counts["pre_creation_no_physical_mapping"]+=1
            continue
        day=(year-ss.KALI)*ss.YEAR
        jd=float(NATIVE_ZERO_NOMINAL_JD+day)
        t=p.years_from_j2000(jd)
        has86=p.L86_LIMITS[0]<=t<=p.L86_LIMITS[1]
        has04=p.LA04_LIMITS[0]<=t<=p.LA04_LIMITS[1]
        has_swiss=p.SWISS_LIMITS[0]<=t<=p.SWISS_LIMITS[1]
        counts["laskar1986_in_domain"]+=has86
        counts["la2004_reduced_in_domain"]+=has04
        counts["swiss_in_domain"]+=has_swiss
        if not (has86 or has04 or has_swiss):
            counts["outside_all_physical_domains"]+=1
            continue
        records.append({"native_epoch_labels":labels,"kali_year_exact":str(year-ss.KALI),
                        "native_civil_day_exact":str(day),"nominal_mapping_not_observation":True,
                        **row(labels,jd)})
    assert counts["total"]==counts["pre_creation_no_physical_mapping"]+counts["outside_all_physical_domains"]+len(records)
    return dict(counts),records


def crossing(fn, lo, hi, target):
    """Bisection on one bracketed crossing, not an epoch estimator."""
    assert (fn(lo)-target)*(fn(hi)-target)<0
    sign=fn(lo)>target
    for _ in range(50):
        mid=(lo+hi)/2
        if (fn(mid)>target)==sign:lo=mid
        else:hi=mid
    return (lo+hi)/2


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,default=ROOT/"research"/"physical-obliquity")
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    logging.basicConfig(level=logging.INFO,format="%(levelname)s %(name)s %(message)s")
    assert version("pyswisseph")=="2.10.3.2" and swe.version=="2.10.03"
    assert p.calendar_jd_tt(-3101,2,18,"JULIAN")==swe.julday(-3101,2,18,0,swe.JUL_CAL)==588465.5

    historical=[annual(y) for y in range(-4999,2031)]
    modern=historical[1500+4999:]
    assert len(historical)==7030 and len(modern)==531
    LOG.info("PHYSICAL_BENCH historical=%d modern=%d",len(historical),len(modern))
    polynomial=[relative(t) for t in range(-10000,10001)]
    long_period=[relative(t) for t in range(-200000,200001,100)]
    LOG.info("PHYSICAL_BENCH polynomial=%d long_period=%d",len(polynomial),len(long_period))
    keyyears=(-4999,-3999,-3101,-2999,-1999,-999,1,499,1000,1500,1700,1800,1860,1900,1950,2000,2026,2030)
    key=[annual(y) for y in keyyears]
    key.extend([row("Kali Julian calendar label, nominal midnight TT",588465.5),
                row("Inherited Ujjain-reference Kali origin, nominal TT",float(NATIVE_ZERO_NOMINAL_JD)),
                row("J2000.0 TT",p.J2000)])
    scope,native=native_scope()
    LOG.info("PHYSICAL_BENCH native_scope=%s",scope)

    # Retain all modern annual values; sparse full-range samples supplement the
    # summary calculated on the complete reproducible grids, not a selected subset.
    write_csv(args.output/"HISTORICAL_KEY_EPOCHS.csv",key)
    write_csv(args.output/"ANNUAL_1500_2030.csv",modern)
    write_csv(args.output/"POLYNOMIAL_CENTURY_GRID.csv",polynomial[::100])
    write_csv(args.output/"LONG_PERIOD_MILLENNIUM_GRID.csv",long_period[::10])
    write_csv(args.output/"SS_NATIVE_SUPPORTED_EPOCHS.csv",native)
    bounds={"start_tt_jd":p.J2000-10000*p.JULIAN_YEAR_DAYS,"end_tt_jd":p.J2000}
    crossings={}
    for label,fn in (("LASKAR_1986",lambda x:p.laskar1986(x)["mean_deg"]),
                     ("SWISS_MEAN",lambda x:p.swiss_obliquity(x)["mean_deg"])):
        jd=crossing(fn,bounds["start_tt_jd"],bounds["end_tt_jd"],24)
        crossings[label]={"jd_tt":jd,"julian_years_from_j2000":p.years_from_j2000(jd),
                          "proleptic_gregorian_date_tt":list(c.gregorian(math.floor(jd+.5)))}
    summary={"profile":p.PROFILE,"scope":"EXTERNAL_MODEL_COMPARISON_NOT_OBSERVATIONAL_CERTIFICATION",
             "time_scale":"TT","swiss":{"package":version("pyswisseph"),"library":swe.version,
             "api":"swe.calc(jd_tt, swe.ECL_NUT, 0)","mean_index":1,"true_index":0,
             "nutation_obliquity_index":3,"mean_model":"Vondrak 2011 (source default, unmodified)",
             "model_lineage":"Vondrak et al. 2011 sec. 2.2 uses La93 precession/obliquity with updated constants; not an independent observational reference.",
             "distinct_return_flags":sorted({r["swiss_flags"] for r in long_period})},
             "ranges":{"laskar1986_years_from_j2000":p.L86_LIMITS,
                       "la2004_reduced_years_from_j2000":p.LA04_LIMITS,"swiss_years_from_j2000":p.SWISS_LIMITS},
             "sample_definitions":{"modern":"1500–2030 CE, annually on 1 January 00 TT",
                                   "historical":"5000 BCE–2030 CE, annually on 1 January 00 TT, year 0=1 BCE",
                                   "polynomial":"-10000..+10000 Julian years from J2000, 1 Julian-year step",
                                   "long_period":"-200000..+200000 Julian years from J2000, 100 Julian-year step"},
             "benchmarks":{"modern_1500_2030":grid_stats(modern),
                           "historical_5000bce_2030":grid_stats(historical),
                           "polynomial_full_domain":grid_stats(polynomial),
                           "long_period_swiss_domain":grid_stats(long_period)},
             "native_epoch_coverage":scope,"historical_key_epochs":key,
             "single_bracket_24deg_crossings_not_dating":crossings,
             "qualification":"No fit, constant changes, or historical observations. Reduced La2004 is approximate; no extrapolation through the kalpa."}
    (args.output/"COMPARISON_SUMMARY.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({"swiss":summary["swiss"],"benchmarks":summary["benchmarks"],
                      "native_epoch_coverage":scope,"crossings":crossings},indent=2))
    for item in ("Kali Julian calendar label, nominal midnight TT","J2000.0 TT","2026 CE","2030 CE"):
        r=next(r for r in key if r["epoch"]==item)
        print(item, r["laskar1986_mean_deg"],r["swiss_mean_deg"],r["laskar1986_minus_swiss_arcsec"])

if __name__=="__main__":
    main()
