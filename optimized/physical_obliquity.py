"""Opt-in EXTERNAL physical research. Never changes an SS source parameter.

Mean obliquity from two published secular solutions, not fitted to Swiss.
All epochs are TT Julian days. The independent models need only stdlib.
"""
import logging
import math

LOG = logging.getLogger("physical_obliquity")
PROFILE = "EXTERNAL_PHYSICAL_OBLIQUITY_V1"
J2000 = 2451545.0
JULIAN_YEAR_DAYS = 365.25
# Laskar (1986), A&A 157, 59–70, Table 8 and eq. 35, arcsec.
L86 = (84381.448, -4680.93, -1.55, 1999.25, -51.38, -249.67,
       -39.05, 7.12, 27.87, 5.79, 2.45)
L86_LIMITS = (-10000, 10000)
# Laskar et al. (2004), A&A 428, 261–285, eqs. 33/35 and Table 7.
# (frequency arcsec/yr, amplitude degrees, phase degrees)
LA04 = (
    (31.626665, .582412, 86.645), (32.713667, .242559, 120.859),
    (24.124241, .163685, -35.947), (32.170778, .164787, 104.689),
    (31.081475, .095382, -112.872), (31.493347, .094379, 60.778),
    (.135393, .087136, 39.928), (43.428193, .064348, -15.130),
    (44.865444, .072451, -155.175), (31.756641, .080146, -70.983),
    (31.365950, .073919, 10.533), (32.839446, .039465, -31.614),
    (32.576100, .033722, 77.554), (32.035200, .030677, 71.757),
    (43.537092, .031351, 145.835), (43.307432, .030375, 160.109),
)
LA04_CENTER_DEG = 23.254500
LA04_P1 = -13.526564e-9  # arcsec/yr² in the *phase*, not the instantaneous frequency
LA04_LIMITS = (-15000000, 2000000)
SWISS_LIMITS = (-200000, 200000)  # default Vondrak precession model, not planetary range


def _number(x, label):
    if isinstance(x, bool) or not isinstance(x, (float, int)) or not math.isfinite(x):
        raise ValueError(label + " must be a finite number")
    return float(x)


def years_from_j2000(jd_tt):
    return (_number(jd_tt, "jd_tt") - J2000) / JULIAN_YEAR_DAYS


def _horner(coeffs, u):
    result = 0.0
    for c in reversed(coeffs):
        result = result*u + c
    return result


def _valid(t, limits):
    return limits[0] <= t <= limits[1]


def laskar1986(jd_tt):
    """Published mean tilt and analytic rate; reject extrapolation."""
    t = years_from_j2000(jd_tt)
    if not _valid(t, L86_LIMITS):
        raise ValueError("LASKAR_1986 outside +/-10000 Julian years from J2000")
    u = t/10000
    arcsec = _horner(L86, u)
    rate = _horner(tuple(i*c for i,c in enumerate(L86) if i), u)/10000
    return {"mean_deg": arcsec/3600, "rate_arcsec_per_julian_century": rate*100}


def laskar2004(jd_tt):
    """16-term reduced orbital/precessional solution, NOT full La2004 integration."""
    t = years_from_j2000(jd_tt)
    if not _valid(t, LA04_LIMITS):
        raise ValueError("LASKAR_2004_REDUCED outside [-15,+2] Myr from J2000")
    values, rates = [], []
    for nu, amplitude, phase in LA04:
        # Frequencies in arcsec/yr; phase and amplitude supplied in degrees.
        angle = math.radians(math.remainder((nu+LA04_P1*t)*t/3600+phase, 360))
        omega_rad_year = math.radians((nu+2*LA04_P1*t)/3600)
        values.append(amplitude*math.cos(angle))
        rates.append(-amplitude*math.sin(angle)*omega_rad_year)
    return {"mean_deg": LA04_CENTER_DEG+math.fsum(values),
            "rate_arcsec_per_julian_century": math.fsum(rates)*360000}


def calendar_jd_tt(year, month, day, calendar="GREGORIAN", hour_tt=0):
    """Proleptic Gregorian or Julian calendar, astronomical year numbering, TT."""
    if any(type(v) is not int for v in (year, month, day)):
        raise ValueError("calendar components must be integers")
    if calendar not in ("GREGORIAN", "JULIAN") or not 1<=month<=12:
        raise ValueError("invalid calendar or month")
    leap = year%4==0 and (calendar=="JULIAN" or year%100!=0 or year%400==0)
    lengths = (31, 28+leap, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    hour = _number(hour_tt, "hour_tt")
    if not 1<=day<=lengths[month-1] or not 0<=hour<24 or abs(year)>20000000:
        raise ValueError("invalid calendar date/hour")
    a = (14-month)//12
    y, m = year+4800-a, month+12*a-3
    jdn = day+(153*m+2)//5+365*y+y//4
    if calendar=="GREGORIAN":
        jdn += -(y//100)+y//400-32045
    else:
        jdn -= 32083
    return jdn-.5+hour/24


def swiss_obliquity(jd_tt):
    """Direct Swiss API. No planet files, settings overrides, or fitted coefficients."""
    t = years_from_j2000(jd_tt)
    if not _valid(t, SWISS_LIMITS):
        raise ValueError("Swiss comparison beyond Vondrak +/-200000-year domain")
    try:
        import swisseph as swe
    except ImportError as exc:
        raise RuntimeError("Swiss comparison requires optional pyswisseph==2.10.3.2") from exc
    values, flags = swe.calc(jd_tt, swe.ECL_NUT, 0)
    true, mean, dpsi, deps = values[:4]
    if not all(math.isfinite(x) for x in values[:4]) or not 0<mean<90 or abs(true-mean-deps)>2e-12:
        raise ArithmeticError("SWISS_ECL_NUT inconsistent or nonfinite return")
    return {"version":swe.version, "return_flags":flags, "mean_deg":mean,
            # Short-period results restricted to the historical model's span;
            # no claim of reliable ancient instantaneous nutation.
            "true_deg":true if _valid(t,L86_LIMITS) else None,
            "nutation_longitude_deg":dpsi if _valid(t,L86_LIMITS) else None,
            "nutation_obliquity_deg":deps if _valid(t,L86_LIMITS) else None}


def evaluate(jd_tt, compare_swiss=False):
    t = years_from_j2000(jd_tt)
    models = {}
    for label, fn, limits in (("LASKAR_1986",laskar1986,L86_LIMITS),
                              ("LASKAR_2004_REDUCED",laskar2004,LA04_LIMITS)):
        models[label] = ({"status":"IN_DOMAIN",**fn(jd_tt)} if _valid(t,limits)
                         else {"status":"OUT_OF_DOMAIN","mean_deg":None,
                               "rate_arcsec_per_julian_century":None})
    swiss = None
    if compare_swiss:
        if _valid(t,SWISS_LIMITS):
            swiss = {"status":"IN_DOMAIN",**swiss_obliquity(jd_tt)}
            for item in models.values():
                item["minus_swiss_mean_arcsec"] = ((item["mean_deg"]-swiss["mean_deg"])*3600
                                                   if item["mean_deg"] is not None else None)
        else:
            swiss = {"status":"OUT_OF_DOMAIN","mean_deg":None}
    return {"jd_tt":float(jd_tt), "julian_years_from_j2000":t, "external_models":models,
            "swiss":swiss}


def run_physical_obliquity(req):
    if (not isinstance(req,dict) or set(req)-{"mode","profile","epochs","compare_swiss"}
            or req.get("mode")!="physical_obliquity_research" or req.get("profile",PROFILE)!=PROFILE):
        raise ValueError("invalid external physical-obliquity request")
    compare = req.get("compare_swiss",False)
    epochs = req.get("epochs")
    if type(compare) is not bool or not isinstance(epochs,list) or not 1<=len(epochs)<=1000:
        raise ValueError("compare_swiss is boolean, 1..1000 epochs required")
    output, ids = [], set()
    for epoch in epochs:
        if not isinstance(epoch,dict) or not isinstance(epoch.get("id"),str) or not epoch["id"] or epoch["id"] in ids:
            raise ValueError("unique nonempty epoch id required")
        ids.add(epoch["id"])
        if set(epoch)=={"id","jd_tt"}:
            jd = _number(epoch["jd_tt"],"jd_tt")
        elif {"id","year","month","day","calendar"}<=set(epoch)<= {"id","year","month","day","calendar","hour_tt"}:
            jd = calendar_jd_tt(epoch["year"],epoch["month"],epoch["day"],epoch["calendar"],epoch.get("hour_tt",0))
        else:
            raise ValueError("specify jd_tt OR explicit calendar date in TT")
        result = evaluate(jd,compare)
        LOG.info("PHYSICAL_OBLIQUITY id=%s jd_tt=%.8f l86=%s la04=%s swiss=%s",epoch["id"],jd,
                 result["external_models"]["LASKAR_1986"]["status"],
                 result["external_models"]["LASKAR_2004_REDUCED"]["status"],
                 result["swiss"]["status"] if result["swiss"] else "NOT_REQUESTED")
        output.append({"id":epoch["id"],**result})
    return {"profile":PROFILE, "scope":"EXTERNAL_RESEARCH_NOT_SS", "time_scale":"TT",
            "observational_certification":False, "native_constants_changed":False,
            "qualification":"Published independent mean-obliquity models; Swiss is a model comparator, not an observation.",
            "epochs":output}
