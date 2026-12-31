import json, math, statistics, datetime, os
from fractions import Fraction
import swisseph as s
from ss_accuracy import r94_workflows as r, observational_intersections as o
from ss_recovered import ss_source_eclipse_rules as iv
s.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH', '/tmp/ss-swiss-eph'));F=s.FLG_SWIEPH|s.FLG_SPEED|s.FLG_NONUT;W='UNVE_R94_DECLARED'
def calc(t,b):
 x,f=s.calc_ut(t,b,F)
 if not f & s.FLG_SWIEPH: raise RuntimeError('Swiss file unavailable at '+str(t))
 return x
def wrap(x):return (x+180)%360-180
t=float(r.EPOCH);sun=calc(t,s.SUN);moon=calc(t,s.MOON)
a={'jd_nominal_ut':str(r.EPOCH),'moon_minus_sun_deg':wrap(moon[0]-sun[0]),'moon_latitude_arcmin':moon[1]*60,'latitude_direction':'ASCENDING' if moon[4]>0 else 'DESCENDING','source':'Swiss Ephemeris ecliptic of date','input_kind':'EPHEMERIS_REFERENCE'}
i=o._initialize(a,'RANGANATHA_RECURRENCE',manda_witness=W);print('anchor',json.dumps({'swiss_sun':sun,'swiss_moon':moon,'initialization':i},default=str))
c=o._AnchoredCore(W,i['moon_mean_phase_offset_deg'],i['lunar_node_phase_offset_deg'],manda_witness=W)
for y in (1800,1900,*range(2000,2027)):
 vals=[];bs=[]
 for d in range(0,361,24):
  jd=s.julday(y,1,1,12)+d;su=calc(jd,s.SUN);mo=calc(jd,s.MOON);p=c.reduced(Fraction(str(jd)));ss=c.corrected(Fraction(str(jd)),'Sun');sm=c.corrected(Fraction(str(jd)),'Moon');vals.append(wrap(wrap(sm['longitude_deg']-ss['longitude_deg'])-wrap(mo[0]-su[0])));bs.append(iv.lunar_latitude_for_core(c,sm['longitude_deg'],p['Rahu'])-60*mo[1])
 print(y,'phase_mean',statistics.fmean(vals),'phase_rms',math.sqrt(statistics.fmean(x*x for x in vals)),'beta_rms_arcmin',math.sqrt(statistics.fmean(x*x for x in bs)))
lo=Fraction(str(s.julday(2027,1,1,0)));hi=Fraction(str(s.julday(2028,1,1,0)));session=r.Session(lo,hi,W,manda_witness=W);session.core=c
for kind in ('NEW_MOON','FULL_MOON'):
 for e in session.events(kind)['events']:
  jd=e['jd'];p=c.reduced(jd);sm=c.corrected(jd,'Moon');b=iv.lunar_latitude_for_core(c,sm['longitude_deg'],p['Rahu']);print('2027',kind, str(datetime.datetime(2000,1,1,12)+datetime.timedelta(days=float(jd)-2451545)),round(b,2))
