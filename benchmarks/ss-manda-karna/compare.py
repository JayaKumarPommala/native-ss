"""SS-only forward runs scored externally with pyswisseph 2.10.3.2."""
import csv
import json
import math
from pathlib import Path
from fractions import Fraction as Q
from statistics import mean
import swisseph as swe

from ss_accuracy import manda_karna as mk, epoch_rules
from ss_accuracy.lunar_reverse import project, centered_tilts

HERE = Path(__file__).resolve().parent
BASE = swe.FLG_MOSEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT | swe.FLG_SPEED


def observe(jd):
    x, flags = swe.calc_ut(jd,swe.MOON,BASE)
    y, flags2 = swe.calc_ut(jd,swe.MOON,BASE | swe.FLG_XYZ)
    if flags & BASE != BASE or flags2 & (BASE|swe.FLG_XYZ) != BASE|swe.FLG_XYZ:
        raise ArithmeticError("Swiss flag mismatch")
    a,b,c,u,v,w = y
    pole = math.degrees(math.atan2(math.hypot(b*w-c*v,c*u-a*w),abs(a*v-b*u)))
    diameter = swe.pheno_ut(jd,swe.MOON,swe.FLG_MOSEPH)[3]*60
    return x[3],pole,diameter,x[1]


def native(jd,profile):
    t = epoch_rules.elapsed_day(Q(jd),"R94_NOMINAL_JD")
    row = mk.state(t,profile)
    return tuple(float(row[k]) for k in ("longitude_deg","latitude_arcmin","manda_deg",
                                           "disk_arcmin","alternative_disk_arcmin","projected_manda_deg"))


def vector(lon,lat):
    l,b = math.radians(lon),math.radians(lat/60)
    return (math.cos(b)*math.cos(l),math.cos(b)*math.sin(l),math.sin(b))


def score(rows,observations,profile):
    lon,beta,manda,disk,alt,projected = zip(*rows)
    speed,pole,diameter,lat = zip(*observations)
    periods = {k:float(v) for k,v in mk.periods(profile).items()}
    def amp(a,k):
        return abs(project(a,periods[k]))
    def speed_equivalent(k):
        return amp(speed,k)*periods[k]/math.tau
    def mae(a,b):
        return mean(abs(x-y) for x,y in zip(a,b,strict=True))
    tilt = list(centered_tilts([vector(x,y) for x,y in zip(lon,beta)]))
    return dict(days=len(lon), manda_deg=amp(manda,"anomaly"),
                projected_anomaly_deg=amp(projected,"anomaly"),
                projected_evection_window_deg=amp(projected,"evection"),
                max_projection_delta_deg=max(abs(a-b) for a,b in zip(manda,projected)),
                swiss_anomaly_deg=speed_equivalent("anomaly"),
                native_evection_window_deg=amp(manda,"evection"),
                swiss_evection_deg=speed_equivalent("evection"),
                native_tilt_window_deg=amp(tilt,"inclination"),
                swiss_tilt_deg=amp(pole,"inclination"),
                disk_anomaly_arcmin=amp(disk,"anomaly"),
                swiss_disk_anomaly_arcmin=amp(diameter,"anomaly"),
                disk_evection_arcmin=amp(disk,"evection"),
                swiss_disk_evection_arcmin=amp(diameter,"evection"),
                disk_mae_arcmin=mae(disk,diameter), alternative_disk_mae_arcmin=mae(alt,diameter),
                latitude_mae_arcmin=mae(beta,[60*x for x in lat]),
                disk_limits_arcmin=[min(disk),max(disk)],
                swiss_disk_limits_arcmin=[min(diameter),max(diameter)])


def main():
    req = json.loads((HERE.parents[1]/"examples/ss_manda_karna.json").read_text())
    report = dict(source=mk.run(req),backend="Swiss Ephemeris "+swe.version+" / Moshier",
                  position_flags=BASE,windows={})
    with (HERE/"daily.csv").open("w",newline="") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(["jd_ut","shukla_lon_deg","shukla_lat_arcmin","shukla_manda_deg",
                         "shukla_disk_arcmin","fixed_sine_disk_arcmin","projected_manda_deg","repository_disk_arcmin"])
        for year in (1500,1800,2011):
            start,end = (swe.julday(y,1,1,0) for y in (year,year+20))
            days = [start+j for j in range(int(end-start))]
            models = {p:[native(jd,p) for jd in days] for p in mk.COUNTS}
            observations = [observe(jd) for jd in days]
            report["windows"][year] = {p:score(x,observations,p) for p,x in models.items()}
            if year == 2011:
                for jd,x,y in zip(days,models["SHUKLA_1957"],models["REPOSITORY"]):
                    writer.writerow([jd,*(format(v,".12g") for v in (*x,y[3]))])
    (HERE/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
