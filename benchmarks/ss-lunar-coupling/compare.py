"""Compute SS first. Use Swiss only for the same-date, same-projection control."""
import argparse
import csv
from fractions import Fraction as Q
import json
import logging
from pathlib import Path
from tempfile import TemporaryDirectory

from ss_accuracy import lunar_coupling as c, lunar_resampling as rs, lunar_phases as ph

HERE = Path(__file__).resolve().parent
STEP = Q(1,8)
LOG = logging.getLogger("ss_accuracy.lunar_coupling")


def sample(fn,jd):
    a,b,d = [fn(jd+h) for h in (-STEP,0,STEP)]
    def restore(row):
        return c.inverse(*c.components(*row),row[2])[:2]
    return (jd,*b,ph.pole(restore(a),restore(b),restore(d)))


def window(year,fn,source):
    rows = []
    for jd,d in rs.grid(year):
        try:
            rows.append(sample(fn,jd))
        except Exception:
            LOG.exception("SS_COUPLING_FAILED year=%d source=%s jd=%s D=%d",year,source,jd,d)
            raise
    result = c.measure(rows)
    LOG.info("SS_COUPLING year=%d source=%s n=%d projected=%s angular_deg=%s",
             year,source,len(rows),result["projected"],result["angular_deg"])
    return result,rows


def swiss_reader(swe,flags):
    def read(jd):
        moon,ms = swe.calc_ut(float(jd),swe.MOON,flags)
        sun,ss = swe.calc_ut(float(jd),swe.SUN,flags)
        if any(x<0 or x & flags != flags for x in (ms,ss)):
            raise ArithmeticError("Swiss flag mismatch")
        return moon[0],moon[1],sun[0],moon[2]
    return read


def run(stage,ss_only):
    report = dict(phase_averages={w:c.derive(witness=w) for w in c.ss.WITNESSES},
                  historical_amplitudes_deg=None,windows={})
    native = {}
    for year in rs.YEARS:
        result,native[year] = window(year,c.native,"ss")
        report["windows"][year] = dict(ss=result)
    if ss_only:
        print(json.dumps(report,indent=2,allow_nan=False))
        return

    import swisseph as swe
    flags = swe.FLG_MOSEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT
    report.update(backend=swe.version+" Moshier",flags=flags)
    prior = json.loads((HERE.parent/"ss-lunar-phases/resampling.json").read_text())
    for year in rs.YEARS:
        result,swiss = window(year,swiss_reader(swe,flags),"swiss")
        report["windows"][year]["swiss"] = result
        for source,values in report["windows"][year].items():
            for channel,value in values["angular_deg"].items():
                prev = prior["windows"][str(year)][source][channel]
                if abs(value-prev)>1e-10:
                    raise ArithmeticError(f"angular result changed {year} {source} {channel}")
        # Reuse lunar longitude and pole already in the resampling archive.
        with (stage/f"geometry-{year}.csv").open("w",newline="") as f:
            writer = csv.writer(f,lineterminator="\n")
            writer.writerow(["jd_ut_fraction","ss_lat_deg","ss_sun_deg","ss_karna_over_R",
                             "swiss_lat_deg","swiss_sun_deg","swiss_au"])
            for a,b in zip(native[year],swiss,strict=True):
                if a[0]!=b[0]:
                    raise ArithmeticError("date mismatch")
                writer.writerow([a[0],*a[2:5],*b[2:5]])
    (stage/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ss-only",action="store_true")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO,format="%(levelname)s %(name)s %(message)s")
    with TemporaryDirectory(dir=HERE) as temp:
        stage = Path(temp)
        run(stage,args.ss_only)
        for path in stage.iterdir():
            path.replace(HERE/path.name)
