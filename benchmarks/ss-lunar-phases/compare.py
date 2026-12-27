"""Use identical SS-selected times for SS and the external Swiss control."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import json
import logging
from pathlib import Path
from tempfile import TemporaryDirectory

from ss_accuracy import lunar_phases as ph, manda_karna as mk

HERE = Path(__file__).resolve().parent
LOG = logging.getLogger("ss_accuracy.phase_comparison")
STEP = Q(1,8)
OUTPUTS = ("centers.csv","diagnostics.csv","summary.json")


def native(jd):
    x = mk.state(jd-ph.AXIS,"REPOSITORY")
    return float(x["longitude_deg"]),float(x["latitude_arcmin"]/60)


def swiss_reader(swe,flags):
    def swiss(jd):
        x,actual = swe.calc_ut(float(jd),swe.MOON,flags)
        if actual < 0 or actual & flags != flags:
            raise ArithmeticError(f"Swiss flag mismatch requested={flags} returned={actual}")
        return x[0],x[1]
    return swiss


def observation(fn,jd):
    a,b,c = [fn(jd+h) for h in (-STEP,0,STEP)]
    return b[0],ph.pole(a,b,c)


def analyze(rows,year,source,decisions):
    out = {}
    for label,phases in (("quarters",(90,270)),("syzygies",(0,180)),
                         ("four",range(0,360,90)),("eight",range(0,360,45))):
        subset = [(jd,lon,tilt) for jd,d,lon,tilt in rows if d in phases]
        hist = [0]*8
        for jd,_,_ in subset:
            hist[int(ph.angles(jd)[3]//45)%8] += 1
        out[label] = dict(solar_node_bins=hist)
        for model in ("basic","expanded"):
            context = dict(year=year,source=source,phases=label,model=model)
            LOG.info("SS_LUNAR_GRID year=%s source=%s phases=%s model=%s min_bin=%d",
                     year,source,label,model,min(hist))
            details = {}
            result = ph.estimate(subset,sidebands=model=="expanded",diagnostics=details)
            out[label][model] = result
            for channel,info in details.items():
                decisions.append(dict(**context,channel=channel,**info))
                if label == "eight" and result[channel] is None:
                    raise ArithmeticError(f"missing eight-phase {channel} in {context}")
    return out


def collect(grid,fn,year,source):
    rows = []
    for i,(jd,d) in enumerate(grid):
        try:
            rows.append((jd,d,*observation(fn,jd)))
        except Exception:
            LOG.exception("SS_LUNAR_SAMPLE_FAILED year=%d source=%s index=%d jd=%s phase=%d",
                          year,source,i,jd,d)
            raise
    return rows


def generate(folder,stage,swe):
    with (folder/"evidence.csv").open() as f:
        checks = list(csv.DictReader(f))
    if not checks or any(r["eligible"] != "no" for r in checks):
        raise ValueError("review newly eligible observations before regenerating")
    LOG.info("SS_LUNAR_EVIDENCE checks=%d eligible=0 historical=UNAVAILABLE",len(checks))
    flags = swe.FLG_MOSEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT
    swiss = swiss_reader(swe,flags)
    report = dict(evidence_checks=len(checks),eligible_observations=0,
                  backend=swe.version+" Moshier",flags=flags,half_disk=ph.half_disk(),
                  historical_amplitudes_deg=None,windows={})
    decisions = []
    with (stage/"centers.csv").open("w",newline="") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(["year_start","nominal_jd_fraction","D_deg","T_deg","ss_lon","ss_pole",
                         "swiss_lon","swiss_pole"])
        for y in (1500,1800,2011):
            grid = list(ph.schedule(swe.julday(y,1,1,0),swe.julday(y+20,1,1,0)))
            LOG.info("SS_LUNAR_WINDOW year=%d centers=%d",y,len(grid))
            data = collect(grid,native,y,"ss")
            ss_result = analyze(data,y,"ss",decisions)
            control = collect(grid,swiss,y,"swiss")
            report["windows"][y] = dict(ss=ss_result,swiss=analyze(control,y,"swiss",decisions))
            for (jd,d,l,p),(_,_,u,v) in zip(data,control,strict=True):
                writer.writerow([y,str(jd),d,ph.angles(jd)[3],l,p,u,v])
    with (stage/"diagnostics.csv").open("w",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=list(decisions[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(decisions)
    (stage/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    return Counter(d["status"] for d in decisions)


def benchmark(folder,swe):
    # Do not truncate the published archive if a window or the backend fails.
    with TemporaryDirectory(dir=folder) as temp:
        stage = Path(temp)
        counts = generate(folder,stage,swe)
        for name in OUTPUTS:
            (stage/name).replace(folder/name)
    LOG.info("SS_LUNAR_COMPLETE decisions=%d counts=%s",sum(counts.values()),dict(counts))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log-level",choices=("ERROR","WARNING","INFO","DEBUG"),default="INFO")
    parser.add_argument("--log-file",type=Path,help="Append to this file instead of stderr")
    args = parser.parse_args()
    if args.log_file and args.log_file.resolve() in {HERE/f for f in (*OUTPUTS,"compare.py","evidence.csv")}:
        parser.error("log file would overwrite a benchmark artifact")
    logging.basicConfig(level=args.log_level,filename=args.log_file,
                        format="%(asctime)s %(levelname)s %(name)s %(message)s")
    try:
        import swisseph as swe
        benchmark(HERE,swe)
    except Exception:
        LOG.exception("SS_LUNAR_BENCHMARK_FAILED")
        raise


if __name__ == "__main__":
    main()
