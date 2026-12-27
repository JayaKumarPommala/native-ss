"""Printed Parameśvara IV.2 with two explicit geometric reconstructions.

No Swiss inputs or updates to native phase tables. Numbers of verses below
refer to Shukla's 1957 edition. See MANDA_KARNA.md for the apparatus.
"""
from fractions import Fraction as Q
import json
from pathlib import Path
import sys

from . import epoch_rules as ep, exact, planet_rules as rules, ss_only as ss
from . import lunar_amplitudes as iv
from ss_recovered.ss_source_eclipse_rules import EARTH_D
from .lunar_reverse import recover

# Shukla Sanskrit p. 9, notes 3–4 and introduction p. 51.
COUNTS = {"SHUKLA_1957": (488211,-232234),
          "REPOSITORY": (exact.REV["MOON_APOGEE"],exact.REV["MOON_NODE"])}
TABLE = "RANGANATHA_RECURRENCE"
R = Q(exact.RADIUS)


def rates(profile):
    apogee,node = COUNTS[profile]
    return tuple(Q(360*n,exact.CIVIL) for n in (exact.MOON,exact.SUN,apogee,node))


def periods(profile):
    l,s,a,n = rates(profile)
    return dict(anomaly=360/(l-a), latitude=360/(l-n),
                evection=360/(l-2*s+a), inclination=180/(s-n))


def geometry(anomaly, witness=TABLE):
    """II.34, 38–39. Argument = mandocca minus mean longitude."""
    arg = iv.number(anomaly)%360
    stage = rules.correction("MOON","MANDA",0,arg,ss.wkey(witness))
    b,c = stage["bhujaphala_jya"],stage["kotiphala_jya"]
    # Signed koti already includes the quadrant. Do not apply its sign twice.
    k = rules.root((R+c)**2 + b*b)
    # Raṅganātha on II.39 discusses this projection and why it is omitted.
    projected = rules.inv(b*R/k,ss.wkey(witness))
    fixed_sine_k = rules.root(R*R-b*b)+c
    return dict(argument_deg=arg, bhujaphala=b, kotiphala=c,
                manda_deg=stage["equation_deg"], projected_manda_deg=projected,
                karna=k, fixed_sine_karna=fixed_sine_k,
                disk_arcmin=iv.M0*R/k, alternative_disk_arcmin=iv.M0*R/fixed_sine_k,
                suci_yojana=EARTH_D*R/k)


def state(day, profile, witness=TABLE):
    """Pure SS prediction. Day is a rational Kali civil day on the existing axis."""
    l,s,a,n = rates(profile)
    t = ep.KALI_DAYS + day
    L,S,A,N = ((x*t)%360 for x in (l,s,a,n))
    g = geometry(A-L,witness)
    key = ss.wkey(witness)
    lon = (L+g["manda_deg"])%360
    lat = rules.latitude_from_stage("MOON",lon,N,key)
    return dict(**g, longitude_deg=lon, latitude_arcmin=lat["latitude_arcmin"],
                latitude_argument_deg=lat["latitude_argument_deg"],
                evection_phase=(L-2*S+A+180)%360, tilt_phase=2*(S-N)%360)


def matched(profile,witness=TABLE):
    """Measure changes at equal lunar anomaly across three revolutions."""
    month = periods(profile)["anomaly"]
    maxima = {}
    for j in range(96):
        rows = [state((Q(j,96)+k)*month,profile,witness) for k in range(3)]
        if len({row["argument_deg"] for row in rows}) != 1:
            raise ArithmeticError("unmatched anomalies")
        for row in rows:
            basis = ss.jy(row["latitude_argument_deg"],witness)/R
            if not basis:
                raise ArithmeticError("singular latitude inversion")
            row["scale_deg"] = row["latitude_arcmin"]/basis/60
        for key in ("manda_deg","projected_manda_deg","disk_arcmin","alternative_disk_arcmin","scale_deg"):
            phase = "tilt_phase" if key == "scale_deg" else "evection_phase"
            amplitude = recover([r[phase] for r in rows], [r[key] for r in rows])
            maxima[key] = max(maxima.get(key,0.),amplitude)
    return maxima


def run(req):
    if req.get("mode") != "ss_manda_karna" or req.keys()-{"mode","anomalies_deg","witness"}:
        raise ValueError("expected ss_manda_karna without overrides")
    w = req.get("witness",TABLE)
    ss.wkey(w)
    angles = req.get("anomalies_deg",[0,90,180,270])
    if not isinstance(angles,list) or not angles:
        raise ValueError("provide a nonempty list of anomalies")
    return dict(witness=w, source="Shukla 1957, pp. 9, 22, 30–32, 36, 58–60",
                geometry_status="DERIVED_TRIANGLES", historical_amplitudes_deg=None,
                samples=[{k:float(v) for k,v in geometry(a,w).items()} for a in angles],
                checks={p:dict(counts=list(COUNTS[p]),
                               periods_days={k:float(v) for k,v in periods(p).items()},
                               across_anomalies=matched(p,w)) for p in COUNTS})


if __name__ == "__main__":
    print(json.dumps(run(json.loads(Path(sys.argv[1]).read_text())),indent=2,allow_nan=False))
