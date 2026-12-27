"""Optional independent SVD check of every resampled case. Requires NumPy."""
import csv
from fractions import Fraction as Q
import json
from pathlib import Path

import numpy as np

from ss_accuracy import epoch_rules as ep

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


def verify():
    requests = read("refits.csv")
    errors,conditions = [],[]
    for year in sorted({r["year"] for r in requests}):
        records = read(f"resampled-{year}.csv")
        dates = [Q(r["jd_ut_fraction"]) for r in records]
        time = np.array([float((x-dates[0])/(dates[-1]-dates[0])) for x in dates])
        def longitude(name):
            return np.array([float(ep.phase_from_creation(name,ep.KALI_DAYS+
                             ep.elapsed_day(x,"R94_NOMINAL_JD"))) for x in dates])
        l,s,a,n = (longitude(k) for k in ("MOON","SUN","MOON_APOGEE","MOON_NODE"))
        d = np.array([int(r["D_deg"]) for r in records])
        if np.max(abs((l-s-d+180)%360-180)) > 1e-10:
            raise ArithmeticError("date does not match SS phase")
        m,t = l-a-180,2*(s-n)
        for case in requests:
            if case["year"]!=year:
                continue
            source = case["source"]
            selected = {"quarters":d%36==18,"syzygies":d%36==0,"four":d%18==0}[case["phases"]]
            if case["channel"]=="evection":
                y = (np.array([float(r[source+"_lon"]) for r in records])-l+180)%360-180
                terms = [m,2*d+m,2*d-m]
            else:
                y = np.array([float(r[source+"_pole"]) for r in records])
                terms = [2*(l-n),2*d-t,t]
            if case["model"]=="basic":
                terms.pop(1)
            design = np.column_stack([np.ones(len(d)),time]+[
                fn(np.deg2rad(z)) for z in terms for fn in (np.cos,np.sin)])[selected]
            x,_,rank,singular = np.linalg.lstsq(design,y[selected],rcond=None)
            if (design.shape[0]!=int(case["refit_samples"]) or rank!=design.shape[1] or
                    rank-np.linalg.matrix_rank(design[:,:-2])!=2):
                raise ArithmeticError(f"sample count or rank mismatch in {case}")
            errors.append(abs(np.hypot(*x[-2:])-float(case["amplitude_deg"])))
            conditions.append(singular[0]/singular[-1])
    if len(errors)!=54 or not np.all(np.array(errors)<1e-10):
        raise ArithmeticError("independent fit mismatch")
    return dict(checked=len(errors),max_disagreement_deg=float(max(errors)),
                max_condition_number=float(max(conditions)))


if __name__ == "__main__":
    print(json.dumps(verify(),indent=2))
