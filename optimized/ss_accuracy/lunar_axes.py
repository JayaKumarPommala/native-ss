"""SS IV–VI, XII–XIII. Derived phase tests and measurement inversions only."""
import argparse
import json
from fractions import Fraction as Q
from math import atan2, degrees, hypot, isfinite, radians, sin, sqrt
from pathlib import Path

PROFILE = "SS_LUNAR_AXES_V1"
# XII.85–88, yojanas. Use the printed orbits, not the engine's revolution counts.
CIRCUITS = {"moon":324000,"sun":4331500,"apsis":38328484,"node":80572864}
TRAVEL = Q("11858.71693")  # Burgess on XII.81–89, printed precision only
RATES = {k:(-1 if k=="node" else 1)*360*TRAVEL/c for k,c in CIRCUITS.items()}
SYN = RATES["moon"]-RATES["sun"]
ANOM = RATES["moon"]-RATES["apsis"]
EVECTION = 2*SYN-ANOM
MIRROR = 2*SYN+ANOM
NODE_AXIS = 2*(RATES["sun"]-RATES["node"])
# Half of the anomalistic cycle and half of the Sun/shadow symmetry period.
H, K = 180/ANOM, 90/SYN
OFFSETS = (H+K,H-K,-H+K,-H-K)


def number(x):
    if isinstance(x,bool) or not isinstance(x,(str,int,float,Q)):
        raise ValueError("finite number required")
    try:
        val = float(Q(str(x)))
    except (ValueError,OverflowError,ZeroDivisionError) as exc:
        raise ValueError("invalid number") from exc
    if not isfinite(val):
        raise ValueError("finite number required")
    return val


def phases(moon,sun,apsis,node):
    """Arguments in a common frame, using the apogee rather than perigee."""
    L,S,A,N = map(number,(moon,sun,apsis,node))
    D,M = (L-S)%360,(L-A-180)%360
    return {"elongation_deg":D,"anomaly_from_perigee_deg":M,
            "evection_deg":(2*D-M)%360,"mirror_deg":(2*D+M)%360,
            "solar_node_axis_deg":(2*(S-N))%360}


def advance(angles,days):
    """Advance only the four uniform circles. Initial phases must come from the caller."""
    number(days)
    for v in angles.values():
        number(v)
    return {k:float((Q(str(angles[k]))+Q(str(days))*v)%360) for k,v in RATES.items()}


def parallax(signed_zenith_ratio):
    """V.10–12. Signed drkksepa divided by radius, direction from madhyajya."""
    z = number(signed_zenith_ratio)
    if abs(z)>1:
        raise ValueError("signed zenith sine ratio must lie between -1 and 1")
    return {"mean_motion_arcmin":float(60*SYN/15)*z,"rounded_rule_arcmin":49*z}


def gain(rate):
    """Signed response of the four-sample difference to a sinusoid."""
    return -4*sin(radians(float(rate*H)))*sin(radians(float(rate*K)))


def mixed_difference(angles):
    """Remove a linear drift and pure functions of M or 2D, on the uniform clocks.

    Input order is OFFSETS. The caller supplies geocentric elongations in degrees.
    Normalization gives the response to a unit evection wave. Other coupled
    terms can still pass. Within a pair assume less than half a turn of residual.
    """
    if not isinstance(angles,(list,tuple)) or len(angles)!=4:
        raise ValueError("four timed elongations required")
    a,b,c,d = map(number,angles)
    def remove_mean(delta):
        return (delta-float(2*K*SYN)+180)%360-180
    return (remove_mean(a-b)-remove_mean(c-d))/gain(EVECTION)


def _unit(xyz):
    if not isinstance(xyz,(list,tuple)) or len(xyz)!=3:
        raise ValueError("three Cartesian components required")
    v = tuple(map(number,xyz))
    size = hypot(*v)
    if not size or not isfinite(size):
        raise ValueError("nonzero finite direction required")
    return tuple(x/size for x in v)


def _cross(u,v):
    a,b,c = u
    x,y,z = v
    return b*z-c*y,c*x-a*z,a*y-b*x


def _pole(pair):
    if not isinstance(pair,(list,tuple)) or len(pair)!=2:
        raise ValueError("two directions required per body")
    p = _cross(_unit(pair[0]),_unit(pair[1]))
    # Reject numerically parallel or antipodal rays.
    if hypot(*p) < 1e-12:
        raise ValueError("directions do not determine a stable plane")
    return _unit(p)


def inclination(sun,moon):
    """Acute mutual tilt of two observed arcs in the same geocentric frame."""
    p,q = _pole(sun),_pole(moon)
    return degrees(atan2(hypot(*_cross(p,q)),abs(sum(x*y for x,y in zip(p,q)))))


def lunar_contact(half_sum,obscuration,signed_latitude,side):
    """IV.18–23. Invert lunar-eclipse linear obscuration in angular minutes."""
    r,g,y = map(number,(half_sum,obscuration,signed_latitude))
    if side not in ("before","after") or r<=0 or not 0<=g<=r or abs(y)>r-g:
        raise ValueError("inconsistent lunar eclipse geometry")
    x = sqrt((r-g-abs(y))*(r-g+abs(y)))
    return (-x if side=="before" else x),y


def projected_circle(points):
    """VI.14–16. Intersection of perpendicular bisectors in diagram units."""
    if len(points)!=3 or any(len(p)!=2 for p in points):
        raise ValueError("three projected points required")
    (x,y),(a,b),(c,d) = [tuple(map(number,p)) for p in points]
    a,b,c,d = a-x,b-y,c-x,d-y
    det = a*d-b*c
    if abs(det)<=1e-12*hypot(a,b)*hypot(c,d):
        return {"status":"DEGENERATE","radius":None}
    f,h = (a*a+b*b)/2,(c*c+d*d)/2
    u,v = (f*d-b*h)/det,(a*h-f*c)/det
    return {"status":"PROJECTED_ARC","center":[x+u,y+v],"radius":hypot(u,v)}


def run(req):
    if (not isinstance(req,dict) or req.get("mode")!="ss_lunar_axes"
            or req.get("profile")!=PROFILE or set(req)-{"mode","profile","mean_angles_deg",
                    "geocentric_rays","elongations_deg","lunar_projection","elapsed_days","signed_zenith_ratio"}):
        raise ValueError("invalid SS lunar axes request")
    out = {"profile":PROFILE,"status":"CONDITIONAL_GEOMETRY",
           "rates_deg_day":{k:float(v) for k,v in RATES.items()},
           "candidate_periods_days":{k:float(360/v) for k,v in
              (("evection",EVECTION),("mirror",MIRROR),("solar_node_axis",NODE_AXIS))},
           "sample_offsets_days":list(map(float,OFFSETS)),
           "source_evection_amplitude_deg":None,"source_inclination_law":None,
           "scope":"Conditional periods and observation reductions only. No ephemeris correction."}
    if "mean_angles_deg" in req:
        angles = req["mean_angles_deg"]
        if not isinstance(angles,dict) or set(angles)!=set(CIRCUITS):
            raise ValueError("supply common-frame Moon, Sun, apsis and node angles")
        current = advance(angles,req.get("elapsed_days",0))
        out["advanced_angles_deg"] = current
        out["phases"] = phases(**current)
    elif "elapsed_days" in req:
        raise ValueError("initial mean angles required to advance phases")
    if "signed_zenith_ratio" in req:
        out["local_parallax"] = parallax(req["signed_zenith_ratio"])
    if "geocentric_rays" in req:
        rays = req["geocentric_rays"]
        if not isinstance(rays,dict) or set(rays)!={"sun","moon"}:
            raise ValueError("geocentric sun and moon rays required")
        out["observed_mutual_inclination_deg"] = inclination(**rays)
    if "elongations_deg" in req:
        out["mixed_response_deg"] = mixed_difference(req["elongations_deg"])
    if "lunar_projection" in req:
        entries = req["lunar_projection"]
        if not isinstance(entries,list) or len(entries)!=3 or any(
                not isinstance(e,dict) or set(e)!={"half_sum","obscuration","signed_latitude","side"}
                for e in entries):
            raise ValueError("supply three lunar contact records")
        out["projection_arcmin"] = projected_circle([lunar_contact(**e) for e in entries])
    return out


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input",type=Path)
    args = cli.parse_args()
    try:
        print(json.dumps(run(json.loads(args.input.read_text())),indent=2,allow_nan=False))
    except (ValueError,TypeError) as exc:
        cli.error(str(exc))
