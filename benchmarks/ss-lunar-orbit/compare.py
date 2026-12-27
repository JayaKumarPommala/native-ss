"""External Swiss comparison. Run with PYTHONPATH=optimized and pyswisseph 2.10.3.2."""
import csv
import json
from fractions import Fraction as Q
from math import sqrt
from pathlib import Path
from statistics import mean

import swisseph as swe
from ss_accuracy import epoch_rules, lunar_orbit as lunar, ss_only as ss

HERE = Path(__file__).resolve().parent
LABELS = {"gretil":"GRETIL_NUMBER_WORDS","ranga":"RANGANATHA_RECURRENCE"}
FLAGS = swe.FLG_MOSEPH | swe.FLG_SPEED


def swiss(t,body):
    values,flags = swe.calc_ut(t,body,FLAGS)
    if flags & FLAGS != FLAGS:
        raise ArithmeticError("unexpected Swiss flags")
    return values


def relative(jd):
    sun,moon = swiss(jd,swe.SUN),swiss(jd,swe.MOON)
    return (moon[0]-sun[0])%360,moon[3]-sun[3]


def crossing(jd,target,seed):
    # Compare the same numbered tithi. Its Swiss crossing may precede the sample.
    dt = seed
    for _ in range(8):
        angle,v = relative(jd+dt)
        err = ss.wrap(angle-target)
        if abs(err)<1e-7 and abs(dt-seed)<2:
            return dt
        dt -= err/v
    raise ArithmeticError("unmatched Swiss tithi")


def comparison(jd,w,events):
    t = epoch_rules.elapsed_day(Q(jd),"R94_NOMINAL_JD")
    r = lunar.trace(t,w)
    eq,lower,upper = map(float,lunar.limits(w))
    sun,moon,apex,node = [swiss(jd,i) for i in (swe.SUN,swe.MOON,swe.MEAN_APOG,swe.MEAN_NODE)]
    D = (moon[0]-sun[0])%360
    relative_rate = (moon[3]-sun[3])*60
    advance = ss.wrap(relative(jd+1)[0]-D)*60
    day_lo,day_hi = map(float,lunar.advance_limits(w))
    if not day_lo <= float(r["following_day_advance_arcmin"]) <= day_hi:
        raise ArithmeticError("24-hour bound violated by native calculation")
    f = {k:float(x) for k,x in r.items()}
    beta = moon[1]*60
    # Swiss values below score residuals and phase-independent bounds only.
    needed = ss.wrap(D-(f["mean_moon_deg"]-f["sun_deg"]))
    row = dict(phase_error_deg=ss.wrap(f["elongation_deg"]-D),
               mandocca_sun_error_deg=ss.wrap(f["mandocca_from_sun_deg"]-(apex[0]-sun[0])),
               pata_sun_error_deg=ss.wrap(f["pata_from_sun_deg"]-(node[0]-sun[0])),
               latitude_argument_error_deg=ss.wrap(f["latitude_argument_deg"]-(moon[0]-node[0])),
               viksepa_error_arcmin=f["viksepa_arcmin"]-beta,
               sun_rate_error_arcmin_day=f["sun_rate_arcmin_day"]-sun[3]*60,
               moon_rate_error_arcmin_day=f["moon_rate_arcmin_day"]-moon[3]*60,
               relative_bhukti_error_arcmin_day=f["relative_bhukti_arcmin_day"]-relative_rate,
               frozen_bhukti_error_arcmin=f["relative_bhukti_arcmin_day"]-advance,
               following_day_error_arcmin=f["following_day_advance_arcmin"]-advance,
               latitude_excess_arcmin=max(0,abs(beta)-float(lunar.LUNAR_LIMIT)),
               rate_excess_arcmin_day=max(0,lower-relative_rate,relative_rate-upper),
               advance_excess_arcmin=max(0,day_lo-advance,advance-day_hi),
               equation_excess_deg=max(0,abs(needed)-eq))
    if events:
        smooth_d,smooth_b = lunar.chord_control(t)
        row.update(chord_phase_error_deg=ss.wrap(float(smooth_d)-D),
                   chord_viksepa_error_arcmin=float(smooth_b)-beta)
        hit = lunar.next_tithi(t,w,state=r)
        seed = float(hit["refined_days"])
        dt = crossing(jd,float(hit["target_deg"]),seed)
        row.update(tithi=hit["tithi_ending"],
                   linear_error_minutes=1440*(float(hit["linear_days"])-dt),
                   refined_error_minutes=1440*(seed-dt),
                   linear_closure_arcsec=float(hit["linear_error_arcsec"]),
                   refined_closure_arcsec=float(hit["closure_arcsec"]))
    return row


def summary(rows):
    out = {"samples":len(rows),"errors":{},"outside":{}}
    for key in rows[0]:
        if key=="tithi":
            continue
        vals = [r[key] for r in rows]
        out["errors"][key] = dict(bias=mean(vals),mae=mean(map(abs,vals)),
                                  rms=sqrt(mean(x*x for x in vals)),max_abs=max(map(abs,vals)))
        if "excess" in key:
            out["outside"][key] = sum(x>0 for x in vals)
    out["outside_any_position_or_advance"] = sum(any(r[k]>0 for k in (
        "equation_excess_deg","advance_excess_arcmin","latitude_excess_arcmin")) for r in rows)
    if "tithi" in rows[0]:
        out["events"] = dict(targets=sorted({r["tithi"] for r in rows}),
                             closer_to_swiss=sum(abs(r["refined_error_minutes"]) <
                                                 abs(r["linear_error_minutes"]) for r in rows))
    return out


def run():
    with (HERE.parent/"ss-solar-clock/solstices.csv").open() as stream:
        old = list(csv.DictReader(stream))
    if len(old)!=1062:
        raise ValueError("incomplete solstice grid")
    report = dict(version=swe.version,axis="R94_NOMINAL_JD",flags=FLAGS,
                  solstices={},daily_2011_2030={})
    for label,w in LABELS.items():
        rows = []
        for record in old:
            jd = float(record["jd_ut"])
            r = comparison(jd,w,True)
            for new,prior in (("phase_error_deg","elongation_error_deg"),
                              ("relative_bhukti_error_arcmin_day","relative_error_arcmin_day"),
                              ("viksepa_error_arcmin","lunar_latitude_error_arcmin")):
                if abs(r[new]-float(record[label+"_"+prior]))>1e-6:
                    raise ArithmeticError("prior benchmark mismatch")
            rows.append(r)
        report["solstices"][label] = summary(rows)
        with (HERE/(label+".csv")).open("w",newline="") as f:
            writer = csv.DictWriter(f,fieldnames=["jd_ut",*rows[0]],lineterminator="\n")
            writer.writeheader()
            for record,row in zip(old,rows):
                writer.writerow(dict(jd_ut=record["jd_ut"],**{k:round(v,10) for k,v in row.items()}))
        print(label,"solstices complete",flush=True)
    start,end = [swe.julday(y,1,1,0,swe.GREG_CAL) for y in (2011,2031)]
    for label,w in LABELS.items():
        rows = [comparison(start+i,w,False) for i in range(int(end-start))]
        report["daily_2011_2030"][label] = summary(rows)
        print(label,"daily complete",flush=True)
    (HERE/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")


if __name__ == "__main__":
    run()
