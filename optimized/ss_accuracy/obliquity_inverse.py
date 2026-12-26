"""SS-only observational inverse of parama-apakrama-jyā and ayana phase.

New algebraic inversion of II.28, II.32–33, II.58, II.60–63 and III.8–20.
Uses only declared SS table witnesses and III.9–10's native libration.
No external astronomical models, fit to comparators or changes to source rules.
"""
from fractions import Fraction as Q
from math import isqrt
import argparse
import json
import logging
from pathlib import Path
from . import exact as e, ss_only as s

LOG = logging.getLogger(__name__)
PROFILE = "SS_OBLIQUITY_INVERSE_V1"
R = Q(e.RADIUS)
STEP = Q(15, 4)
PERIOD = Q(e.CIVIL, 600)
SCALE = 10**40
BODIES = ("MOON", "MERCURY", "VENUS", "MARS", "JUPITER", "SATURN")


def jy(a, w):
    return s.jy(a, w)


def arc(j, w):
    return s.arc(j, w)


def bounds(v, error=0):
    v, error = e.q(v), e.q(error)
    if error < 0:
        raise ValueError("uncertainty cannot be negative")
    return v-error, v+error


def angle_bounds(v, error=0):
    lo, hi = bounds(v, error)
    if lo <= -90 or hi >= 90:
        raise ValueError("signed angle and bounds must be inside (-90,90)")
    return lo, hi


def sqrt_interval(x):
    """Outward 40-decimal rational enclosure of the positive square root."""
    if x < 0:
        raise ValueError("negative radicand")
    n = isqrt(x.numerator*SCALE*SCALE//x.denominator)
    lo = Q(n, SCALE)
    return lo, lo if lo*lo == x else Q(n+1, SCALE)


def shadow_z(shadow, height, w, shadow_error=0, height_error=0):
    """SS III.8,13–18, signed shadow; bound numerical square-root rounding."""
    slo, shi = bounds(shadow, shadow_error)
    hlo, hhi = bounds(height, height_error)
    if hlo <= 0:
        raise ValueError("gnomon height and its lower bound must be positive")
    ratios = [x/y for x in (slo, shi) for y in (hlo, hhi)]
    result = []
    for r in (min(ratios), max(ratios)):
        a,b = sqrt_interval(1+r*r)
        result.extend((arc(max(-R,min(R,R*r/a)),w), arc(max(-R,min(R,R*r/b)),w)))
    return min(result),max(result)


def ratio_arc(r, w):
    """Invert J(delta)/K(delta) using the same piecewise-linear jyā table."""
    if r == 0:
        return Q(0)
    sg = 1 if r > 0 else -1
    r = abs(r)
    a = Q(0)
    f = -r*R
    for k in range(1,25):
        b = k*STEP
        g = jy(b,w)-r*jy(90-b,w)
        if g >= 0:
            return sg*(a-f*(b-a)/(g-f))
        a,f = b,g
    raise ArithmeticError("native ratio inversion failed")


def daylight_delta(day_prana, equinox_shadow_ratio, w, day_error=0, ratio_error=0):
    """II.60–63: day=10800+120*c; J(c)=R*(sE/g)*J(delta)/K(delta)."""
    dl,dh = bounds(day_prana, day_error)
    ql,qh = bounds(equinox_shadow_ratio,ratio_error)
    if not 0 < dl <= dh < 21600:
        raise ValueError("ordinary horizon intersections only; no polar daylight")
    if ql <= 0 <= qh:
        raise ValueError("equatorial or sign-ambiguous equinox shadow: day length cannot identify declination")
    ratios = [jy((d-10800)/120,w)/(R*q) for d in (dl,dh) for q in (ql,qh)]
    return ratio_arc(min(ratios),w),ratio_arc(max(ratios),w)


def normalize(row,w):
    """Independent observations reduced to the declination jyā interval."""
    common = {"id","kind","body","elapsed_days","longitude_deg","longitude_error_deg"}
    fields = {
        "DECLINATION":{"declination_deg","declination_error_deg"},
        "NOON_SHADOW":{"latitude_deg","latitude_error_deg","signed_shadow","shadow_error",
                       "height","height_error","shadow_angle_model_error_deg"},
        "DAY_LENGTH":{"day_prana","day_error_prana","equinox_shadow_ratio","ratio_error"},
        "GRAHA_DECLINATION":{"declination_deg","declination_error_deg","viksepa_deg","viksepa_error_deg"},
    }
    if not isinstance(row,dict) or row.get("kind") not in fields:
        raise ValueError("explicit observation kind required")
    kind = row["kind"]
    if set(row)-common-fields[kind] or not {"id","body","elapsed_days","longitude_deg"}<=row.keys():
        raise ValueError("invalid observation fields")
    if not isinstance(row["id"],str) or not row["id"].strip():
        raise ValueError("explicit observation ID required")
    if kind == "GRAHA_DECLINATION":
        if row["body"] not in BODIES:
            raise ValueError("graha declination requires a non-solar source body")
        a,b=angle_bounds(row["declination_deg"],row.get("declination_error_deg",0))
        c,d=angle_bounds(row["viksepa_deg"],row.get("viksepa_error_deg",0))
        lo,hi=a-d,b-c
    else:
        if row["body"]!="SUN":
            raise ValueError("only solar shadow/daylight/direct declination in this mode")
        if kind=="DECLINATION":
            lo,hi=angle_bounds(row["declination_deg"],row.get("declination_error_deg",0))
        elif kind=="NOON_SHADOW":
            a,b=angle_bounds(row["latitude_deg"],row.get("latitude_error_deg",0))
            c,d=shadow_z(row["signed_shadow"],row["height"],w,row.get("shadow_error",0),row.get("height_error",0))
            er=e.q(row.get("shadow_angle_model_error_deg",0))
            if er<0:raise ValueError("negative shadow model uncertainty")
            lo,hi=a-d-er,b-c+er
        else:
            lo,hi=daylight_delta(row["day_prana"],row["equinox_shadow_ratio"],w,
                                  row.get("day_error_prana",0),row.get("ratio_error",0))
    if not -90 < lo <= hi < 90:
        raise ValueError("reduced declination exceeds native principal arc")
    dt=e.q(row["elapsed_days"])
    lon=e.q(row["longitude_deg"])%360
    err=e.q(row.get("longitude_error_deg",0))
    if not 0 <= err < 90:
        raise ValueError("longitude uncertainty must be in [0,90) degrees")
    return {"id":row["id"],"body":row["body"],"kind":kind,"elapsed_days":dt,
            "longitude_deg":lon,"longitude_error_deg":err,"declination_bounds":(lo,hi),
            "jya_bounds":(jy(lo,w),jy(hi,w)),"shift":(360*dt/PERIOD)%360}


def ayana(t, row, sign):
    a=(t+row["shift"])%360
    return sign*Q(3,10)*(90-abs((a+90)%360-180))


def envelope(t,row,sign,w):
    lam=row["longitude_deg"]+ayana(t,row,sign)
    lo,hi=lam-row["longitude_error_deg"],lam+row["longitude_error_deg"]
    values=[jy(lo,w),jy(hi,w)]
    for a,v in ((Q(90),R),(Q(270),-R)):
        if -((a-lo)//360) <= (hi-a)//360:
            values.append(v)
    return min(values),max(values)


def cell_knots(rows,sign,w):
    """All phase turns, jyā segment crossings and envelope endpoint crossings."""
    knots={Q(0),Q(360)}
    for r in rows:
        turns=sorted({Q(0),Q(360),*((Q(t)-r["shift"])%360 for t in (90,270))})
        knots.update(turns)
        # Within each native ayana turn interval every corrected longitude is affine.
        for l,h in zip(turns,turns[1:]):
            aa,bb=ayana(l,r,sign),ayana(h,r,sign)
            if aa==bb:continue
            for base in (r["longitude_deg"]-r["longitude_error_deg"],r["longitude_deg"]+r["longitude_error_deg"]):
                u,v=sorted((base+aa,base+bb))
                for k in range(int(u//STEP)+1,int(v//STEP)+1):
                    t=l+(k*STEP-base-aa)*(h-l)/(bb-aa)
                    if l<t<h:knots.add(t)
    first=sorted(knots)
    # For longitude uncertainty the lower/upper endpoint functions can switch
    # at their equality, in addition to extremum entry/exit at the knots.
    for l,h in zip(first,first[1:]):
        for r in rows:
            err=r["longitude_error_deg"]
            if err==0:continue
            def difference(t):
                a=r["longitude_deg"]+ayana(t,r,sign)
                return jy(a-err,w)-jy(a+err,w)
            a,b=difference(l),difference(h)
            if a*b<0:knots.add(l-a*(h-l)/(b-a))
    return sorted(knots)


def clip(poly,a,b,c):
    """Intersect a closed rational polygon with a*P+b*U <= c."""
    if not poly:return []
    out=[]
    for x,y in zip(poly,poly[1:]+poly[:1]):
        fx=a*x[0]+b*x[1]-c
        fy=a*y[0]+b*y[1]-c
        if fx<=0 and x not in out:out.append(x)
        if (fx<0<fy) or (fy<0<fx):
            t=fx/(fx-fy)
            z=(x[0]+t*(y[0]-x[0]),x[1]+t*(y[1]-x[1]))
            if z not in out:out.append(z)
    return out


def affine(x,y,l,h):
    m=(y-x)/(h-l) if h!=l else Q(0)
    return x-m*l,m


def interval(lo,hi):
    return {"exact":[str(lo),str(hi)],"approx":[float(lo),float(hi)]}


def solve(rows,sign,w,phase=None):
    """Enumerate every feasible native table cell; do not select a best fit."""
    if type(sign) is not int or sign not in (-1,1):raise ValueError("ayana_sign must be -1 or +1")
    if phase is None:
        knots=cell_knots(rows,sign,w)
        cells=list(zip(knots,knots[1:]))
    else:
        phase=e.q(phase)%360
        cells=[(phase,phase)]
    feasible=[]
    origin_allowed=all(r["jya_bounds"][0]<=0<=r["jya_bounds"][1] for r in rows)
    rejected={}
    # Unknowns: P=max declination jyā; U=P*reference phase (degrees).
    for l,h in cells:
        poly=[(Q(0),Q(0)),(R,R*l),(R,R*h)]
        if l==h:poly=poly[:2]
        for r in rows:
            x0,y0=envelope(l,r,sign,w)
            x1,y1=envelope(h,r,sign,w)
            a,b=affine(x0,x1,l,h)
            c,d=affine(y0,y1,l,h)
            jlo,jhi=r["jya_bounds"]
            poly=clip(poly,a,b,R*jhi)
            poly=clip(poly,-c,-d,-R*jlo)
            if not any(p>0 for p,u in poly):
                rejected[r["id"]]=rejected.get(r["id"],0)+1
                break
        else:
            positive=[(p,u) for p,u in poly if p>0]
            if not positive:continue
            plo,phi=min(p for p,u in poly),max(p for p,u in poly)
            tlo,thi=min(u/p for p,u in positive),max(u/p for p,u in positive)
            feasible.append({"phase_argument_deg":interval(tlo,thi),
                             "maximum_jya":interval(plo,phi),
                             "obliquity_deg":interval(arc(plo,w),arc(phi,w)),
                             "native_day_modulo_cycle":interval(tlo*PERIOD/360,thi*PERIOD/360),
                             "vertices_P_U_exact":[[str(p),str(u)] for p,u in poly]})
    # 360 is identical to 0 on the phase clock; retain unwrapped cells for audit.
    status="FEASIBLE_INTERVALS" if feasible else "ZERO_ONLY" if origin_allowed else "INCONSISTENT"
    if origin_allowed and feasible:status="UNDERDETERMINED_INCLUDES_ZERO"
    if feasible and status=="FEASIBLE_INTERVALS":
        ranges=[tuple(map(Q,f["phase_argument_deg"]["exact"])) for f in feasible]
        ps=[tuple(map(Q,f["maximum_jya"]["exact"])) for f in feasible]
        tpoints={t%360 for l,h in ranges for t in (l,h)}
        ppoints={p for l,h in ps for p in (l,h)}
        if all(l==h for l,h in ranges) and len(tpoints)==1 and len(ppoints)==1:
            status="UNIQUE_NATIVE_GEOMETRY"
    LOG.info("SS_OBLIQUITY_INVERSE sign=%s cells=%s feasible=%s status=%s",sign,len(cells),len(feasible),status)
    if not feasible:LOG.warning("SS_OBLIQUITY_CONFLICT rejected_cells_by_first_conflicting_observation=%s",rejected)
    return {"status":status,"ayana_sign":sign,"phase_cells_checked":len(cells),"feasible_cells":feasible,
            "first_rejecting_observation_counts":rejected,"zero_tilt_degeneracy":origin_allowed,
            "cycle_days_exact":str(PERIOD),"cycle_native_solar_years":7200,
            "absolute_epoch_identified":False}


def run(req):
    allowed={"mode","profile","witness","evidence_kind","provenance","independent_inputs",
             "constant_obliquity_campaign","ayana_sign","reference_native_day","phase_argument_deg","observations"}
    if not isinstance(req,dict) or set(req)-allowed or req.get("mode")!="ss_obliquity_inverse" or req.get("profile")!=PROFILE:
        raise ValueError("invalid SS-only obliquity inverse request")
    if req.get("evidence_kind") not in ("SYNTHETIC","CALLER_REPORTED") or not isinstance(req.get("provenance"),str) or not req["provenance"].strip():
        raise ValueError("explicit observation provenance required")
    if req.get("independent_inputs") is not True or req.get("constant_obliquity_campaign") is not True:
        raise ValueError("independent inputs and common obliquity campaign must be asserted")
    w=req.get("witness","GRETIL_NUMBER_WORDS")
    s.wkey(w)
    if "reference_native_day" in req and "phase_argument_deg" in req:raise ValueError("choose one phase origin")
    phase=(360*e.q(req["reference_native_day"])/PERIOD)%360 if "reference_native_day" in req else req.get("phase_argument_deg")
    obs=req.get("observations")
    if not isinstance(obs,list) or not 1<=len(obs)<=64:raise ValueError("1–64 observations required")
    rows=[normalize(r,w) for r in obs]
    if len({r["id"] for r in rows})!=len(rows):raise ValueError("duplicate observation ID")
    out=solve(rows,req.get("ayana_sign"),w,phase)
    return {"profile":PROFILE,"witness":w,"evidence_kind":req["evidence_kind"],"provenance":req["provenance"],
            "authenticated":False,"native_constants_changed":False,"native_fixed_paramakranti_jya":1397,
            "physical_time_law":None,"observations":[{"id":r["id"],"kind":r["kind"],"body":r["body"],
             "elapsed_days_exact":str(r["elapsed_days"]),"declination_deg":interval(*r["declination_bounds"]),
             "declination_jya":interval(*r["jya_bounds"])} for r in rows],
            **out,"qualification":"New inverse algebra of native jyā and ayana rules. Bounds conditional on caller measurement/model errors, independence, and a common campaign tilt. Graha viksepa addition is SS II.58's approximation. No observational certification or secular tilt law."}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    logging.basicConfig(level=logging.INFO)
    out=json.dumps(run(json.loads(args.input.read_text())),ensure_ascii=False,indent=2,allow_nan=False)
    if args.output:args.output.write_text(out+"\n",encoding="utf-8")
    else:print(out)


if __name__=="__main__":main()
