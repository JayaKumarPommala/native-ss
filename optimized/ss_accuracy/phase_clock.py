"""Analytic native sector-clock inversion. No new astronomical constants.

Mean rotors are exact rational linear phases. True (sphuta) needles are
bounded by the existing witness's manda and sighra amplitudes; only the
existing bounded true-position solver may confirm a surviving time window.
"""
from dataclasses import dataclass
from fractions import Fraction as Q
import math
import logging
import numpy as np

from native_model import D, REV, MP, SP, AC, NODE_KALPA, KALI_START_YEARS, YUGA_YEARS
from .birth_calendar import REFERENCE_LONGITUDE_DEG

LOG = logging.getLogger("ss.birth_workflow.phase_clock")
STRATEGY = "SECTOR_CLOCK"
GUARD = Q("0.0000001")  # degrees, outward numerical margin
MAX_WINDOWS = 250000
AYA_RATE = Q(360*600,D)

@dataclass(frozen=True)
class Rotor:
    origin: Q
    rate: Q

    def at(self,t):
        return self.origin+self.rate*t

    def __add__(self,b):
        return Rotor(self.origin+b.origin,self.rate+b.rate)

    def __sub__(self,b):
        return Rotor(self.origin-b.origin,self.rate-b.rate)

def rotor(revolutions,den=D,kalpa=False):
    scale=1000 if kalpa else 1
    return Rotor(Q(360*KALI_START_YEARS*revolutions,scale*YUGA_YEARS)%360,
                 Q(360*revolutions,den))

def mean_hand(body):
    if body=="Ketu":
        r=rotor(REV["Rahu"])
        return Rotor((r.origin+180)%360,r.rate)
    return rotor(REV[body])

def correction_bounds(cfg):
    """Global upper bounds for the final two epicycle equations.

    |sin|<=1, normalized epicycle radius<=rho. In the sighra
    triangle |numerator|<=rho and denominator>=1-rho>0.
    Use the selected monotone inverse-jya interpolator, not another model.
    """
    manda={};sighra={}
    for b in MP:
        rho=max(MP[b])/360
        manda[b]=Q(str(float(cfg.m.inv(np.array(rho)))))+GUARD
        if b in SP:
            rho=max(SP[b])/360
            limit=rho/math.hypot(rho,1-rho)
            sighra[b]=Q(str(float(cfg.m.inv(np.array(limit)))))+GUARD
    total={b:manda[b]+sighra.get(b,Q(0)) for b in manda}
    total.update(Rahu=Q(0),Ketu=Q(0))
    return manda,total

@dataclass(frozen=True)
class Gate:
    id: str
    kind: str
    hand: Rotor
    ayana: bool
    center: Q
    tolerance: Q
    correction: Q
    derived: bool=False

    @property
    def radius(self):
        return self.tolerance+self.correction+GUARD

    def describe(self):
        return {"id":self.id,"kind":self.kind,"derived_relationship":self.derived,
                "mean_origin_deg_exact":str(self.hand.origin),
                "mean_rate_deg_per_day_exact":str(self.hand.rate),
                "mean_rate_deg_per_day":float(self.hand.rate),
                "nominal_period_days":float(360/abs(self.hand.rate)) if self.hand.rate else None,
                "includes_piecewise_ayana":self.ayana,
                "target_center_deg":float(self.center%360),
                "input_half_width_deg":float(self.tolerance),
                "max_true_correction_deg":float(self.correction),
                "mean_sector_half_width_deg":min(180.,float(self.radius))}

def gate_for(cfg,c,manda,total,derived=False):
    k,a=c.kind,c.args
    center=Q.from_float(float(c.center));rad=Q.from_float(float(c.radius))
    aya=False
    if k in ("longitude","rasi","nakshatra"):
        b,f=a
        if b=="Ascendant":return None
        hand=mean_hand(b);corr=total[b];aya=f=="tropical"
    elif k in ("relative_longitude","tithi","karana","yoga"):
        if k=="relative_longitude":
            first,second,f=a
            if "Ascendant" in (first,second):return None
        else:first,second="Moon","Sun"
        hand=mean_hand(first)+mean_hand(second) if k=="yoga" else mean_hand(first)-mean_hand(second)
        corr=total[first]+total[second]
    elif k=="star_conjunction":
        b,name,f=a
        if b=="Ascendant":return None
        # Existing API compares the body to a fixed nirayana star or an
        # explicitly authorized polar proxy. Same-frame ayana cancels.
        hand=mean_hand(b);corr=total[b]
        center+=Q.from_float(float(cfg.stars[name].lon))
    elif k=="commutation_motion":
        b=a[0];ref=b+"S" if b in ("Mercury","Venus") else "Sun"
        hand=mean_hand(ref)-mean_hand(b);corr=manda[b]
    elif k=="local_time":
        if a[0]=="LOCAL_MEAN":
            off=Q.from_float(float(cfg.lon))/360
        elif cfg.offset is not None:off=Q.from_float(float(cfg.offset))
        else:return None  # named-clock transition handled by true solver
        hand=Rotor(360*off-Q(str(REFERENCE_LONGITUDE_DEG)),Q(360));corr=Q(0)
    else:return None
    return Gate(c.id,k,hand,aya,center%360,rad,corr,derived)

def ceil_q(x):
    return -((-x.numerator)//x.denominator)

def floor_q(x):
    return x.numerator//x.denominator

def ayana_line(t,sign):
    p=(AYA_RATE*t)%360
    if p<=90:b=p;slope=AYA_RATE
    elif p<=270:b=180-p;slope=-AYA_RATE
    else:b=p-360;slope=AYA_RATE
    factor=Q(3*sign,10)
    return Rotor(factor*(b-slope*t),factor*slope)

def ayana_segments(a,b,sign):
    lower=ceil_q((AYA_RATE*a-90)/180)
    upper=floor_q((AYA_RATE*b-90)/180)
    points=[a]+[t for k in range(lower,upper+1)
                if a<(t:=Q(90+180*k)/AYA_RATE)<b]+[b]
    for lo,hi in zip(points,points[1:]):
        yield lo,hi,ayana_line((lo+hi)/2,sign)

def merge_q(parts):
    out=[]
    for a,b in sorted(parts):
        if out and a<=out[-1][1]:out[-1]=(out[-1][0],max(out[-1][1],b))
        else:out.append((a,b))
    return out

def phase_windows(hand,center,radius,a,b,remaining):
    """Closed exact-Q intersections with every integer revolution band.

    Return None if the work cap would be exceeded; caller must retain the
    entire prior range, never discard a partly processed gate.
    """
    if remaining<1:return None,0
    if not hand.rate:
        residual=(hand.origin-center+180)%360-180
        return ([(a,b)] if abs(residual)<=radius else []),1
    p,q=sorted((hand.at(a),hand.at(b)))
    first=ceil_q((p-center-radius)/360)
    last=floor_q((q-center+radius)/360)
    count=max(0,last-first+1)
    if count+1>remaining:return None,0
    ranges=[]
    for n in range(first,last+1):
        low=(center-radius+360*n-hand.origin)/hand.rate
        high=(center+radius+360*n-hand.origin)/hand.rate
        lo,hi=sorted((low,high));lo=max(lo,a);hi=min(hi,b)
        if lo<=hi:ranges.append((lo,hi))
    return ranges,count+1

def apply_gate(ranges,gate,sign,budget):
    """Atomically apply a gate, or fall back without dropping any families."""
    used=0;result=[]
    for a,b in ranges:
        segments=ayana_segments(a,b,sign) if gate.ayana else [(a,b,Rotor(Q(0),Q(0)))]
        for lo,hi,extra in segments:
            windows,work=phase_windows(gate.hand+extra,gate.center,gate.radius,lo,hi,budget-used)
            if windows is None:return None,used
            used+=work;result.extend(windows)
            if len(result)>MAX_WINDOWS:return None,used
    return merge_q(result),used

def outward_float(q,lower):
    f=float(q)
    # Exact rational comparison makes rounding direction explicit.
    if (Q.from_float(f)>q if lower else Q.from_float(f)<q):
        f=math.nextafter(f,-math.inf if lower else math.inf)
    return f

def prepare(cfg):
    """Intersect phase families before nonlinear interval refinement."""
    a,b=Q.from_float(cfg.start),Q.from_float(cfg.end)
    ranges=[(a,b)]
    manda,total=correction_bounds(cfg)
    gates=[];deferred=[]
    for c,derived in [(c,False) for c in cfg.constraints]+[(c,True) for c in cfg.geometry_pairs]:
        g=gate_for(cfg,c,manda,total,derived)
        if g is None:
            deferred.append({"id":c.id,"kind":c.kind,"status":"TRUE_SOLVER_ONLY"})
        else:gates.append(g)
    # Slow outer rotors first; dense daily cycles are processed last.
    # A zero-rate relative phase is an inexpensive exact necessary gate.
    gates.sort(key=lambda g:(abs(g.hand.rate),g.radius,g.derived,g.id))
    remaining=cfg.clock_budget;details=[]
    for g in gates:
        row=g.describe()
        row["intervals_before"]=len(ranges)
        if not ranges:row["status"]="EMPTY_PRIOR_INTERSECTION"
        elif g.radius>=180:row["status"]="FULL_CIRCLE_ENVELOPE"
        else:
            trial,work=apply_gate(ranges,g,cfg.sign,remaining);remaining-=work
            row["work_units"]=work
            if trial is None:
                row["status"]="SKIPPED_BUDGET_RETAINED_ALL"
                LOG.warning("PHASE_GATE_BUDGET_FALLBACK id=%s families_retained=%d remaining_work=%d",g.id,len(ranges),remaining)
            else:ranges=trial;row["status"]="APPLIED"
        row["intervals_after"]=len(ranges);details.append(row)
        if row["status"]=="APPLIED" and not ranges:
            LOG.info("PHASE_INTERSECTION_EMPTY id=%s kind=%s input_families=%d",g.id,g.kind,row["intervals_before"])
        if cfg.trace:
            LOG.info("PHASE_GATE id=%s kind=%s derived=%s status=%s families=%d->%d target_deg=%g tolerance_deg=%g correction_bound_deg=%g",
                     g.id,g.kind,g.derived,row["status"],row["intervals_before"],len(ranges),
                     float(g.center),float(g.tolerance),float(g.correction))
        LOG.debug("phase gate=%s status=%s families=%d->%d work=%d",g.id,
                  row["status"],row["intervals_before"],len(ranges),row.get("work_units",0))
    total_days=sum((hi-lo for lo,hi in ranges),Q(0))
    # Every surviving exact phase interval is converted to a conservative
    # closed binary64 interval before reusing the established true solver.
    floats=[(max(cfg.start,outward_float(lo,True)),min(cfg.end,outward_float(hi,False))) for lo,hi in ranges]
    LOG.info("phase clock families=%d surviving_days=%.9f excluded_days=%.9f work=%d/%d",
             len(floats),float(total_days),float((b-a)-total_days),cfg.clock_budget-remaining,cfg.clock_budget)
    return floats,{"strategy":STRATEGY,"phase_gates":details,"deferred_constraints":deferred,
                  "phase_work_budget":cfg.clock_budget,"phase_work_used":cfg.clock_budget-remaining,
                  "surviving_phase_intervals":len(floats),
                  "search_days_before":float(b-a),"surviving_phase_days":float(total_days),
                  "excluded_phase_days":float((b-a)-total_days),
                  "qualification":"Exact rational necessary mean phase bands only; surviving families require nonlinear true-position verification."}

def initial_cells(ranges,cell,cap=MAX_WINDOWS):
    """Partition surviving windows; include zero-length/tangent intervals."""
    if not ranges:return np.empty((0,2)),0.
    lengths=np.asarray([b-a for a,b in ranges])
    # Cap uniform subdivisions without omitting any source interval.
    counts=np.maximum(1,np.ceil(lengths/cell).astype(np.int64))
    if int(np.sum(counts))>cap:
        # Budget at least one cell per phase interval.
        spare=max(0,cap-len(ranges))
        counts=np.ones(len(ranges),dtype=np.int64)
        if spare and np.sum(lengths)>0:
            counts+=np.floor(spare*lengths/np.sum(lengths)).astype(np.int64)
    pieces=[]
    for (a,b),n in zip(ranges,counts):
        edges=np.linspace(a,b,int(n)+1)
        pieces.append(np.stack((edges[:-1],edges[1:]),axis=-1))
    return np.concatenate(pieces,axis=0),float(np.max(lengths/counts))

def candidate_clock(cfg,ev,t):
    from .birth_workflow import BODIES, SIGN_NAMES, NAKS
    instant=Q.from_float(float(t));hands={}
    for b in BODIES:
        h=mean_hand(b);phase=h.at(instant);lon=float(ev.lon(b,cfg.default_frame)[0]);nir=float(ev.lon(b)[0])
        hands[b]={"mean_nirayana_deg":float(phase%360),"mean_cycle_index":floor_q(phase/360),
                  "mean_rate_deg_per_day":float(h.rate),"nominal_period_days":float(360/abs(h.rate)),
                  "sphuta_longitude_deg":lon,"frame":cfg.default_frame,
                  "sphuta_nirayana_deg":nir,"sector_frame":"nirayana",
                  "rasi":SIGN_NAMES[int(nir/30)%12],"nakshatra":NAKS[int(nir/(360/27))%27],
                  "pada":int(nir/(360/108))%4+1}
    auxiliaries={}
    for b in ("MercuryS","VenusS","MoonA"):
        h=mean_hand(b);p=h.at(instant)
        auxiliaries[b]={"mean_phase_deg":float(p%360),"cycle_index":floor_q(p/360),
                        "rate_deg_per_day":float(h.rate)}
    for b,revs in AC.items():
        h=rotor(revs,1000*D,True);p=h.at(instant)
        auxiliaries[b+"_Mandocca"]={"mean_phase_deg":float(p%360),"cycle_index":floor_q(p/360),
                                  "rate_deg_per_day":float(h.rate)}
    for b,revs in NODE_KALPA.items():
        h=rotor(-revs,1000*D,True);p=h.at(instant)
        auxiliaries[b+"_Node"]={"mean_phase_deg":float(p%360),"cycle_index":floor_q(p/360),
                               "rate_deg_per_day":float(h.rate)}
    earth={"native_day_cycle_index":floor_q(instant),
           "native_reference_clock_deg":float((360*instant)%360),
           "local_mean_clock_deg":float((360*instant+Q.from_float(cfg.lon)-Q(str(REFERENCE_LONGITUDE_DEG)))%360),
           "local_sidereal_angle_deg":float(ev.theta()[0]),
           "latitude_deg":cfg.lat,"longitude_deg":cfg.lon,"obliquity_deg":cfg.eps}
    return {"native_day":t,"frame":cfg.default_frame,"ayana_deg":float(ev.aya()[0]),
            "earth_clock":earth,
            "sector_rings":{"frame":"nirayana","rasi_count":12,
                            "nakshatra_count":27,"pada_count":108},
            "star_and_ray_geometry":"See sky_geometry when enabled; these are directions, not physical orbital radii.",
            "graha_needles":hands,"auxiliary_mean_needles":auxiliaries,
            "calendar_and_time":"See birth_local and time_conversions for this same native instant.",
            "qualification":"Mean hands rotate linearly; true hands include the existing epicycle corrections and may reverse."}
