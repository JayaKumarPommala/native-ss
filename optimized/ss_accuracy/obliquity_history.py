"""SS-only historical obliquity inference, independent of II.28's maximum.

Physical observations are never inferred from textual epochs or the ayana
clock. Two independent approaches: signed shadow/equinox or opposite
solstice noon shadows. Source-table and continuous geometry are separate.
"""
from fractions import Fraction as Q
import csv
import logging
import math
from . import exact as e, epoch_rules as ep, planet_rules as p, ss_only, geometry_rules as g

LOG = logging.getLogger("ss.obliquity_history")
PROFILE = "SS_OBLIQUITY_HISTORY_V1"
YEAR = Q(e.CIVIL, e.MY)
CREATION = e.elapsed_creation()["creation_years"]
KALI = CREATION + ep.KALI_YEARS
KALPA = e.yuga_structure()["kalpa_years"]
CYCLE = Q(e.MY, 600)
SIGNS = {"NORTH_SOLSTICE": 1, "SOUTH_SOLSTICE": -1}
AXES = ("KALPA_SOLAR_YEARS", "CREATION_SOLAR_YEARS", "KALI_SOLAR_YEARS",
        "KALI_CIVIL_AHARGANA", "PROLEPTIC_GREGORIAN_DATE")

def _q(x):
    return e.q(x)

def _interval(x, error):
    x, error = _q(x), _q(error)
    if error < 0: raise ValueError("uncertainty must be nonnegative")
    return x-error, x+error

def _arc(shadow, height, witness):
    # SS III.8, 13–18: hypotenuse and signed jyā. NORTH shadow positive.
    k = p.root(height*height + shadow*shadow)
    j = e.RADIUS*shadow/k
    return (float(p.inv(j, ss_only.wkey(witness))),
            math.degrees(math.atan2(float(shadow), float(height))))

def shadow_angle(reading, witness):
    allowed = {"height","signed_shadow","height_error","shadow_error"}
    if not isinstance(reading,dict) or set(reading)-allowed or not {"height","signed_shadow"}<=reading.keys():
        raise ValueError("each reading needs height and signed_shadow in the same units")
    h,s = _q(reading["height"]),_q(reading["signed_shadow"])
    hs = _interval(h,reading.get("height_error",0))
    ss = _interval(s,reading.get("shadow_error",0))
    if hs[0]<=0: raise ValueError("gnomon height and lower uncertainty bound must be positive")
    center = _arc(s,h,witness)
    corners = [_arc(x,y,witness) for x in ss for y in hs]
    return {name:{"value_deg":center[i],"bounds_deg":[min(x[i] for x in corners),max(x[i] for x in corners)]}
            for i,name in enumerate(("SS_TABULAR","CONTINUOUS_GEOMETRY"))}

def epoch_year(spec):
    if not isinstance(spec,dict) or spec.get("axis") not in AXES:
        raise ValueError("declared native or Gregorian epoch axis required")
    axis = spec["axis"]
    if axis == "PROLEPTIC_GREGORIAN_DATE":
        if set(spec)!={"axis","year","month","day"}: raise ValueError("Gregorian date requires year, month, day")
        from . import birth_calendar as c
        y,m,d = (spec[k] for k in ("year","month","day"))
        if any(type(x)is not int for x in (y,m,d)) or not -10000<=y<=10000 or not 1<=m<=12 or not 1<=d<=31:
            raise ValueError("invalid Gregorian date")
        j = c.jdn(y,m,d)
        if c.gregorian(j)!=(y,m,d): raise ValueError("invalid Gregorian date")
        # Same inherited JULIAN calendar origin as birth_calendar, Gregorian input,
        # exact decimal longitude and midnight zero-offset. Do not reinterpret the epoch date.
        t = Q(j-c.EPOCH)+Q(str(c.REFERENCE_LONGITUDE_DEG))/360
        return KALI+t/YEAR
    if set(spec)!={"axis","value"}: raise ValueError("native epoch needs exactly axis and value")
    a = _q(spec["value"])
    return (a if axis=="KALPA_SOLAR_YEARS" else CREATION+a if axis=="CREATION_SOLAR_YEARS"
            else KALI+a if axis=="KALI_SOLAR_YEARS" else KALI+a/YEAR)

def _epoch_summary(y, witness):
    t = (y-KALI)*YEAR
    if not 0<=y<=KALPA: raise ValueError("epoch outside current SS kalpa")
    # Before completion of creation use no physical inference; ayana phase is
    # only an algebraic extension, therefore deliberately not output.
    valid=y>=CREATION
    a=ss_only.ayanamsa(t,first_correction="SUBTRACT")["ayanamsa_deg"] if valid else None
    arc=g.obliquity(witness)
    return {"kalpa_year_exact":str(y),"creation_year_exact":str(y-CREATION),
            "kali_year_exact":str(y-KALI),"kali_civil_day_exact":str(t),
            "status":"NATIVE_MODEL_ONLY" if valid else "PRE_CREATION_NO_SKY_INFERENCE",
            "ss_tabular_obliquity_deg":arc["ss_tabular_deg"] if valid else None,
            "ss_continuous_obliquity_deg":arc["ss_continuous_deg"] if valid else None,
            "ayana_subtract_deg":float(a) if a is not None else None,
            "ayana_add_deg":-float(a) if a is not None else None,
            "authenticated_observed_obliquity_deg":None}

def _sum(a,b):
    return {"value_deg":a["value_deg"]+b["value_deg"],
            "bounds_deg":[a["bounds_deg"][0]+b["bounds_deg"][0],a["bounds_deg"][1]+b["bounds_deg"][1]]}
def _mul(a,b):
    lo,hi=sorted(x*b for x in a["bounds_deg"])
    return {"value_deg":a["value_deg"]*b,"bounds_deg":[lo,hi]}
def _lat(value, error):
    lo,hi=_interval(value,error)
    if lo<=-90 or hi>=90: raise ValueError("site latitude and bounds must be inside (-90,90)")
    return {"value_deg":float(_q(value)),"bounds_deg":[float(lo),float(hi)]}

def infer_set(req,witness):
    """Each set is a caller-declared near-contemporaneous seasonal campaign.

    No date or site inferred from the angle; no promotion to authenticated
    evidence solely on a caller-supplied provenance string.
    """
    allowed={"id","epoch","site","provenance","evidence_kind","north_solstice","south_solstice",
             "equinox","latitude_deg","latitude_error_deg","season_confirmed","local_apparent_noon",
             "solar_center_shadow"}
    if not isinstance(req,dict) or set(req)-allowed or not {"id","epoch","site","provenance","evidence_kind"}<=req.keys():
        raise ValueError("invalid observation set")
    if not all(isinstance(req[k],str) and req[k].strip() for k in ("id","site","provenance")):
        raise ValueError("explicit ID, common site and provenance required")
    if req["evidence_kind"] not in ("SYNTHETIC","CALLER_REPORTED"):
        raise ValueError("only synthetic or caller-reported observations; independent authentication is a separate audit")
    if any(req.get(k) is not True for k in ("season_confirmed","local_apparent_noon","solar_center_shadow")):
        raise ValueError("confirm actual seasonal turning points/equinox, local apparent noon, center-of-Sun shadows")
    y=epoch_year(req["epoch"])
    if not CREATION<=y<=KALPA: raise ValueError("observations must follow completion of creation in this SS kalpa")
    if "north_solstice" not in req and "south_solstice" not in req: raise ValueError("at least one solstice reading required")
    if "latitude_error_deg" in req and "latitude_deg" not in req: raise ValueError("latitude error requires latitude")
    fields={k:shadow_angle(req[k],witness) for k in ("north_solstice","south_solstice","equinox") if k in req}
    lat=_lat(req["latitude_deg"],req.get("latitude_error_deg",0)) if "latitude_deg" in req else None
    if not lat and "equinox" not in fields and len(fields)<2:
        raise ValueError("one solstice requires independently known latitude or equinox shadow")
    modes={}
    for mode in ("SS_TABULAR","CONTINUOUS_GEOMETRY"):
        n=fields.get("north_solstice",{}).get(mode)
        s=fields.get("south_solstice",{}).get(mode)
        eq=fields.get("equinox",{}).get(mode)
        methods={}
        if n and s:
            estimate=_mul(_sum(s,_mul(n,-1)),.5)
            site=_mul(_sum(s,n),.5)
            methods["OPPOSITE_SOLSTICES"]={"obliquity":estimate,"latitude":site}
        for lab,base in (("INDEPENDENT_LATITUDE",lat),("EQUINOX",eq)):
            if base:
                if n:methods[lab+"_NORTH"]={"obliquity":_sum(base,_mul(n,-1)),"latitude":base}
                if s:methods[lab+"_SOUTH"]={"obliquity":_sum(s,_mul(base,-1)),"latitude":base}
        for m in methods.values():
            b=m["obliquity"]["bounds_deg"]
            if not 0<m["obliquity"]["value_deg"]<90 or b[1]<=0 or b[0]>=90:
                raise ValueError("inconsistent signed seasonal shadows or latitude")
            if b[0]<=0 or b[1]>=90:raise ValueError("obliquity bounds leave physical range")
        # Conservative interval intersection; never average incompatible measurements.
        lo=max(m["obliquity"]["bounds_deg"][0] for m in methods.values())
        hi=min(m["obliquity"]["bounds_deg"][1] for m in methods.values())
        latlo=max(m["latitude"]["bounds_deg"][0] for m in methods.values())
        lathi=min(m["latitude"]["bounds_deg"][1] for m in methods.values())
        agrees=lo<=hi+1e-10 and latlo<=lathi+1e-10
        if not agrees:LOG.warning("SS_SHADOW_CONFLICT id=%s mode=%s",req["id"],mode)
        selected=next(iter(methods.values()))["obliquity"]["value_deg"]
        modes[mode]={"methods":methods,"status":"CONSISTENT" if agrees else "INCONSISTENT",
                     "intersection_deg":[lo,max(lo,hi)] if agrees else None,
                     "representative_deg":min(max(selected,lo),max(lo,hi)) if agrees else None,
                     "difference_from_fixed_tabular_arcsec":(selected-24)*3600}
    LOG.info("SS_OBLIQUITY_INFERENCE id=%s evidence=%s epoch=%s",req["id"],req["evidence_kind"],y)
    return {"id":req["id"],"site":req["site"],"provenance":req["provenance"],
            "evidence_kind":req["evidence_kind"],"epoch":_epoch_summary(y,witness),"signed_noon_shadow_angles":fields,
            "modes":modes,"authenticated":False,
            "qualification":"Campaign dating, actual extrema, apparent noon, center shadow and site are caller assertions; no date-dependent tilt law inferred."}

def epoch_boundaries():
    """All inclusive yuga and twilight boundaries of this kalpa; no invented civil dates."""
    struct=e.yuga_structure(); ages=struct["ages_including_twilight"]
    points={}
    def mark(y,label):points.setdefault(y,[]).append(label)
    y=0; mark(y,"KALPA_START")
    for m in range(1,15):
        mark(y,f"SANDHI_{m:02d}_START");y+=struct["manvantara_sandhi_years"]
        mark(y,f"MANVANTARA_{m:02d}_START")
        for cycle in range(1,72):
            prefix=f"M{m:02d}_MY{cycle:02d}"
            mark(y,prefix+"_START")
            for age,duration in ages.items():
                k=prefix+"_"+age.upper(); tw=struct["each_twilight_years"][age]
                mark(y,k+"_DAWN_START")
                mark(y+tw,k+"_MAIN_START")
                mark(y+duration-tw,k+"_DUSK_START")
                y+=duration
                mark(y,k+"_END")
            mark(y,prefix+"_END")
        mark(y,f"MANVANTARA_{m:02d}_END")
    mark(y,"SANDHI_15_START"); y+=struct["manvantara_sandhi_years"]
    assert y==KALPA
    mark(y,"KALPA_END")
    mark(CREATION,"CREATION_COMPLETION")
    mark(CREATION+ep.KRTA_YEARS,"CURRENT_KRTA_END")
    mark(KALI,"CURRENT_KALI_START")
    for year,labels in sorted(points.items()):
        yield Q(year),";".join(labels)

def epoch_coverage(witness):
    # Exact proof: within every quarter-period the longitude offset changes,
    # whereas II.28's max jyā and XII.68's circumference ratio do not.
    n=0;pre=0
    for y,_ in epoch_boundaries():
        n+=1;pre+=y<CREATION
    return {"kalpa_solar_years":KALPA,"creation_completion_kalpa_year":CREATION,
            "current_krta_end_kalpa_year":CREATION+ep.KRTA_YEARS,"current_kali_start_kalpa_year":KALI,
            "brahma_lifespan_years":100,"brahma_elapsed_years_at_kalpa_start":50,
            "brahma_day_solar_years":KALPA,"brahma_night_solar_years":KALPA,
            "prior_kalpas_and_brahma_nights":"NO_CONTINUOUS_SKY_OR_OBLIQUITY_LAW_IN_REVIEWED_SS",
            "manvantaras":14,"manvantara_sandhis":15,"mahayugas_in_manvantaras":14*71,
            "inclusive_yugas":14*71*4,"unique_epoch_boundaries":n,"pre_creation_boundaries":pre,
            "ayana_cycle_solar_years":str(CYCLE),"ayana_cycles_per_kalpa":int(KALPA/CYCLE),
            "ayana_quarter_intervals_per_kalpa":int(4*KALPA/CYCLE),
            "post_creation_ayana_cycles":int((KALPA-CREATION)/CYCLE),
            "tropic_check_degrees":360//15,"ss_obliquity":g.obliquity(witness),
            "epoch_dependent_obliquity_law_identified":False,
            "qualification":"All current-kalpa boundaries enumerated; all ayana phases covered symbolically, not individual historical observations."}

def write_epoch_csv(path,witness="GRETIL_NUMBER_WORDS"):
    with open(path,"w",encoding="utf-8",newline="") as f:
        writer=None
        for y,labels in epoch_boundaries():
            row={"epoch_labels":labels,**_epoch_summary(y,witness)}
            if writer is None:writer=csv.DictWriter(f,fieldnames=row.keys());writer.writeheader()
            writer.writerow(row)

def compare_campaigns(sets):
    # No extrapolation: pairwise changes only; bounds propagate measurement uncertainty.
    ordered=sorted(sets,key=lambda x:Q(x["epoch"]["kalpa_year_exact"]))
    out=[]
    for a,b in zip(ordered,ordered[1:]):
        years=Q(b["epoch"]["kalpa_year_exact"])-Q(a["epoch"]["kalpa_year_exact"])
        if years<=0 or a["evidence_kind"]!=b["evidence_kind"]:continue
        m={}
        for k in a["modes"]:
            aa,bb=a["modes"][k],b["modes"][k]
            if aa["intersection_deg"] is None or bb["intersection_deg"] is None:continue
            l,h=aa["intersection_deg"];L,H=bb["intersection_deg"]
            v=bb["representative_deg"]-aa["representative_deg"]
            m[k]={"change_deg":v,"change_bounds_deg":[L-h,H-l],
                  "arcsec_per_ss_century":v*360000/float(years),
                  "rate_bounds_arcsec_per_ss_century":[(L-h)*360000/float(years),(H-l)*360000/float(years)]}
        out.append({"from":a["id"],"to":b["id"],"ss_years_exact":str(years),"modes":m,
                    "authenticated":False,"qualification":"Finite difference only; no fitted secular trend, no extrapolation."})
    return out

def run_obliquity_history(req):
    allowed={"mode","profile","witness","epochs","observations","include_epoch_boundaries"}
    if not isinstance(req,dict) or set(req)-allowed or req.get("mode")!="ss_obliquity_history" or req.get("profile",PROFILE)!=PROFILE:
        raise ValueError("invalid SS historical obliquity request")
    witness=req.get("witness","GRETIL_NUMBER_WORDS");ss_only.wkey(witness)
    observations=req.get("observations",[]);epochs=req.get("epochs",[])
    if not isinstance(observations,list) or not isinstance(epochs,list) or len(observations)>100 or len(epochs)>100:
        raise ValueError("up to 100 observation sets and 100 additional epochs")
    sets=[infer_set(x,witness) for x in observations]
    if len({r["id"] for r in sets})!=len(sets):raise ValueError("duplicate campaign ID")
    cover=epoch_coverage(witness)
    results=[{"request":x,**_epoch_summary(epoch_year(x),witness)} for x in epochs]
    answer={"profile":PROFILE,"witness":witness,"historical_status":"NO_AUTHENTICATED_DATED_SOLSTICE_SHADOWS_IN_REVIEWED_REGISTER",
            "authenticated_epoch_dependent_obliquity":None,"epoch_coverage":cover,
            "requested_epochs":results,"observation_inferences":sets,"campaign_differences":compare_campaigns(sets)}
    if req.get("include_epoch_boundaries") is True:
        answer["epoch_boundaries"]=[{"epoch_labels":l,**_epoch_summary(y,witness)} for y,l in epoch_boundaries()]
    LOG.info("SS_OBLIQUITY_EPOCH_COVERAGE boundaries=%d ayana_cycles=%d authenticated_observations=0",
             cover["unique_epoch_boundaries"],cover["ayana_cycles_per_kalpa"])
    LOG.warning("SS_OBLIQUITY_EMPIRICAL_GATE_OPEN no independently authenticated dated solstice shadows")
    return answer
