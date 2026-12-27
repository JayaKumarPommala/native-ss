"""Opt-in SS phase coverage for rank-deficient lunar experiments. No Swiss input."""
from datetime import date
from fractions import Fraction as Q
import logging
import math

from . import exact, lunar_phases as ph, manda_karna as mk

LOG = logging.getLogger(__name__)
YEARS = (1500,1800,2011)
TITHI = Q(360*exact.LUNAR_MONTHS,exact.LUNAR_DAYS)
# Each family adds +/-3 and +/-6 mean tithis to its original centers.
STRIDE = 3*TITHI
SPACING = STRIDE/2
FAMILIES = ("quarters","syzygies","four")


def grid(year):
    """20 Gregorian years, Jan 1 00 UT inclusive, upper endpoint excluded."""
    def midnight(y):
        # Calendar label conversion only. JD of Jan 1, year 1 at midnight.
        return Q("1721425.5")+date(y,1,1).toordinal()-1
    origin = ph.AXIS-ph.ep.KALI_DAYS
    step = SPACING/(ph.L-ph.S)
    first,last = (math.ceil((midnight(y)-origin)/step) for y in (year,year+20))
    for i in range(first,last):
        yield origin+i*step,int((i*SPACING)%360)


def belongs(d,family):
    if family == "four":
        return d%SPACING == 0
    if family not in FAMILIES:
        raise ValueError("unknown phase family")
    return (d-(90 if family=="quarters" else 0))%STRIDE == 0


def estimate_family(rows,family,model):
    """Refit only with same-source directions on the enlarged support."""
    if model not in ("basic","expanded"):
        raise ValueError("unknown lunar model")
    subset = [(jd,lon,tilt) for jd,d,lon,tilt in rows if belongs(d,family)]
    diag = {}
    result = ph.estimate(subset,sidebands=model=="expanded",diagnostics=diag)
    return result,diag


def recheck(rows,requests,year,source):
    """Link each originally aliased channel to its own new fit, never impute it."""
    expected = list(grid(year))
    if [(jd,d) for jd,d,_,_ in rows] != expected:
        raise ValueError("unexpected phase schedule")
    cache,ledger = {},[]
    for item in requests:
        if item["source"]!=source or int(item["year"])!=year or item["status"]!="TARGET_ALIASED":
            continue
        family,model,key = item["phases"],item["model"],item["channel"]
        if (family,model) not in cache:
            cache[family,model] = estimate_family(rows,family,model)
        result,diag = cache[family,model]
        info = diag[key]
        original = sum(d%90==0 and belongs(d,family) for _,d in expected)
        if original!=int(item["rows"]) or int(item["target_rank"])==2:
            raise ValueError("original phase diagnostic mismatch")
        if result[key] is None or info["target_rank"]!=2 or info["rank"]!=info["columns"]:
            raise ArithmeticError(f"unresolved {year} {source} {family} {model} {key}")
        ledger.append(dict(year=year,source=source,phases=family,model=model,channel=key,
                           original_status=item["status"],original_samples=original,
                           added_samples=result["samples"]-original,refit_samples=result["samples"],
                           original_target_rank=int(item["target_rank"]),refit_target_rank=info["target_rank"],
                           rank=info["rank"],columns=info["columns"],status="RESAMPLED",**result[key]))
    LOG.info("SS_LUNAR_RESAMPLED year=%d source=%s fits=%d",year,source,len(ledger))
    return ledger


def intrinsic(witness=mk.TABLE):
    """Test the explicit lunar response at matched anomalies, before sampling the orbit."""
    matched = mk.matched("REPOSITORY",witness)
    return dict(evection_deg=matched["manda_deg"],inclination_modulation_deg=matched["scale_deg"])
