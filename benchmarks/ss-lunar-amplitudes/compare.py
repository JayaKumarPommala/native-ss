"""Swiss-only synthetic observations. Run with PYTHONPATH=optimized, pyswisseph 2.10.3.2."""
import csv
import json
from math import atan2, cos, degrees, fsum, hypot, radians, sin, tau
from pathlib import Path
from statistics import mean

import swisseph as swe
from ss_accuracy import lunar_amplitudes as model
from ss_recovered import ss_source_projection_rules as vi

HERE = Path(__file__).resolve().parent
FLAGS = swe.FLG_MOSEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT | swe.FLG_SPEED
START, RECENT, END = (swe.julday(y, 1, 1, 0) for y in (1500, 2011, 2031))


def state(t, body=swe.MOON, extra=0):
    pos, used = swe.calc_ut(t, body, FLAGS | extra)
    if used & (FLAGS | extra) != FLAGS | extra:
        raise ArithmeticError("unexpected Swiss flags")
    return pos


def disk(t, body):
    return 60*swe.pheno_ut(t, body, swe.FLG_MOSEPH)[3]


def pole(t):
    x, y, z, u, v, w = state(t, extra=swe.FLG_XYZ)
    return degrees(atan2(hypot(y*w-z*v, z*u-x*w), abs(x*v-y*u)))


def arc(a, b):
    p, q = state(a), state(b)
    return model.tilt(q[0]-p[0], -60*p[1], -60*q[1])


def daily():
    longitude = 0.
    for j in range(int(END-RECENT)):
        t = RECENT+j
        moon, sun = state(t), state(t, swe.SUN)
        longitude += (moon[0]-longitude+180) % 360-180
        M = disk(t, swe.MOON)
        yield dict(jd_ut=t, longitude_deg=longitude, speed=moon[3], sun_speed=sun[3],
                   apogee_speed=state(t, swe.MEAN_APOG)[3], node_speed=state(t, swe.MEAN_NODE)[3],
                   moon_arcmin=M, proxy_speed=float(model.MEAN_SPEED/model.M0)*M,
                   arc_deg=arc(t-1/24, t+1/24), pole_deg=pole(t))


def contact(t):
    # Geocentric directions sampled at Swiss contact times, in the VI lunar sense.
    m, s = state(t), state(t, swe.SUN)
    return ((s[0]-m[0]) % 360-180)*60, -m[1]*60


def eclipses():
    t = START-1
    while True:
        kind, times = swe.lun_eclipse_when(t, swe.FLG_MOSEPH, swe.ECL_PARTIAL | swe.ECL_TOTAL)
        mid, _, a, b, c, d = times[:6]
        if mid >= END:
            return
        if not (t < mid and a < mid < b):
            raise ArithmeticError("invalid contact sequence")
        t = mid+1
        if mid < START:
            continue
        p, q, r = map(contact, (a, mid, b))
        outer = (hypot(*p)+hypot(*r))/2
        path = vi.path(p, q, r)
        M, S = disk(mid, swe.MOON), disk(mid, swe.SUN)
        inner = recovered = None
        if kind & swe.ECL_TOTAL:
            if not a < c < mid < d < b:
                raise ArithmeticError("invalid totality sequence")
            inner = (hypot(*contact(c))+hypot(*contact(d)))/2
            recovered, U = map(float, model.diameters(outer, inner))
        else:
            U = 2*outer-M
        inv = model.inverse(M, S, U)
        # VI rigid-disk estimator. Use contact-only lunar size for totals.
        chord = None
        status = "COMPUTED"
        if max(abs(p[1]), abs(r[1])) > outer:
            status = "OUTSIDE_MEAN_RADIUS"
        elif p[0] <= 0 or r[0] >= 0:
            status = "SAME_SIDE"
        else:
            plane = model.chord_plane(recovered if recovered is not None else M, S, U, p[1], r[1])
            chord = plane["local_tilt_deg"]
        signed = model.signed_plane(recovered if recovered is not None else M, S, p[1], r[1], p[0], r[0])
        timed = model.signed_plane(M, S, p[1], r[1], p[0], r[0], b-a)
        yield dict(timed_deg=timed["local_tilt_deg"], signed_deg=signed["local_tilt_deg"], chord_deg=chord, chord_status=status, y1=p[1], y4=r[1], x1=p[0], x4=r[0], jd_ut=mid, u1=a, u4=b, u2=c or None, u3=d or None, path=path["status"],
                   outer_arcmin=outer, inner_arcmin=inner, contact_moon_arcmin=recovered,
                   moon_arcmin=M, sun_arcmin=S, umbra_arcmin=U,
                   closure_arcmin=float(inv["closure_arcmin"]),
                   speed=state(mid)[3], disk_speed=float(inv["moon_ratio"]*model.MEAN_SPEED),
                   shadow_speed=float(inv["moon_ratio_from_shadow"]*model.MEAN_SPEED),
                   arc_deg=arc(a,b), pole_deg=pole((a+b)/2))


def summarize(rows):
    def stats(key):
        vals = [r[key] for r in rows if r[key] is not None]
        return dict(min_deg=min(vals), max_deg=max(vals), half_range_deg=(max(vals)-min(vals))/2)
    errors = [3600*abs(r["arc_deg"]-r["pole_deg"]) for r in rows]
    extra = {}
    if "chord_deg" in rows[0]:
        errors2 = [3600*abs(r["chord_deg"]-r["pole_deg"]) for r in rows if r["chord_deg"] is not None]
        signed_errors = [3600*abs(r["signed_deg"]-r["pole_deg"]) for r in rows]
        timed_errors = [3600*abs(r["timed_deg"]-r["pole_deg"]) for r in rows]
        extra = dict(timed_mae_arcsec=mean(timed_errors), timed_max_error_arcsec=max(timed_errors),
                     signed_mae_arcsec=mean(signed_errors), signed_max_error_arcsec=max(signed_errors),
                     chord=stats("chord_deg"), chord_count=len(errors2),
                     outside_radius=sum(r["chord_status"]=="OUTSIDE_MEAN_RADIUS" for r in rows),
                     same_side=sum(r["chord_status"]=="SAME_SIDE" for r in rows), chord_mae_arcsec=mean(errors2),
                     chord_max_error_arcsec=max(errors2))
    return dict(**extra, n=len(rows), arc=stats("arc_deg"), pole=stats("pole_deg"),
                tilt_mae_arcsec=mean(errors), tilt_max_error_arcsec=max(errors))


def spectrum(rows):
    # Hann-windowed diagnostics. Frequencies come solely from Swiss mean rates.
    n = len(rows)
    weights = [1-cos(tau*j/(n-1)) for j in range(n)]
    W = fsum(weights)

    def average(key):
        return fsum(w*r[key] for w,r in zip(weights, rows))/W

    def amplitude(key, period, drift=0.):
        center = average(key) - drift*(n-1)/2
        def component(fn):
            return fsum(w*(r[key]-center-drift*j)*fn(tau*j/period)
                        for j,(w,r) in enumerate(zip(weights, rows)))
        return 2*complex(component(cos), -component(sin))/W

    moon, sun = average("speed"), average("sun_speed")
    P = 360/(moon-2*sun+average("apogee_speed"))
    T = 180/(sun-average("node_speed"))
    lunar = amplitude("longitude_deg", P, moon)
    disk_signal = amplitude("moon_arcmin", P)
    dM = abs(disk_signal)
    phase = disk_signal/(1j*lunar)  # compare disk phase to the derivative
    return dict(n=n, evection_days=P, inclination_days=T, disk_semiamplitude_arcmin=dM,
                iv_proxy_deg=model.longitude_amplitude(P,dM),
                swiss_longitude_deg=abs(lunar), disk_vs_speed_phase_deg=degrees(atan2(phase.imag,phase.real)),
                swiss_speed_equivalent_deg=abs(amplitude("speed",P))*P/tau,
                arc_inclination_deg=abs(amplitude("arc_deg",T)),
                pole_inclination_deg=abs(amplitude("pole_deg",T)),
                speed_mae_deg_day=mean(abs(r["speed"]-r["proxy_speed"]) for r in rows))


def save(name, rows):
    with (HERE/name).open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        for row in rows:
            if name == "daily.csv":
                row = {key: format(val, ".12g") for key,val in row.items()}
            writer.writerow(row)


def main():
    days, events = list(daily()), list(eclipses())
    recent = [e for e in events if e["jd_ut"] >= RECENT]
    totals = [e for e in events if e["inner_arcmin"] is not None]
    split = int(swe.julday(2021,1,1,0)-RECENT)
    result = dict(backend="Swiss Ephemeris "+swe.version+" / Moshier", flags=FLAGS,
                  dates="UT, proleptic Gregorian. Daily 2011–2030. Umbral maxima 1500–2030.",
                  source_only=dict(evection_deg=None, inclination_amplitude_deg=None),
                  spectra=dict(full=spectrum(days), first=spectrum(days[:split]), second=spectrum(days[split:])),
                  daily=summarize(days), eclipses=summarize(events), recent_eclipses=summarize(recent),
                  contacts=dict(total=len(totals), partial=len(events)-len(totals),
                    path_count=sum(e["path"]=="COMPUTED" for e in events),
                    total_disk_mae_arcmin=mean(abs(e["contact_moon_arcmin"]-e["moon_arcmin"]) for e in totals),
                    closure_mae_arcmin=mean(abs(e["closure_arcmin"]) for e in events),
                    disk_speed_mae_deg_day=mean(abs(e["disk_speed"]-e["speed"]) for e in events),
                    shadow_speed_mae_deg_day=mean(abs(e["shadow_speed"]-e["speed"]) for e in events)))
    save("daily.csv", days)
    save("eclipses.csv", events)
    (HERE/"summary.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
