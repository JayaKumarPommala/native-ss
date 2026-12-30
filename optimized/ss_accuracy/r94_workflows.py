"""Activate the recovered R94 luminary-only eclipse dependency graph.

Uses the R94 continuous luminary manda, nominal meridian and phase laws,
not the V4 corrected states. The original IV/V/VI stages are reused.
The root provider is bounded and requires an explicit nominal JD axis.
"""
from dataclasses import dataclass
from fractions import Fraction as Q
from functools import lru_cache
from types import SimpleNamespace
from math import sin, radians, degrees, asin, floor, isfinite
import logging
from scipy.optimize import brentq
from .epoch_rules import AXES, rational, KALI_DAYS, phase_from_creation
from . import exact as e
from . import diagnostics as diag
from ss_recovered import classical_parallax as cp, ss_source_parallax_rules as v
from ss_recovered import ss_source_eclipse_rules as iv, ss_eclipse_pipeline_r93 as pipeline

AXIS='R94_NOMINAL_JD'
PROFILE='SS_RECEIVED_CONTINUOUS'
EPOCH=AXES[AXIS]
KEYS={'Sun':'SUN','Moon':'MOON','Sun.apsis':'SUN_APSIS','Moon.apsis':'MOON_APOGEE','Rahu':'MOON_NODE'}
RATES={k:e.mean_motion(v)['daily_motion_degrees'] for k,v in KEYS.items()}
RATES['Ayana.argument']=Q(360*600,e.CIVIL)

@dataclass(frozen=True)
class Observer:
    latitude:float
    longitude:float
    model:str
    def __post_init__(self):
        if self.model not in ('SS_NOMINAL','SS_NATIVE_PARALLAX') or not -90<=self.latitude<=90 or not -180<=self.longitude<=180:
            raise ValueError('explicit valid R94 nominal observer required')

class Core:
    # Minimal R94 native_core protocol: the original callbacks only need
    # these luminary laws, corrected longitude, ayana and finite-difference speed.
    def __init__(self,latitude_witness=None,*,manda_witness=None):
        if latitude_witness is not None and latitude_witness not in e.TABLES:
            raise ValueError('unknown lunar latitude jyā witness')
        if manda_witness is not None and manda_witness not in e.TABLES:
            raise ValueError('unknown manda jyā witness')
        self.latitude_witness=latitude_witness
        self.manda_witness=manda_witness
        self.engine=SimpleNamespace(profile=PROFILE)
        self.kernel=SimpleNamespace(laws={k:SimpleNamespace(rate=r*3600) for k,r in RATES.items()})
    @lru_cache(maxsize=512)
    def reduced(self,t):
        d=Q(t)-EPOCH
        p={k:float(phase_from_creation(b,KALI_DAYS+d)) for k,b in KEYS.items()}
        p['Ayana.argument']=float(d*RATES['Ayana.argument']%360)
        return p
    def corrected(self,t,body):
        p=self.reduced(Q(t));L=p[body]
        if body=='Rahu':return {'longitude_deg':L}
        if body not in ('Sun','Moon'):raise ValueError('R94 luminary-only adapter')
        # Direct transcription of native_core.NativeCore.corrected, reference
        # (continuous luminary manda even in its SS_RECEIVED_JYA profile).
        A=p[body+'.apsis']; correction=self.manda_correction(L,A,body)
        return {'longitude_deg':(L+correction)%360,'apsis_deg':A,'manda_deg':correction}
    def manda_correction(self,mean,apsis,body):
        if body not in ('Sun','Moon'):raise ValueError('luminary required')
        anomaly=(mean-apsis)%360
        if self.manda_witness is None:
            s=sin(radians(anomaly))
            return -degrees(asin(((14 if body=='Sun' else 32)-abs(s)/3)*s/360))
        jy=e.sine_sample(str(anomaly),self.manda_witness)['jya']
        ep=Q(14 if body=='Sun' else 32)-abs(jy)/e.RADIUS/3
        return -float(e.inverse_sine_jya(jy*ep/360,self.manda_witness)['principal_arc_degrees'])
    def speed(self,t,body,h=Q(1,500)):
        t=Q(t);h=Q(h)
        if h<=0:raise ValueError('positive finite difference step required')
        if body=='Rahu':return float(RATES[body])
        a,b=[self.corrected(t+i*h,body)['longitude_deg'] for i in (-1,1)]
        return ((b-a+180)%360-180)/(2*float(h))
    def traditional_speed(self,t,body):
        """Opt-in II.47–49 luminary daily motion; does not alter phase roots."""
        if body not in ('Sun','Moon') or self.manda_witness is None:
            raise ValueError('Sun or Moon and explicit manda jyā witness required')
        from . import luminary_motion
        p=self.reduced(Q(t))
        return float(luminary_motion.luminary_traditional_motion(
            body.upper(),p[body],p[body+'.apsis'],self.manda_witness)['traditional_arcmin_per_day'])/60
    def ayana(self,t):
        x=self.reduced(Q(t))['Ayana.argument'];return .3*(90-abs((x+90)%360-180))
    def unwrapped_phase_local(self,t,ref):
        # Subtract the integral number of turns at the session start exactly.
        mean=(t-EPOCH)*(RATES['Moon']-RATES['Sun'])
        return float(mean-ref)+self.corrected(t,'Moon')['manda_deg']-self.corrected(t,'Sun')['manda_deg']

class Session:
    def __init__(self,start,end,latitude_witness=None,*,manda_witness=None):
        self.start,self.end=rational(start),rational(end)
        self.lo,self.hi=sorted((self.start,self.end))
        if not 0<self.hi-self.lo<=366:raise ValueError('distinct endpoints, at most 366 nominal days')
        # Bound rational day arguments to historically useful range and avoid
        # unsupported float-magnitude regimes in root/contact callbacks.
        if max(abs(self.lo),abs(self.hi))>10_000_000:raise ValueError('nominal date outside supported numeric window')
        self.core=Core(latitude_witness,manda_witness=manda_witness)
        self.e=SimpleNamespace(profile=PROFILE,native_core=lambda:self.core)
    def events(self,kind):
        if kind not in ('NEW_MOON','FULL_MOON'):raise ValueError('syzygy stream only')
        shift=0 if kind=='NEW_MOON' else 180
        base=360*((self.lo-EPOCH)*(RATES['Moon']-RATES['Sun'])//360)+shift
        def f(x):return self.core.unwrapped_phase_local(self.lo+Q(str(x)),base)
        end=float(self.hi-self.lo);grid=[i/4 for i in range(int(end*4)+1)]
        if grid[-1]<end:grid.append(end)
        diag.event('phase.search.start',logging.DEBUG,axis=AXIS,kind=kind,
                   window_days=end,samples=len(grid),nominal_start=str(self.lo),nominal_end=str(self.hi))
        values=[f(x) for x in grid]
        if any(a>=b for a,b in zip(values,values[1:])):
            diag.event('phase.search.limit',logging.DEBUG,kind=kind,reason='nonmonotone_sampled_phase',axis=AXIS)
            return {'status':'UNKNOWN','reason':'nonmonotone sampled phase stream','events':[]}
        out=[]
        for i in range(1,len(grid)):
            for k in range(floor(values[i-1]/360)+1,floor(values[i]/360)+1):
                x=brentq(lambda t:f(t)-k*360,grid[i-1],grid[i],xtol=1e-10)
                root=self.lo+Q(str(x))
                if not self.lo<root<=self.hi:continue
                residual=f(x)-k*360
                out.append({'jd':root,'phase_residual_deg':residual})
                if diag.LOG.isEnabledFor(logging.DEBUG):
                    # Observability must not turn a valid calculation into an
                    # error if a custom core does not support diagnostics.
                    try:
                        phases=self.core.reduced(root)
                        sun=self.core.corrected(root,'Sun');moon=self.core.corrected(root,'Moon')
                        diag.event('phase.root',logging.DEBUG,axis=AXIS,kind=kind,
                            jd_nominal=str(root),epoch_jd_nominal=str(EPOCH),
                            sun_mean_deg=phases['Sun'],moon_mean_deg=phases['Moon'],
                            sun_apsis_deg=phases['Sun.apsis'],moon_apsis_deg=phases['Moon.apsis'],
                            lunar_node_deg=phases['Rahu'],sun_manda_deg=sun['manda_deg'],
                            moon_manda_deg=moon['manda_deg'],sun_true_deg=sun['longitude_deg'],
                            moon_true_deg=moon['longitude_deg'],phase_residual_deg=residual,
                            manda_witness=self.core.manda_witness or 'CONTINUOUS_BASELINE')
                    except Exception as exc:
                        diag.event('phase.instrumentation_limit',logging.DEBUG,kind=kind,error=type(exc).__name__)
        diag.event('phase.search.done',logging.DEBUG,axis=AXIS,kind=kind,roots=len(out),
                   samples=len(grid),window_days=end,ownership='(low,high]')
        return {'status':'COMPUTED','ownership':'(low,high]','events':list(reversed(out)) if self.start>self.end else out,
                'qualification':'quarter-day brackets, sampled monotonicity, nominal model root; not observation.'}

def _axis(axis):
    if axis!=AXIS:raise ValueError('R94_NOMINAL_JD explicitly required; no cross-profile clock conversion')

def _observer(observer):
    if not isinstance(observer,dict) or set(observer)!={'latitude','longitude','model'}:
        raise ValueError('observer must declare latitude, longitude, model')
    if any(isinstance(observer[k],bool) or not isfinite(float(observer[k])) for k in ('latitude','longitude')):
        raise ValueError('finite observer coordinates required')
    return Observer(float(observer['latitude']),float(observer['longitude']),observer['model'])

def syzygies(start,end,axis,kind,*,manda_witness=None):
    _axis(axis)
    result=Session(start,end,manda_witness=manda_witness).events(kind)
    if manda_witness is not None:result['manda_witness']=manda_witness
    return result

def eclipse_pipeline(start,end,axis,observer=None,*,latitude_witness=None,manda_witness=None,**options):
    _axis(axis);session=Session(start,end,latitude_witness,manda_witness=manda_witness)
    obs=None if observer is None else _observer(observer)
    result={'axis':AXIS,'native_profile':PROFILE,'source_result':pipeline.source_eclipse_pipeline(session,obs,**options)}
    if latitude_witness is not None:result['latitude_witness']=latitude_witness
    if manda_witness is not None:result['manda_witness']=manda_witness
    return result

def parallax_rule(rule_id,mid,axis,observer,*,latitude_witness=None,manda_witness=None,**options):
    _axis(axis);t=rational(mid)
    if abs(t)>10_000_000:raise ValueError('nominal date outside supported numeric window')
    if rule_id not in ('SS-P08','SS-P12','SS-P13'):raise ValueError('unsupported callback rule')
    result={'axis':AXIS,'native_profile':PROFILE,'source_result':v.SOURCE_RULES[rule_id](Core(latitude_witness,manda_witness=manda_witness),t,_observer(observer),**options)}
    if latitude_witness is not None:result['latitude_witness']=latitude_witness
    if manda_witness is not None:result['manda_witness']=manda_witness
    return result

def lunar_window_audit(mid,axis,*,latitude_witness=None,manda_witness=None,
                       motion_mode='DERIVATIVE',half_window_ghatika=15.,sample_step_ghatika=5/24):
    """Opt-in IV.20 window search; a source opposition is required as input."""
    from ss_recovered import lunar_window
    _axis(axis);t=rational(mid)
    if abs(t)>10_000_000:raise ValueError('nominal date outside supported numeric window')
    if motion_mode not in ('DERIVATIVE','SS_II_47_49'):raise ValueError('unsupported source daily motion')
    core=Core(latitude_witness,manda_witness=manda_witness)
    sun=core.corrected(t,'Sun')['longitude_deg'];moon=core.corrected(t,'Moon')['longitude_deg']
    residual=(moon-sun-180+180)%360-180
    if abs(residual)>1e-5:raise ValueError('mid must be a source true opposition')
    node=core.corrected(t,'Rahu')['longitude_deg']
    speed=core.traditional_speed if motion_mode=='SS_II_47_49' else core.speed
    vs,vm=(speed(t,b) for b in ('Sun','Moon'))
    if not 0<vs<vm:raise ValueError('positive ordered source motions required')
    ds=iv.corrected_diameter(iv.SUN_D,vs,float(RATES['Sun']))
    dm=iv.lunar_angular_diameter(iv.corrected_diameter(iv.MOON_D,vm,float(RATES['Moon'])))
    shadow=iv.shadow_diameter(ds,vm,float(RATES['Moon']))
    if shadow['status']!='COMPUTED':raise ValueError('positive source umbra required')
    latitude=iv.linear_motion_latitude(moon,node,vm,-core.speed(t,'Rahu'),witness=latitude_witness)
    data=lunar_window.search(dm,shadow['diameter_arcmin'],(vm-vs)*60,latitude,
                             half_window_ghatika=half_window_ghatika,sample_step_ghatika=sample_step_ghatika)
    diag.event('eclipse.iv_window',logging.DEBUG,mid_nominal=str(t),motion_mode=motion_mode,
               latitude_witness=latitude_witness or 'CONTINUOUS_BASELINE',phase_residual_deg=residual,
               moon_diameter_arcmin=dm,shadow_diameter_arcmin=shadow['diameter_arcmin'],
               outer_contacts=len(data['outer_contact_offsets_ghatika']),
               inner_contacts=len(data['inner_totality_offsets_ghatika']),minimum=data['minimum'])
    return {'axis':axis,'mid_nominal_jd':str(t),'source_phase_residual_deg':residual,
            'motion_mode':motion_mode,'latitude_witness':latitude_witness,
            'moon_diameter_arcmin':dm,'shadow_diameter_arcmin':shadow['diameter_arcmin'],
            'relative_motion_arcmin_per_day':(vm-vs)*60,'window':data,
            'qualification':'Opt-in IV.20 sampled window; no observer, visibility, global-exclusion or observational certificate.'}

def burgess_1860_replay(*,boundary='STRICT_PRINTED'):
    """Opt-in historical replay; strict mode rejects the printed day conflict."""
    from .burgess_1860 import replay
    return replay(boundary=boundary)

def latitude_callback(spec):
    if not isinstance(spec,dict):raise ValueError('latitude model specification required')
    if spec.get('model')=='LINEAR_DAILY_MOTION':
        required={'model','moon_deg','node_deg','moon_daily_deg','node_daily_deg'}
        if not required<=set(spec) or set(spec)-required-{'latitude_witness'}:
            raise ValueError('explicit lunar and signed (retrograde-negative) node daily motions required')
        m,n,vm,vn=(float(spec[k]) for k in ('moon_deg','node_deg','moon_daily_deg','node_daily_deg'))
        if not all(map(isfinite,(m,n,vm,vn))) or vm<=0 or vn>0:raise ValueError('positive lunar and nonpositive signed node rate required')
        witness=spec.get('latitude_witness')
        if witness is not None and witness not in e.TABLES:raise ValueError('unknown lunar latitude jyā witness')
        diag.event('eclipse.latitude_provider',logging.DEBUG,model='LINEAR_DAILY_MOTION',
                   latitude_witness=witness or 'CONTINUOUS_BASELINE')
        return lambda h:iv.lunar_latitude_arcmin(m+h*vm/60,n+h*vn/60,witness=witness) if abs(h)<=120 else None
    if spec.get('model')=='R94_CORRECTED_LUMINARIES':
        required={'model','axis','mid'}
        if not required<=set(spec) or set(spec)-required-{'manda_witness','latitude_witness'}:
            raise ValueError('explicit R94 day axis and midpoint required')
        _axis(spec['axis']);t=rational(spec['mid']);c=Core(spec.get('latitude_witness'),manda_witness=spec.get('manda_witness'))
        if abs(t)>10_000_000:raise ValueError('nominal date outside supported numeric window')
        diag.event('eclipse.latitude_provider',logging.DEBUG,model='R94_CORRECTED_LUMINARIES',
                   latitude_witness=c.latitude_witness or 'CONTINUOUS_BASELINE',
                   manda_witness=c.manda_witness or 'CONTINUOUS_BASELINE')
        def lat(h):
            if abs(h)>120:return None
            at=t+Q(str(h))/60
            return iv.lunar_latitude_for_core(c,c.corrected(at,'Moon')['longitude_deg'],c.corrected(at,'Rahu')['longitude_deg'])
        return lat
    raise ValueError('supported explicit lunar latitude model required')

def duration_rule(rule_id,latitude_provider,**args):
    if rule_id not in ('SS-E11','SS-E14'):raise ValueError('unsupported callback rule')
    result=iv.SOURCE_RULES[rule_id](latitude_at_offset_ghatika=latitude_callback(latitude_provider),**args)
    if diag.LOG.isEnabledFor(logging.DEBUG):
        branches={key:{'status':value.get('status'),'iterations':value.get('iterations')}
                  for key,value in result.items() if isinstance(value,dict) and 'status' in value}
        diag.event('eclipse.duration.result',logging.DEBUG,rule=rule_id,status=result.get('status'),branches=branches)
    return result

OPERATORS={f.__name__:f for f in (syzygies,eclipse_pipeline,parallax_rule,duration_rule,lunar_window_audit,burgess_1860_replay)}
