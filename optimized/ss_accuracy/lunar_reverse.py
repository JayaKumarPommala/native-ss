"""Reverse tests of SS lunar solar dependence. No ephemeris or fitted coefficients."""
import json
import math
from fractions import Fraction as Q
from pathlib import Path
import sys

from . import lunar_amplitudes as iv
from . import lunar_axes as axes
from . import epoch_rules as ep, lunar_orbit
from . import ss_only as ss

P = float(360 / axes.EVECTION)
T = float(360 / axes.NODE_AXIS)


def commentary_disk(moon_arcmin):
    """Shukla's Parameśvara witness, IV.2 and IV.7. Printed pp. 58 and 60. See variant notes 4 and 9.

    These are alternative inverses. A distance ratio does not prescribe speed.
    """
    d = iv.positive(moon_arcmin)
    return {"manda_karna_over_radius":iv.M0/d,
            "shortcut_speed_deg_day":d*Q(247,10)/60}


def recover(phases, values):
    """Solve y = c + a cos(phase) + b sin(phase) at three distinct phases."""
    x, y = zip(*[(math.cos(math.radians(v)),math.sin(math.radians(v))) for v in phases])
    dx, ex = x[1]-x[0], x[2]-x[0]
    dy, ey = y[1]-y[0], y[2]-y[0]
    det = dx*ey-ex*dy
    if abs(det) < 1e-12:
        raise ValueError("singular phase triple")
    u, v = values[1]-values[0], values[2]-values[0]
    return math.hypot(u*ey-v*dy, v*dx-u*ex)/abs(det)


def source_test(witness):
    """Compare the actual engine at fixed lunar anomaly and changing solar phase."""
    month = lunar_orbit.periods()["anomalistic"]
    longitude, envelope, limits, corrections = [], [], [], []
    for j in range(96):
        E, I, eq, scale = [], [], [], []
        for k in range(3):
            day = (Q(j,96)+k)*month
            moon = ss.planet_state(day,"MOON",witness,motion_radius="TRIJYA")
            m = moon["mean_state"]
            sun = ep.phase_from_creation("SUN",ep.KALI_DAYS+day)
            a = axes.phases(m["mean_longitude_deg"],sun,m["apsis_deg"],m["node_deg"])
            E.append(a["evection_deg"])
            I.append(a["solar_node_axis_deg"])
            eq.append(ss.wrap(moon["true_longitude_deg"]-m["mean_longitude_deg"]))
            basis = ss.jy(moon["latitude_argument_deg"],witness)/ss.R
            if not basis:
                raise ArithmeticError("cannot invert latitude at the node")
            scale.append(moon["latitude_arcmin"]/basis/60)
        longitude.append(recover(E,eq))
        envelope.append(recover(I,scale))
        limits.extend(scale)
        corrections.extend(eq)
    return dict(witness=witness, anomaly_steps=len(longitude),
                peak_manda_deg=float(max(corrections)), latitude_limit_deg=float(max(limits)),
                limit_range_arcmin=float(60*(max(limits)-min(limits))),
                explicit_evection_deg=max(longitude),
                explicit_inclination_modulation_deg=max(envelope))


def centered_tilts(vectors):
    """Direction-only tangent from three symmetric chords, cancelling h² and h⁴."""
    for j in range(3,len(vectors)-3):
        x,y,z = vectors[j]
        u,v,w = (sum(c*(vectors[j+h][k]-vectors[j-h][k])
                     for h,c in enumerate((45,-9,1),1)) for k in range(3))
        yield math.degrees(math.atan2(math.hypot(y*w-z*v,z*u-x*w),abs(x*v-y*u)))


def project(values, period):
    """Complex semiamplitude on an evenly spaced daily grid, Hann window."""
    n = len(values)
    if n < 3 or not math.isfinite(period) or period <= 2:
        raise ValueError("need three or more days and period above Nyquist limit")
    w = [1-math.cos(math.tau*j/(n-1)) for j in range(n)]
    total = math.fsum(w)
    center = math.fsum(x*v for x,v in zip(w,values))/total
    def part(fn):
        return math.fsum(x*(v-center)*fn(math.tau*j/period)
                         for j,(x,v) in enumerate(zip(w,values)))
    return 2*complex(part(math.cos),-part(math.sin))/total


def from_directions(samples):
    """Independent of disk, velocity and pole data. Consecutive geocentric days."""
    if len(samples) < math.ceil(2*T)+1:
        raise ValueError("need at least two solar-node cycles of daily directions")
    increments, tilts, vectors = [], [], []
    previous = None
    for entry in samples:
        t, lon, lat = (float(iv.number(x)) for x in entry)
        if not 0 <= lon < 360 or abs(lat) >= 90:
            raise ValueError("invalid longitude or latitude")
        if previous is not None:
            t0, l0, b0 = previous
            if t-t0 != 1:
                raise ValueError("expected consecutive days")
            delta = (lon-l0+180)%360-180
            if not 0 < delta < 180:
                raise ValueError("expected eastward daily lunar motion")
            increments.append(delta)
            tilts.append(iv.tilt(delta,-60*b0,-60*lat))
        l,b = math.radians(lon),math.radians(lat)
        vectors.append((math.cos(b)*math.cos(l), math.cos(b)*math.sin(l), math.sin(b)))
        previous = t,lon,lat
    # First differences turn uniform drift into a removable constant.
    gain = 2*math.sin(math.pi/P)
    return dict(samples=len(samples), evection_deg=abs(project(increments,P))/gain,
                pair_inclination_deg=abs(project(tilts,T)),
                inclination_modulation_deg=abs(project(list(centered_tilts(vectors)),T)),
                evection_days=P, inclination_days=T)


def run(req):
    if req.get("mode") != "ss_lunar_reverse" or req.keys()-{"mode","daily_directions"}:
        raise ValueError("expected ss_lunar_reverse without constant overrides")
    return dict(commentary_mean_disk_check={k:float(v) for k,v in commentary_disk(iv.M0).items()},
                literal_model=[source_test(w) for w in ss.WITNESSES],
                independent_ss_observations=None,
                supplied_series=from_directions(req["daily_directions"]) if "daily_directions" in req else None)


if __name__ == "__main__":
    print(json.dumps(run(json.loads(Path(sys.argv[1]).read_text())),indent=2,allow_nan=False))
