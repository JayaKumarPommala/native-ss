"""External validation only. Run with PYTHONPATH=optimized and pyswisseph 2.10.3.2."""
import csv
import json
from fractions import Fraction as Q
from math import floor, sqrt
from pathlib import Path
from statistics import mean
import swisseph as swe

from ss_accuracy import solar_clock as clock, epoch_rules, instruments, kapala, ss_only as ss

HERE = Path(__file__).resolve().parent
SITE = (0.,24.,0.)
WITNESSES = {"gretil":"GRETIL_NUMBER_WORDS","ranga":"RANGANATHA_RECURRENCE"}


def event(start, mode):
    rc, result = swe.rise_trans(start,swe.SUN,mode|swe.BIT_HINDU_RISING,
                                SITE,0.,0.,swe.FLG_MOSEPH)
    if rc or not start < result[0] < start+1.1:
        raise ArithmeticError("missing solar crossing")
    return result[0]


def state(jd, body):
    vals, flags = swe.calc_ut(jd,body,swe.FLG_MOSEPH|swe.FLG_SPEED)
    if not flags & swe.FLG_MOSEPH or not flags & swe.FLG_SPEED:
        raise ArithmeticError("unexpected ephemeris or speed flags")
    return vals


def solstice(year, angle):
    jd = swe.solcross_ut(angle,swe.julday(year,1,1,0.,swe.GREG_CAL),swe.FLG_MOSEPH)
    sun,moon = state(jd,swe.SUN),state(jd,swe.MOON)
    eps,_ = swe.calc_ut(jd,swe.ECL_NUT,0)
    if abs(sun[0]-angle)>1e-6 or abs(eps[0]-eps[1]-eps[3])>1e-11:
        raise ArithmeticError("solar longitude or true tilt mismatch")
    a = event(floor(jd+.5)-.5,swe.CALC_RISE)
    b = event(a,swe.CALC_SET)
    c = event(b,swe.CALC_RISE)
    d,n = (Q(b)-Q(a))*60,(Q(c)-Q(b))*60
    if not .99 < c-a < 1.01 or (d>n)!=(angle==90):
        raise ArithmeticError("unexpected day/night sequence")
    # Times only for the inverse. Neither the Swiss tilt nor any Swiss rate enters it.
    ratio = (d-n)/(d+n)
    shadow = clock.geometric_shadow(24)
    reduced = clock.reduce_pair(d,n,shadow)
    tilt = abs(reduced["declination_deg"])
    t = epoch_rules.elapsed_day(Q(jd),"R94_NOMINAL_JD")
    reference = (moon[0]-sun[0])%360
    relative_speed = (moon[3]-sun[3])*60
    turn,span = Q(jd)-Q(a),Q(c)-Q(a)
    row = dict(turn_after_rise_days=float(turn),rise_span_days=float(span),year=year,longitude_deg=angle,jd_ut=jd,day_minutes=float(d*24),
               night_minutes=float(n*24),swiss_true_deg=eps[0],relative_turn_deg=tilt,
               relative_turn_error_arcsec=(tilt-eps[0])*3600,
               swiss_elongation_deg=reference,swiss_relative_arcmin_day=relative_speed)
    solutions = {}
    for label,w in WITNESSES.items():
        # Nominal JD axis is an explicit sampling convention for the orbit diagnostics.
        orbits,period = clock.relative_orbit(t,w,("SUN","MOON"))
        rate = orbits["SUN"]["rate_arcmin_day"]
        if rate not in solutions:
            solutions[rate] = abs(float(clock.moving_declination(d,n,shadow,turn,span,rate)))
        row[label+"_moving_deg"] = solutions[rate]
        row[label+"_moving_error_arcsec"] = (solutions[rate]-eps[0])*3600
        tab = instruments.shadow_for_angle(Q(24),w)
        _,band = kapala.relative_time(d,n,0,tab,0,w)
        stages = {"previous":sum(band)/2,
                  "own_period":clock.table_arc(ratio,tab,w,period),
                  "turn_table":clock.table_arc(ratio,tab,w),
                  "turn_shadow":clock.table_arc(ratio,shadow,w)}
        for name,decl in stages.items():
            row[f"{label}_{name}_error_arcsec"] = (float(abs(decl))-eps[0])*3600
        lunar = orbits["MOON"]
        row[label+"_period_prana"] = float(period)
        row[label+"_elongation_error_deg"] = float(ss.wrap(lunar["elongation_from_sun_deg"]-Q(reference)))
        row[label+"_relative_error_arcmin_day"] = float(lunar["relative_rate_arcmin_day"])-relative_speed
        row[label+"_sun_rate_error_arcmin_day"] = float(orbits["SUN"]["rate_arcmin_day"])-sun[3]*60
        row[label+"_lunar_latitude_error_arcmin"] = float(lunar["latitude_arcmin"])-moon[1]*60
    return row


def summary(values):
    return dict(bias=mean(values),mae=mean(map(abs,values)),rms=sqrt(mean(x*x for x in values)),
                max_abs=max(map(abs,values)))


if __name__ == "__main__":
    rows = [solstice(y,s) for y in range(1500,2031) for s in (90,270)]
    out = dict(swiss=swe.version,solar_events="MOSEPH / BIT_HINDU_RISING",
               location=SITE,years=[1500,2030],count=len(rows),
               signed_error="estimate minus Swiss",metrics={})
    for key in rows[0]:
        if "_error_" in key:
            out["metrics"][key] = summary([r[key] for r in rows])
    with (HERE/"solstices.csv").open("w",newline="") as stream:
        writer = csv.DictWriter(stream,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows({k:round(v,10) for k,v in row.items()} for row in rows)
    (HERE/"summary.json").write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
