"""External benchmark only. Run with PYTHONPATH=optimized and pyswisseph 2.10.3.2."""
import csv
import json
from math import acos, atan2, cos, degrees, fsum, hypot, radians, sin, sqrt
from pathlib import Path
from statistics import mean

import swisseph as swe
from ss_accuracy import lunar_axes as axes

HERE = Path(__file__).resolve().parent
BASE = swe.FLG_MOSEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT
CART = BASE | swe.FLG_XYZ | swe.FLG_J2000
NADI = 1/60


def position(jd,body,flags):
    x,used = swe.calc_ut(jd,body,flags)
    if used & flags != flags:
        raise ArithmeticError("unexpected Swiss configuration")
    return x


def elongation(jd):
    return (position(jd,swe.MOON,BASE)[0]-position(jd,swe.SUN,BASE)[0])%360


def normal(jd,body):
    # Instantaneous pole from the independent Swiss velocity channel.
    x,y,z,dx,dy,dz = position(jd,body,CART|swe.FLG_SPEED)
    return y*dz-z*dy,z*dx-x*dz,x*dy-y*dx


def ecliptic_tilt(jd):
    # Ecliptic of date, not the local solar arc plane.
    x,y,z,u,v,w = position(jd,swe.MOON,BASE|swe.FLG_XYZ|swe.FLG_SPEED)
    return degrees(atan2(hypot(y*w-z*v,z*u-x*w),abs(x*v-y*u)))


def tilt(jd):
    sun,moon = (normal(jd,b) for b in (swe.SUN,swe.MOON))
    dot = sum(a*b for a,b in zip(sun,moon))/(hypot(*sun)*hypot(*moon))
    ref = degrees(acos(min(1,abs(dot))))
    def rays(b):
        return [position(jd+h,b,CART)[:3] for h in (-NADI,NADI)]
    obs = axes.inclination(rays(swe.SUN),rays(swe.MOON))
    ecliptic = ecliptic_tilt(jd)
    return dict(jd_ut=jd,ray_tilt_deg=obs,velocity_tilt_deg=ref,
                ecliptic_tilt_deg=ecliptic,vs_ecliptic_arcsec=(obs-ecliptic)*3600,
                tilt_error_arcsec=(obs-ref)*3600)


def mixed(jd):
    return axes.mixed_difference([elongation(jd+float(d)) for d in axes.OFFSETS])


def daily(jd):
    row = tilt(jd)
    row["mixed_deg"] = mixed(jd)
    # Compare at the preselected lag. No adjustment to amplitude, phase, or period.
    row["mixed_repeat_difference_deg"] = mixed(jd+float(360/axes.EVECTION))-row["mixed_deg"]
    row["tilt_repeat_error_arcmin"] = (row["ray_tilt_deg"]-ecliptic_tilt(jd+float(360/axes.NODE_AXIS)))*60
    row["one_day_deg"] = (elongation(jd+0.5)-elongation(jd-0.5)+180)%360-180
    return row


def spectrum(values,rate):
    # Rectangular-window projection at the proposed rate, never an estimated frequency.
    avg,n = mean(values),len(values)
    angle = radians(float(rate))
    re = fsum((v-avg)*cos(i*angle) for i,v in enumerate(values))
    im = fsum((v-avg)*sin(i*angle) for i,v in enumerate(values))
    return 2*hypot(re,im)/n


def diagnostics(rows):
    x = [r["mixed_deg"] for r in rows]
    advance = [r["one_day_deg"] for r in rows]
    tilt = [r["ray_tilt_deg"] for r in rows]
    def scaled(rate):
        # Centered one-day change of a sine has amplitude 2 sin(rate/2).
        return spectrum(advance,rate)/(2*abs(sin(radians(float(rate)/2))))
    def neighbors(v,rate):
        return [spectrum(v,float(rate)+i*360/len(v)) for i in (-1,1)]
    return dict(count=len(rows),
                mixed_repeat_mae_deg=mean(abs(r["mixed_repeat_difference_deg"]) for r in rows),
                tilt_repeat_mae_arcmin=mean(abs(r["tilt_repeat_error_arcmin"]) for r in rows),
                ecliptic_axis_deg=spectrum([r["ecliptic_tilt_deg"] for r in rows],axes.NODE_AXIS),
                mixed_evection_deg=spectrum(x,axes.EVECTION),
                mixed_mirror_deg=spectrum(x,axes.MIRROR),
                mixed_adjacent_deg=neighbors(x,axes.EVECTION),
                advance_evection_deg=scaled(axes.EVECTION),advance_mirror_deg=scaled(axes.MIRROR),
                tilt_axis_deg=spectrum(tilt,axes.NODE_AXIS),
                tilt_axis_adjacent_deg=neighbors(tilt,axes.NODE_AXIS),
                velocity_axis_deg=spectrum([r["velocity_tilt_deg"] for r in rows],axes.NODE_AXIS))


def errors(rows):
    v = [r["ray_tilt_deg"] for r in rows]
    e = [r["tilt_error_arcsec"] for r in rows]
    ecliptic = [r["ecliptic_tilt_deg"] for r in rows]
    return dict(ecliptic_min_deg=min(ecliptic),ecliptic_max_deg=max(ecliptic),
                ecliptic_mean_deg=mean(ecliptic),
                vs_ecliptic_mae_arcsec=mean(abs(r["vs_ecliptic_arcsec"]) for r in rows),
                count=len(v),min_deg=min(v),max_deg=max(v),mean_deg=mean(v),
                mae_arcsec=mean(map(abs,e)),rms_arcsec=sqrt(mean(x*x for x in e)),
                max_abs_arcsec=max(map(abs,e)))


def write(name,rows):
    with (HERE/name).open("w",newline="") as stream:
        w = csv.DictWriter(stream,fieldnames=rows[0],lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k:round(x,10) for k,x in r.items()})


def main():
    start,cut,end = [swe.julday(y,1,1,0,swe.GREG_CAL) for y in (2011,2021,2031)]
    rows = [daily(start+i) for i in range(int(end-start))]
    with (HERE.parent/"ss-solar-clock/solstices.csv").open() as stream:
        seasons = [tilt(float(r["jd_ut"])) for r in csv.DictReader(stream)]
    if len(rows)!=7305 or len(seasons)!=1062:
        raise ValueError("unexpected grid")
    out = dict(swiss=swe.version,longitude_flags=BASE,vector_flags=CART,
               velocity_flags=CART|swe.FLG_SPEED,ecliptic_flags=BASE|swe.FLG_XYZ|swe.FLG_SPEED,
               half_span_days=NADI,
               ss=axes.run(dict(mode="ss_lunar_axes",profile=axes.PROFILE)),
               daily_tilt=errors(rows),solstice_tilt=errors(seasons),
               fixed_frequency=dict(full=diagnostics(rows),first=diagnostics(rows[:int(cut-start)]),
                                    second=diagnostics(rows[int(cut-start):])))
    write("daily.csv",rows)
    write("solstices.csv",seasons)
    (HERE/"summary.json").write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()
