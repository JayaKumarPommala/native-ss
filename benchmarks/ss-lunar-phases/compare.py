"""Use identical SS-selected times for SS and the external Swiss control."""
import csv
from fractions import Fraction as Q
import json
from pathlib import Path
import swisseph as swe

from ss_accuracy import lunar_phases as ph, manda_karna as mk

HERE = Path(__file__).resolve().parent
FLAGS = swe.FLG_MOSEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT
STEP = Q(1,8)


def native(jd):
    x = mk.state(jd-ph.AXIS,"REPOSITORY")
    return float(x["longitude_deg"]),float(x["latitude_arcmin"]/60)


def swiss(jd):
    x,flags = swe.calc_ut(float(jd),swe.MOON,FLAGS)
    if flags & FLAGS != FLAGS:
        raise ArithmeticError("Swiss flag mismatch")
    return x[0],x[1]


def observation(fn,jd):
    a,b,c = [fn(jd+h) for h in (-STEP,0,STEP)]
    return b[0],ph.pole(a,b,c)


def analyze(rows):
    out = {}
    for label,phases in (("quarters",(90,270)),("syzygies",(0,180)),
                         ("four",range(0,360,90)),("eight",range(0,360,45))):
        subset = [(jd,lon,tilt) for jd,d,lon,tilt in rows if d in phases]
        hist = [0]*8
        for jd,_,_ in subset:
            hist[int(ph.angles(jd)[3]//45)%8] += 1
        out[label] = dict(solar_node_bins=hist, basic=ph.estimate(subset,sidebands=False),
                          expanded=ph.estimate(subset))
    return out


def main():
    with (HERE/"evidence.csv").open() as f:
        checks = list(csv.DictReader(f))
    if not checks or any(r["eligible"] != "no" for r in checks):
        raise ValueError("review newly eligible observations before regenerating")
    report = dict(evidence_checks=len(checks),eligible_observations=0,
                  backend=swe.version+" Moshier",flags=FLAGS,half_disk=ph.half_disk(),
                  historical_amplitudes_deg=None,windows={})
    with (HERE/"centers.csv").open("w",newline="") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(["year_start","nominal_jd_fraction","D_deg","T_deg","ss_lon","ss_pole",
                         "swiss_lon","swiss_pole"])
        for y in (1500,1800,2011):
            grid = list(ph.schedule(swe.julday(y,1,1,0),swe.julday(y+20,1,1,0)))
            data = [(jd,d,*observation(native,jd)) for jd,d in grid]
            ss_result = analyze(data)
            control = [(jd,d,*observation(swiss,jd)) for jd,d in grid]
            report["windows"][y] = dict(ss=ss_result,swiss=analyze(control))
            for (jd,d,l,p),(_,_,u,v) in zip(data,control,strict=True):
                writer.writerow([y,str(jd),d,ph.angles(jd)[3],l,p,u,v])
    (HERE/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
