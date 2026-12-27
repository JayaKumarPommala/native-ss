"""Recompute SS first. Swiss is an external comparison on the same SS clock."""
import argparse
import csv
from fractions import Fraction as Q
import json
import logging
import math
from pathlib import Path
from tempfile import TemporaryDirectory

import compare as old
from ss_accuracy import lunar_resampling as rs, manda_karna as mk

HERE = Path(__file__).resolve().parent
LOG = logging.getLogger("ss_accuracy.resample")


def velocity_pole(swe,jd,flags):
    required = flags | swe.FLG_XYZ | swe.FLG_SPEED
    xyz,actual = swe.calc_ut(float(jd),swe.MOON,required)
    if actual<0 or actual & required != required:
        raise ArithmeticError("Swiss velocity flags missing")
    x,y,z,u,v,w = xyz
    return math.degrees(math.atan2(math.hypot(y*w-z*v,z*u-x*w),abs(x*v-y*u)))


def amplitudes(rows):
    fit,diagnostics = rs.estimate_family(rows,"four","expanded")
    if any(d["status"]!="OK" for d in diagnostics.values()):
        raise ArithmeticError("incomplete combined grid")
    return {key:fit[key]["amplitude_deg"] for key in diagnostics}


def verify_original(rows,archive,year,source):
    selected = {jd:(lon,pole) for jd,d,lon,pole in rows if d%90==0}
    if set(selected)!=set(archive[year]):
        raise ValueError("missing original center")
    for jd,(lon,pole) in selected.items():
        original = archive[year][jd]
        if max(abs(lon-float(original[source+"_lon"])),abs(pole-float(original[source+"_pole"])))>1e-9:
            raise ArithmeticError(f"original {source} direction mismatch at {jd}")


def generate(out,ss_only):
    with (HERE/"diagnostics.csv").open() as f:
        requests = list(csv.DictReader(f))
    archive = {y:{} for y in rs.YEARS}
    if not ss_only:
        with (HERE/"centers.csv").open() as f:
            for row in csv.DictReader(f):
                if int(row["D_deg"])%90==0:
                    archive[int(row["year_start"])][Q(row["nominal_jd_fraction"])] = row
    report = dict(intrinsic={w:rs.intrinsic(w) for w in mk.ss.WITNESSES},
                  historical_amplitudes_deg=None,windows={})
    grids,ss_rows,ledger = {},{},[]
    for y in rs.YEARS:
        grid = grids[y] = list(rs.grid(y))
        rows = ss_rows[y] = old.collect(grid,old.native,y,"ss")
        if not ss_only:
            verify_original(rows,archive,y,"ss")
        ledger.extend(rs.recheck(rows,requests,y,"ss"))
        report["windows"][y] = dict(centers=len(rows),original=sum(d%90==0 for _,d in grid),ss=amplitudes(rows))
    if len(ledger)!=27:
        raise ArithmeticError("expected 27 SS cases")
    if ss_only:
        print(json.dumps(dict(ss_refits=len(ledger),fits=ledger,**report),indent=2,allow_nan=False))
        return
    import swisseph as swe
    flags = swe.FLG_MOSEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT
    report.update(backend=swe.version+" Moshier",direction_flags=flags,
                  velocity_flags=flags | swe.FLG_XYZ | swe.FLG_SPEED)
    for y in rs.YEARS:
        control = old.collect(grids[y],old.swiss_reader(swe,flags),y,"swiss")
        verify_original(control,archive,y,"swiss")
        ledger.extend(rs.recheck(control,requests,y,"swiss"))
        velocity = [(jd,d,l,velocity_pole(swe,jd,flags)) for jd,d,l,_ in control]
        cardinal = [row for row in velocity if row[1]%90==0]
        original = [row for row in control if row[1]%90==0]
        def tilt(rows):
            return rs.estimate_family(rows,"four","expanded")[0]["inclination"]["amplitude_deg"]
        report["windows"][y].update(swiss=amplitudes(control),
            velocity_pole_deg=tilt(velocity),original_velocity_pole_deg=tilt(cardinal),
            original_direction_pole_deg=tilt(original))
        with (out/f"resampled-{y}.csv").open("w",newline="") as f:
            writer = csv.writer(f,lineterminator="\n")
            writer.writerow(["jd_ut_fraction","D_deg","ss_lon","ss_pole","swiss_lon","swiss_pole","swiss_velocity_pole"])
            for (jd,d,l,p),(_,_,u,v),(_,_,_,h) in zip(ss_rows[y],control,velocity,strict=True):
                writer.writerow([str(jd),d,l,p,u,v,h])
    if len(ledger)!=54:
        raise ArithmeticError("expected 54 resampled cases")
    with (out/"refits.csv").open("w",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=list(ledger[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(ledger)
    report["refits"] = len(ledger)
    (out/"resampling.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ss-only",action="store_true",help="print native results without importing Swiss")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO,format="%(levelname)s %(name)s %(message)s")
    with TemporaryDirectory(dir=HERE) as tmp:
        stage = Path(tmp)
        generate(stage,args.ss_only)
        for path in stage.iterdir():
            path.replace(HERE/path.name)
