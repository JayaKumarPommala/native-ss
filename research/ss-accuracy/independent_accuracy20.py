"""Generate independent chapter, kinematic, event, and evidence-boundary ledgers."""
import csv,json,sys,random
from collections import defaultdict,Counter
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
import mpmath as mp

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'optimized'))
import independent_ss_reference as ref
import reference_chapters20 as rc
from ss_accuracy import kinematics20 as k,events20 as e,ss_only as s,ss_v5 as v5,ss_v6 as v6,ss_v7 as v7,source_rules as sr,exact
W={'GRETIL_NUMBER_WORDS':'V4_DECLARED','RANGANATHA_RECURRENCE':'UNVE_R94_DECLARED'}
def m(x):return x if isinstance(x,mp.mpf) else ref.m(x)
def write(name,rows):
    with (ROOT/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n");w.writeheader();w.writerows(rows)

def chapter_checks():
    rows=[]
    def check(ch,verse,op,expected,actual,tol='1e-48'):
        err=abs(m(expected)-m(actual))
        rows.append(dict(chapter=ch,verse=verse,operation=op,error=str(mp.nstr(err,12)),tolerance=tol,status='PASS' if err<=mp.mpf(tol) else 'FAIL'))
        if err>mp.mpf(tol):raise AssertionError((ch,op,expected,actual,err))
    for w,ww in W.items():
      for t in [0,F(1811981),F(1872000),F(1872268*8+1,8),F(1873000)]:
        for b in ref.BODIES:
            x=ref.state(t,b,ww);z=s.planet_state(t,b,w,motion_radius='TRIJYA')
            check(1,'I.29–58',b+' mean phase',x[2],z['mean_state']['mean_longitude_deg'])
            check(2,'II.29–57',b+' longitude',x[0],z['true_longitude_deg'])
            check(2,'II.56–57',b+' latitude',x[1],z['latitude_arcmin'])
        for lat in [-75,-40,0,23,52,75]:
          for first in ['ADD','SUBTRACT']:
            z=e.horizon_day(t,lat,w,first_correction=first)
            d=rc.declination(t,ww,first)
            check(3,'III.9–10', 'ayanamsa',rc.ayana(t,first),z['ayanamsa_deg'])
            check(3,'II.28; III.9–10','declination',d,z['declination_deg'])
            check(3,'II.60–63; III.33–36','daylight',rc.daylight(lat,d,ww),z['solar_day_prana'])
            check(12,'XII.45–67','night complement',21600-rc.daylight(lat,d,ww),z['night_prana'])
            sh=rc.shadow(lat,d,ww)
            if sh is not None:check(3,'III.33–36','noon shadow',sh,z['noon_shadow']['shadow_angula_approx'])
      for S,M in [(0,0),(350,10),(5,359),(180,0),(30,42),(F(40,3),F(80,3))]:
        z=exact.panchanga_angles(S,M);rates={'nakshatra':790,'tithi':730,'yoga':850,'karana':730}
        angles={'nakshatra':F(M)%360,'tithi':F(M-S)%360,'yoga':F(M+S)%360,'karana':F(M-S)%360}
        sizes={'nakshatra':F(40,3),'tithi':F(12),'yoga':F(40,3),'karana':F(6)}
        end=exact.panchanga_linear_end(S,M,60,790)
        for name,a in angles.items():
            size=sizes[name];key=name+'_index_zero_based' if name!='karana' else 'karana_half_tithi_index_zero_based'
            check(2,'II.64–69',name+' index',a//size,z[key])
            check(2,'II.64–69',name+' linear time',60*(size-a%size)*60/rates[name],end['next_boundary_nadi'][name])
      for vs,vm in [(59,790),(60,720),(61,840),(63,770)]:
        a,b,c=rc.diameters(vs,vm);z=s.diameters(vs,vm)
        for field,x,y in [('solar diameter',a,z['sun_arcmin']),('lunar diameter',b,z['moon_arcmin']),('umbra',c,z['shadow']['diameter_arcmin'])]:
            check(4,'IV.1–5',field,x,y)
        for k0 in [-3438,-500,0,700,3438]:
          for rule in ['MEAN_MOTION','DIVIDE_70','MULTIPLY_49']:
            z=v5.parallax_tabular(123,77,k0,vm-vs,w,latitude_rule=rule)
            l,n=rc.parallax(123,77,k0,vm-vs,ww,rule)
            check(5,'V.7–12','lambana',l,(z['lambana_ghatika_lower']+z['lambana_ghatika_upper'])/2)
            check(5,'V.10–12','avanati',n,z['avanati_arcmin'])
      for pts in [((0,3),(4,0),(0,-3)),((-3,4),(5,0),(0,-5)),((1,1),(4,2),(2,6))]:
        center,rad=rc.circle(pts);z=v5.projection_path(*pts)
        for i in range(2):check(6,'VI.14–22','matsya center',center[i],z['center'][i])
        check(6,'VI.14–22','matsya radius',rad,(z['radius']['lower']+z['radius']['upper'])/2)
      for a,b,v,u in [(350,10,60,20),(42,52,-10,20),(80,80,12,10),(355,2,50,-5)]:
        z=s.conjunction(a,b,v,u);d=(F(b-a)+180)%360-180
        check(7,'VII.2–6','linear conjunction',60*d/F(v-u),z['signed_days'])
        check(7,'VII.2–6','common longitude',(F(a)+d*F(v,v-u))%360,z['common_longitude_deg'])
      for n,v in [(0,48),(3,57),(8,14),(20,40),(26,79)]:
        z=s.star_dhruvaka(n,v)
        check(8,'VIII.1','dhruvaka',(F(40,3)*n+F(v,6))%360,z['polar_longitude_deg'])
      table=s.rising_times(0,w)['rising_prana']
      for body,a,rate,h in [('MARS',80,20,'EAST'),('JUPITER',120,5,'WEST'),('VENUS',110,80,'WEST'),('MOON',130,790,'WEST')]:
        z=s.heliacal(body,100,a,a,60,rate,table,horizon=h,reference='SUNRISE' if h=='EAST' else 'SUNSET')
        check(9,'IX.2–11','ascensional elongation',rc.heliacal_time(100,a,table,h),z['time_degrees'])
      for angle in [0,25,179,180,181,270,359]:
        kind,width=rc.lunar_portion(angle,12);z=s.moon_bright(angle,12)
        assert kind==z['portion_kind'];check(10,'X.9,14–15','bright/dark drawing width',width,z['portion_width_digits'])
      for S,M,phase in [(100,115,'WAXING'),(100,150,'WAXING'),(100,290,'WANING'),(100,330,'WANING')]:
        z=s.moon_rise_set(S,M,60,790,table,phase=phase)
        assert z['status']=='COMPUTED'
        t=z['offset_prana'];a=(F(S)+180+F(60)*t/1296000)%360;b=(F(M)+(180 if phase=='WAXING' else 0)+F(790)*t/1296000)%360
        expected=(b-a)%360*60 if phase=='WAXING' and a//30==b//30 else (rc.rising_time(b,table)-rc.rising_time(a,table))%21600
        check(10,'X.2–5','moon horizon fixed-point residual',expected,t,'1e-8')
      for args in [(20,15,23,15),(-5,10,-30,18),(0,0,0,12)]:
        x,r=rc.moon_horn(*args,ww);z=s.horn(*args,w)
        check(10,'X.6–8','horn base',x,z['signed_base_angula'])
        check(10,'X.6–8','horn hypotenuse',r,z['hypotenuse_angula_approx'])
      for a,b,v,u in [(30,32,60,790),(28,36,55,720),(34,30,62,840)]:
        z=s.pata_duration(100,a,b,v,u)
        check(11,'XI.14–15','pata half duration',rc.pata_half(a,b,v,u),z['half_days'])
      for l in [-90,-40,0,40,90]:
        check(12,'XII.42–44','pole altitude',l,sr.pole(l)['north_pole_altitude_deg'])
      for l in [0,30,60,90]:
        z=v6.armillary_construction(60,l,w,additional_declinations={'SAPTARSI':40,'BRAHMA':60})
        for c in z['zodiac_day_circles']:
            off,rad=rc.ring(60,c['declination_deg'],ww)
            check(13,'XIII.3–15','ring offset',off,c['signed_axis_offset_angula'])
            check(13,'XIII.3–15','ring radius',rad,(c['radius_angula']['lower']+c['radius_angula']['upper'])/2)
      for count in [0,1,30,60,120]:
        z=v7.kapalaka_calibration(count)
        check(13,'XIII.23','water clock fraction',F(count,60),z['elapsed_declared_day'])
        check(13,'XIII.23','sidereal to civil native ratio',F(count,60)*F(ref.CIVIL,1582237828),z['elapsed_mean_civil_days'])
      for i,x in enumerate(sr.sadasiti()['four_named_boundary_degrees'],1):
        check(14,'XIV.4–5','86-degree boundary',rc.solar_boundary(i),x)
      for d,v in [(30,60),(32,59),(28,63)]:
        check(14,'XIV.11','solar disc ingress duration',F(60*d,v),sr.punyakala(d,v)['total_nadi'])
    return rows

def motion_checks():
    rows=[];rng=random.Random(20001)
    points=[F(i*1873000,127) for i in range(128)]+[F(1872000+i*5) for i in range(147)]+[F(rng.randrange(1873000*24),24) for _ in range(64)]
    for w,ww in W.items():
      for b in ref.BODIES:
        err=[];mismatch=[0,0,0]
        for t in points:
            z=k.longitude_motion(t,b,w);d=m(z['right_arcmin_day'])
            h=F(1,1000000)
            # Independent one-sided second-order secants are valid also at exact knots.
            L=ref.state(t,b,ww)[0]
            def fd(side):
                a=ref.diff(ref.state(t+side*h,b,ww)[0],L)
                c=ref.diff(ref.state(t+side*2*h,b,ww)[0],L)
                return (4*a-c)*60/(side*2*m(h))
            er=max(abs(fd(1)-d),abs(fd(-1)-m(z['left_arcmin_day'])));err.append(float(er))
            assert er<mp.mpf('1e-8'),(w,b,t,er)
            for i,key in enumerate(['traditional_trijya_arcmin_day','traditional_ranganatha_cosine_arcmin_day']):
                mismatch[i]+=(d<0)!=(z[key]<0)
            if z['commutation']:mismatch[2]+=(d<0)!=(z['commutation']['state']=='RETROGRADE')
        rows.append(dict(witness=w,body=b,samples=len(points),max_derivative_difference_arcmin_day=max(err),
            trijya_sign_mismatch=mismatch[0],ranganatha_cosine_sign_mismatch=mismatch[1],commutation_sign_mismatch=mismatch[2] if b in ref.SIGHRA else 'N/A'))
    return rows

def crossing_checks():
    rows=[]
    for w,ww in W.items():
      for kind in ['SYZYGY','TITHI','KARANA','YOGA','NAKSHATRA','SOLAR_SIGN','CONJUNCTION','OPPOSITION']:
        args={'first_body':'MARS','second_body':'SUN'} if kind in ('CONJUNCTION','OPPOSITION') else {}
        z=e.phase_crossings(1872000,1872035 if not args else 1872450,w,kind=kind,step_days='1',**args)
        for g in z['events']:
            lo,hi=g['day_lower'],g['day_upper'];target=m(g['target_deg'])
            f=lambda t:ref.diff((ref.state(t,'MOON',ww)[0]+ref.state(t,'SUN',ww)[0])%360 if kind=='YOGA' else rc.angles(t,ww,z['first_body'],z['second_body']),target)
            a,b=f(lo),f(hi);eps=mp.mpf('1e-48')
            assert a*b<=0 or min(abs(a),abs(b))<eps,(kind,lo,a,b)
            rows.append(dict(witness=w,kind=kind,target_deg=str(g['target_deg']),day=float(g['day']),
                bracket_days=float(hi-lo),independent_lower_deg=float(a),independent_upper_deg=float(b),status='PASS'))
      # The Mars case includes two smooth zeros and one discontinuous transition.
      z=e.station_crossings(1872265,1872272,'MARS',w)
      for g in z['events']:
        a,b=g['day_lower'],g['day_upper']
        # One-sided independent secants outside the very narrow bracket.
        h=F(1,10**7)
        left=ref.velocity(a-2*h,'MARS',ww,h);right=ref.velocity(b+2*h,'MARS',ww,h)
        assert left*right<0,(g,left,right)
        rows.append(dict(witness=w,kind=g['classification'],target_deg='',day=float(g['day']),bracket_days=float(b-a),
            independent_lower_deg=float(left),independent_upper_deg=float(right),status='PASS'))
    return rows

def contact_checks():
    rows=[]
    fixtures=[('LUNAR',(100,280,280,60,790,-3),{}),
              ('LUNAR',(100,280,287,60,790,-3),{}),
              ('LUNAR',(100,280,300,60,790,-3),{}),
              ('SOLAR',(100,100,100,60,790,-3),dict(reference_deg=100,reference_motion_deg_day=0,signed_drkksepa_jya=0,mean_relative_arcmin_day=720,latitude_rule='DIVIDE_70')),
              ('SOLAR',(100,100,100,63,720,-3),dict(reference_deg=80,reference_motion_deg_day=1,signed_drkksepa_jya=70,mean_relative_arcmin_day=720,latitude_rule='DIVIDE_70'))]
    for w,ww in W.items():
      for i,(kind,p,kw) in enumerate(fixtures):
        z=e.anchored_contacts(1872000,*p,w,kind=kind,**kw)
        S,M,N,vs,vm,vn=p;A,B,U=rc.diameters(vs,vm)
        a,b=(B,U) if kind=='LUNAR' else (A,B)
        if not z['contacts']:
            # Explicit independent sampled exclusion, not a proof of no event.
            assert all(rc.contact_residual(F(j,288),p+tuple(kw.values()),ww,(a+b)/2,kind)>0 for j in range(-144,145))
            rows.append(dict(witness=w,fixture=i,kind=kind,level='NO_CONTACTS_IN_WINDOW',direction='',day='',bracket_days='',lower_residual='',upper_residual='',status='PASS'))
        for c in z['contacts']:
            r=(a+b)/2 if c['level']=='EXTERNAL' else abs(a-b)/2
            lo,hi=c['day_lower']-1872000,c['day_upper']-1872000
            x,y=(rc.contact_residual(h,p+tuple(kw.values()),ww,r,kind) for h in (lo,hi))
            assert x*y<=0 or min(abs(x),abs(y))<mp.mpf('1e-45'),(c,x,y)
            rows.append(dict(witness=w,fixture=i,kind=kind,level=c['level'],direction=c['direction'],day=float(c['day']),bracket_days=float(hi-lo),lower_residual=float(x),upper_residual=float(y),status='PASS'))
    return rows

def native_event_checks():
    rows=[]
    for w,ww in W.items():
      for kind in ('LUNAR','SOLAR'):
        out=e.native_eclipse_candidates(1872000,1872365,w,kind=kind)
        for z in out['events']:
            sy=z['syzygy'];a,b=sy['day_lower'],sy['day_upper'];target=m(sy['target_deg'])
            f=lambda t:ref.diff(rc.angles(t,ww,'MOON','SUN'),target)
            assert f(a)*f(b)<=0 or min(abs(f(a)),abs(f(b)))<mp.mpf('1e-48')
            cs=z['local_source_contact_diagnostic'];n=0
            if cs:
                rates=z['source_rates_arcmin_day'];args=(z['sun_deg'],z['moon_anchor_deg'],z['node_deg'],rates['sun'],rates['moon'],rates['node'])
                A,B,U=rc.diameters(rates['sun'],rates['moon'])
                for c in cs['contacts']:
                    r=(B+U)/2 if c['level']=='EXTERNAL' else abs(B-U)/2
                    x,y=(rc.contact_residual(v-sy['day'],args,ww,r,'LUNAR') for v in (c['day_lower'],c['day_upper']))
                    assert x*y<=0 or min(abs(x),abs(y))<mp.mpf('1e-45')
                    n+=1
            rows.append(dict(witness=w,kind=kind,day=float(sy['day']),middle_clearance_arcmin=float(z['geocentric_middle_clearance_arcmin']),
                alignment_adjustment_arcsec=float(z['longitude_alignment_adjustment_deg']*3600),independent_contact_brackets=n,
                scope='SOURCE_LUNAR_CONTACTS' if cs else 'SOLAR_GEOCENTRIC_SCREEN_ONLY'))
      # XI.1–2,6–15: independently verify equality and family on actual native events.
      out=s.mahapata(1872000,1872060,w,first_correction='ADD',motion_radius='TRIJYA',branch_window_deg=90,secondary_equator_window_deg='9/2',step_days='1/4')
      for z in out['events']:
        t=z['elapsed_day'];sl=ref.state(t,'SUN',ww)[0]+rc.ayana(t,'ADD');ml,mb,*_=ref.state(t,'MOON',ww);ml+=rc.ayana(t,'ADD')
        ds=ref.inv(1397*ref.jy(sl,ww)/ref.R,ww);dm=ref.inv(1397*ref.jy(ml,ww)/ref.R,ww)+mb/60
        assert abs(ds-z['declination_relation']*dm)<mp.mpf('1e-8')
        rows.append(dict(witness=w,kind='MAHAPATA',day=float(t),middle_clearance_arcmin='',alignment_adjustment_arcsec='',
            independent_contact_brackets=0,scope=z['kind']+' '+z['branch_role']))
    return rows

def main():
    chapters=chapter_checks();write('CHAPTER_REFERENCE_20.csv',chapters);print('chapters',len(chapters),flush=True)
    motion=motion_checks();write('MOTION_REFERENCE_20.csv',motion);print('motion',sum(x['samples'] for x in motion),flush=True)
    crossings=crossing_checks();write('EVENT_REFERENCE_20.csv',crossings);print('events',len(crossings),flush=True)
    contacts=contact_checks();write('CONTACT_REFERENCE_20.csv',contacts);print('contact rows',len(contacts),flush=True)
    native=native_event_checks();write('NATIVE_EVENTS_20.csv',native);print('native events',len(native),flush=True)
    counts=Counter(x['chapter'] for x in chapters)
    result=dict(chapter_reference_assertions=len(chapters),by_chapter=dict(sorted(counts.items())),motion_samples=sum(x['samples'] for x in motion),max_derivative_error_arcmin_day=max(x['max_derivative_difference_arcmin_day'] for x in motion),event_crossings=len(crossings),contact_rows=len(contacts),native_events=len(native),empirical_observations=0,qualifier='Independent source arithmetic and sampled kinematic/event brackets only.')
    (ROOT/'SUMMARY_20.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
