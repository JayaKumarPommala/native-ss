"""Comparative Siddhantic historical-tilt research. No changes to SS engine.

Only two independent *reported* result families support a conditional secant.
The physical law is not identified; no Swiss or modern constant enters it.
"""
from fractions import Fraction as Q
import argparse
import json
import logging
import math
from pathlib import Path
from ss_accuracy import exact, obliquity_history, geometry_rules, planet_rules

LOG = logging.getLogger("siddhantic_obliquity")
ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research/siddhantic-obliquity/EVIDENCE.json"
ANCHORS = ("SAMARKAND", "JAGANNATHA")
PROFILE = "SIDDHANTIC_HISTORICAL_OBLIQUITY_V1"


def load_records():
    data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
    records = {row["id"]: row for row in data["records"]}
    if len(records) != len(data["records"]):
        raise ValueError("duplicate evidence ID")
    return data, records


def arcsec(dms):
    d, m, s = dms
    if any(type(x) is not int for x in dms) or not 0 <= d < 90 or not 0 <= m < 60 or not 0 <= s < 60:
        raise ValueError("invalid DMS")
    return Q(3600*d + 60*m + s)


def anchor_pair(records):
    a, b = (records[k] for k in ANCHORS)
    if (a["classification"] != "TRANSMITTED_OBSERVATIONAL_RESULT"
            or b["classification"] != "CORROBORATED_REPORTED_OBSERVATION"
            or a["family"] == b["family"]
            or a["nominal_year"] >= b["nominal_year"]):
        raise ValueError("inadmissible paired reported results")
    return a, b


def line(y, y0, y1, v0, v1):
    if y0 >= y1:
        raise ValueError("non-increasing nominal year")
    return v0 + (v1-v0)*Q(y-y0, y1-y0)


def historical_estimate(year, records=None, *, allow_extrapolation=False):
    """Year-label secant, not a time-scale model or a physical tilt law."""
    if type(year) is not int:
        raise ValueError("integer nominal astronomical year required")
    if type(allow_extrapolation) is not bool:
        raise ValueError("explicit boolean extrapolation policy required")
    if records is None:
        _, records = load_records()
    a,b = anchor_pair(records)
    y0,y1 = a["nominal_year"], b["nominal_year"]
    v0,v1 = arcsec(a["value_dms"]), arcsec(b["value_dms"])
    slope = (v1-v0)*100/(y1-y0)
    status = "INTERPOLATION" if y0 <= year <= y1 else "EXTRAPOLATION"
    result = {"year":year, "status":status, "anchor_ids":list(ANCHORS),
              "rate_arcsec_per_nominal_century_exact":str(slope),
              "rate_arcsec_per_nominal_century":float(slope),
              "mean_proxy_deg":None, "display_rounding_scenario_bounds_deg":None}
    if status == "EXTRAPOLATION" and (not allow_extrapolation or not 1370 <= year <= 2030):
        result["status"] = "OUTSIDE_APPROVED_DEMONSTRATION"
        LOG.warning("HISTORICAL_SECANT_OUTSIDE_DOMAIN year=%s", year)
        return result
    v = line(year,y0,y1,v0,v1)
    # Scenario, not confidence interval: assume nearest printed digit and
    # evaluate all listed era/table-label alternatives. Unknown systematic
    # error, actual date and nutation are NOT bounded by this scenario.
    corners = [line(year,j,k,u,w)
               for j in a["alternative_year_labels"] for k in b["alternative_year_labels"]
               for u in (v0-Q(a["display_step_arcsec"],2),v0+Q(a["display_step_arcsec"],2))
               for w in (v1-Q(b["display_step_arcsec"],2),v1+Q(b["display_step_arcsec"],2))]
    result.update(mean_proxy_deg=float(v/3600), arcsec_exact=str(v),
                  display_rounding_scenario_bounds_deg=[float(min(corners)/3600),float(max(corners)/3600)])
    return result


def solar_shadow_campaign(observations, witness="GRETIL_NUMBER_WORDS"):
    """Reuse authenticated SS geometry; input campaigns remain caller/synthetic."""
    return obliquity_history.infer_set(observations, witness)


def _angle(v, name):
    if isinstance(v,bool) or not isinstance(v,(float,int)) or not math.isfinite(v):
        raise ValueError(name + " must be finite degrees")
    return float(v)


def lunar_standstill(major_abs_deg, minor_abs_deg, major_error_deg=0., minor_error_deg=0.):
    """Ideal fixed-plane model, same inclinations and obliquity for both extrema.

    Real events ~9.3 years apart violate that ideal to some degree. No claimed
    correction for epoch drift, parallax, or true vs mean pole.
    """
    M,m = _angle(major_abs_deg,"major"),_angle(minor_abs_deg,"minor")
    E,e = _angle(major_error_deg,"major error"),_angle(minor_error_deg,"minor error")
    if not 0 < m <= M < 90 or E < 0 or e < 0 or m-e <= 0 or M+E >= 90 or M-E < m+e:
        raise ValueError("invalid or non-separable standstill bounds")
    return {"obliquity_deg":(M+m)/2,"inclination_deg":(M-m)/2,
            "obliquity_bounds_deg":[(M+m-E-e)/2,(M+m+E+e)/2],
            "inclination_bounds_deg":[(M-m-E-e)/2,(M-m+E+e)/2],
            "authenticated":False,
            "qualification":"Ideal geocentric envelopes; no raw dated historical standstill pair available."}


def ecliptic_to_equator(longitude_deg, latitude_deg, obliquity_deg):
    """Ecliptic -> equatorial unit vector (all angles same reference of date)."""
    L,B,E = map(math.radians,(_angle(longitude_deg,"longitude"),_angle(latitude_deg,"latitude"),
                             _angle(obliquity_deg,"obliquity")))
    if abs(B)>math.pi/2 or not 0 <= E <= math.pi/2:
        raise ValueError("angles outside geometric domain")
    x,y,z = math.cos(B)*math.cos(L),math.cos(B)*math.sin(L),math.sin(B)
    return x, y*math.cos(E)-z*math.sin(E), y*math.sin(E)+z*math.cos(E)


def declination(longitude_deg, latitude_deg, obliquity_deg):
    x,y,z=ecliptic_to_equator(longitude_deg,latitude_deg,obliquity_deg)
    return math.degrees(math.atan2(z, math.hypot(x,y)))


def infer_tilt_from_declination(longitude_deg, latitude_deg, declination_deg):
    """Solve sin(delta)=sin(beta)*cos(eps)+cos(beta)*sin(lambda)*sin(eps).

    Return ALL solutions in open (0,90) degrees, not silently pick an epoch.
    Independently observed, geocentric and consistent reference frames needed.
    """
    l,b,d = (_angle(longitude_deg,"longitude"),_angle(latitude_deg,"latitude"),
             _angle(declination_deg,"declination"))
    if abs(b)>90 or abs(d)>90:
        raise ValueError("invalid latitude or declination")
    a = math.sin(math.radians(b))
    c = math.cos(math.radians(b))*math.sin(math.radians(l))
    r = math.hypot(a,c)
    target = math.sin(math.radians(d))
    if r < 1e-14:
        return {"status":"UNDERDETERMINED" if abs(target)<1e-14 else "INCONSISTENT","solutions_deg":[]}
    q=target/r
    if abs(q)>1+1e-14:
        return {"status":"INCONSISTENT","solutions_deg":[]}
    p=math.atan2(a,c)
    theta=math.asin(max(-1.,min(1.,q)))
    candidates=[]
    for branch in (theta,math.pi-theta):
        for k in (-1,0,1):
            v=math.degrees(branch-p+k*2*math.pi)
            if 1e-10<v<90-1e-10 and all(abs(v-w)>1e-8 for w in candidates):
                candidates.append(v)
    return {"status":"UNIQUE" if len(candidates)==1 else "AMBIGUOUS" if candidates else "INCONSISTENT",
            "solutions_deg":sorted(candidates)}


def source_cycles():
    """Exact native phase periods, not physical torque amplitudes."""
    rows={}
    for body in ("MOON_NODE","MOON_APOGEE",*exact.KALPA_REV):
        p=exact.mean_motion(body)
        days=p["period_days"]
        rows[body]={"revolutions":p["revolutions"],"cycle":p["cycle"],
                    "period_days_exact":str(days),"period_ss_years":float(days*exact.MY/exact.CIVIL),
                    "period_julian_years":float(days/Q(1461,4))}
    return rows


def research(years, compare_swiss=False):
    data,records=load_records()
    base=geometry_rules.obliquity("GRETIL_NUMBER_WORDS")
    coverage=obliquity_history.epoch_coverage("GRETIL_NUMBER_WORDS")
    # Build native and historical results completely before importing Swiss.
    rows=[historical_estimate(y,records,allow_extrapolation=True) for y in years]
    if compare_swiss:
        from physical_obliquity import calendar_jd_tt, swiss_obliquity
        for row in rows:
            jd=calendar_jd_tt(row["year"],1,1)
            swiss=swiss_obliquity(jd)
            row.update(jd_tt=jd,swiss_mean_deg=swiss["mean_deg"],swiss_true_deg=swiss["true_deg"],
                       ss_fixed_minus_swiss_arcsec=(base["ss_tabular_deg"]-swiss["mean_deg"])*3600,
                       historical_minus_swiss_arcsec=(row["mean_proxy_deg"]-swiss["mean_deg"])*3600
                       if row["mean_proxy_deg"] is not None else None)
    LOG.info("EVIDENCE_GATES raw_solar=0 raw_lunar=0 independent_report_families=2 physical_law=UNIDENTIFIED")
    return {"profile":PROFILE,"native_constants_changed":False,"authenticated_physical_law":None,
            "comparison_only":True,"authentication":data["authentication"],
            "native_obliquity":base,"native_epoch_coverage":coverage,
            "native_cycles":source_cycles(),
            "bhudhara_quadrant": {"radius":60,"prescribed_cosine_length":55,
                "angle_from_rounded_cosine_deg":math.degrees(math.acos(55/60)),
                "cosine_lengths_from_ancient_and_modern_values":[60*math.cos(math.radians(24)),
                    60*math.cos(math.radians(float(arcsec(records["BHUDHARA"]["value_dms"])/3600)))],
                "qualification":"Rounded construction parameter, not a third independent observation."},
            "ideal_native_lunar_standstill":lunar_standstill(
                base["ss_tabular_deg"]+planet_rules.BETA["MOON"]/60,
                base["ss_tabular_deg"]-planet_rules.BETA["MOON"]/60),
            "planetary_projection_identifiability":"Common rigid rotation preserves all ecliptic angular separations; absolute equatorial data or dynamical Earth pole model needed.",
            "historical_model_qualification":"Two-parameter historical secant from two reported results; model not independently validated; Swiss reserved for comparison.",
            "epochs":rows}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--years",type=int,nargs="+",default=[1370,1436,1438,1500,1572,1729,1730,1900,2000,2026,2030])
    parser.add_argument("--compare-swiss",action="store_true")
    args=parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    print(json.dumps(research(args.years,args.compare_swiss),indent=2,ensure_ascii=False,allow_nan=False))


if __name__=="__main__":
    main()
