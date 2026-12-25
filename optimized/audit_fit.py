"""Native blind partial 3-body fit; thresholds are prior test diagnostics.
Lunar interval hard-gate rejection uses conservative analytic derivative bounds
for piecewise-linear jya and smooth versions; no modern planetary ephemeris.
"""
import blind_reverse as b
import numpy as np, json, logging, csv, math, hashlib
from pathlib import Path
from itertools import product
from scipy.optimize import minimize_scalar
from native_model import MP, SP, JYA, ANG, RATE, AC, D, wrap
TOL=.02
RMS=.05
SINE_LIP=max(np.pi/180,float(np.max(np.diff(JYA)/3438/np.diff(ANG))))
AYA_LIP=.3*600*360/D
def inv_lip(zmax):
    # Inv interpolation slopes of all intervals intersecting [0,zmax].
    slopes=np.diff(ANG)/np.diff(JYA/3438)
    assert zmax<1
    return max(180/np.pi/np.sqrt(1-zmax*zmax), float(np.max(slopes[(JYA[:-1]/3438)<=zmax])) )
def mc_lip(k):
    p,q=MP[k]
    return inv_lip(max(p,q)/360)*(max(p,q)+abs(q-p))/360*SINE_LIP
def sc_lip(k):
    p,q=SP[k];rho=max(p,q)/360
    # h >= den >= 1-rho; |num| <=rho; |num/h| <= zmax.
    zmax=rho/np.hypot(rho,1-rho)
    # gradient of num/h has Euclidean norm <=1/h.
    return inv_lip(zmax)*np.sqrt(2)*(max(p,q)+abs(p-q))/360*SINE_LIP/(1-rho)
def bound(k):
    u=RATE[k];av=RATE['MoonA'] if k=='Moon' else 360*AC[k]/(1000*D)
    if k in ('Sun','Moon'):
        cor=mc_lip(k)*(abs(av-u))
        return u+cor+AYA_LIP,u-cor-AYA_LIP
    q=RATE[k+'S'] if k in ('Mercury','Venus') else RATE['Sun']
    sm=mc_lip(k);ss=sc_lip(k)
    v=u+ss*abs(q-u)/2
    z=v+sm*(av+v)/2
    w=u+sm*(av+z)
    return w+ss*(q+w)+AYA_LIP,None
vel=np.array([bound(k)[0] for k in b.NAMES])
lower_moon=bound('Moon')[1]
assert lower_moon>0
def eps(t):
    jd=t+b.EPOCH-.5-b.REF_LON/360
    T=(jd-2451545.)/36525
    return (84381.406+T*(-46.836769+T*(-.0001831+T*(.00200340+T*(-.000000576+T*(-.0000000434))))))/3600
def chart(m,t):
    b.EPS=float(eps(t));c=b.chart(m,t)
    e0=math.radians(84381.406/3600); e=math.radians(b.EPS);d=math.radians(c['star_native_precession_deg'])
    for star in c['stars']:
        rs,ds,sgn=b.STARS[star['name']]
        ra=math.radians(15*(rs[0]+rs[1]/60+rs[2]/3600));dec=math.radians(sgn*(ds[0]+ds[1]/60+ds[2]/3600))
        x,y,z=math.cos(dec)*math.cos(ra),math.cos(dec)*math.sin(ra),math.sin(dec)
        l=math.atan2(y*math.cos(e0)+z*math.sin(e0),x)+d; beta=math.asin(z*math.cos(e0)-y*math.sin(e0))
        x,y,z=math.cos(beta)*math.cos(l),math.cos(beta)*math.sin(l),math.sin(beta)
        star.update(tropical_longitude=float(b.mod(math.degrees(l))),ecliptic_latitude=math.degrees(beta),ra_deg=float(b.mod(math.degrees(math.atan2(y*math.cos(e)-z*math.sin(e),x)))),dec_deg=math.degrees(math.asin(y*math.sin(e)+z*math.cos(e))))
    return c
def lunar_root(m,roots,target):
    half=.004
    lo=roots-half;hi=roots+half
    def d(t):return wrap(b.positions(m,t,['Moon'])[:,0]-target)
    assert np.all(d(lo)<0) and np.all(d(hi)>0)
    for _ in range(40):
        mid=(lo+hi)/2
        cond=d(mid)<0;lo=np.where(cond,mid,lo);hi=np.where(cond,hi,mid)
    out=(lo+hi)/2
    assert np.max(np.abs(d(out)))<1e-7
    return out
def main():
    logging.basicConfig(level=logging.INFO,format='%(message)s',handlers=[logging.StreamHandler(),logging.FileHandler('audit_fit.log','w')])
    logging.info('Analytic upper speed bounds deg/day %s; Moon lower %.8f',dict(zip(b.NAMES,vel)),lower_moon)
    res=[];s0=b.datetime_to_native(b.START);s1=b.datetime_to_native(b.END);total=0
    with open('moon_roots_and_bounds.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['numerics','ayana_sign','native_day','local_ISO_IST','rms_deg','lunar_band_start_IST','lunar_band_end_IST','rms_lower_bound','hard_gate_possible',*['residual_'+x for x in b.NAMES]])
        for num,sg in product(['table','smooth'],[-1,1]):
            m=b.Native(num,sg);r,roots,rv=b.scan(m);total+=len(roots)
            end_r=b.residual(m,np.array([s0,s1]));assert np.all(abs(end_r[:,1])>TOL)
            lo=lunar_root(m,roots,b.TARGET[1]-TOL);hi=lunar_root(m,roots,b.TARGET[1]+TOL)
            assert np.all((lo<roots)&(roots<hi)&(lo>=s0)&(hi<s1))
            half=np.maximum(roots-lo,hi-roots)+1e-8
            lb=np.maximum(0,np.abs(rv)-half[:,None]*vel)
            low_rms=np.sqrt(np.mean(lb**2,axis=1));possible=np.all(lb<=TOL+1e-9,axis=1)
            assert not np.any(possible), 'refine surviving hard gate intervals'
            # Check nearest fit constrained to Moon tolerance. Only intervals that
            # could improve an existing upper bound by analytic Lipschitz lower bound.
            root_rms=np.sqrt(np.mean(rv**2,axis=1));i=np.argmin(root_rms);best=b.record(m,roots[i],'lunar_band_best')
            for i in np.flatnonzero(low_rms<=best['rms']+1e-10):
                h=hi[i]-lo[i];g=np.linspace(lo[i],hi[i],9)
                for x in (lo[i],hi[i],roots[i]):
                    q=b.record(m,x,'lunar_band_best')
                    if q['rms']<best['rms']:best=q
                for j in range(8):
                    x=minimize_scalar(lambda off:b.score(m,g[j]+off),bounds=(0,g[j+1]-g[j]),method='bounded',options={'xatol':1e-11})
                    q=b.record(m,g[j]+x.x,'lunar_band_best')
                    if q['rms']<best['rms']:best=q
            r.update(hard_gate_possible_count=int(possible.sum()),rms_gate_possible_count=int(np.sum(low_rms<=RMS)),min_band_rms_lower_bound=float(low_rms.min()),max_lunar_band_width_minutes=float(((hi-lo)*1440).max()),lunar_band_best=best);res.append(r)
            logging.info('%s %s hard gate possible=%d RMS gate possible=%d minimum RMS lower bound=%f lunar-band fit=%s',num,sg,possible.sum(),r['rms_gate_possible_count'],low_rms.min(),best)
            w.writerows([num,sg,float(t),b.native_to_datetime(float(t)).isoformat(timespec='milliseconds'),float(rr),b.native_to_datetime(float(l)).isoformat(timespec='milliseconds'),b.native_to_datetime(float(h)).isoformat(timespec='milliseconds'),float(lb),bool(p),*map(float,q)] for t,rr,l,h,lb,p,q in zip(roots,root_rms,lo,hi,low_rms,possible,rv))
    table=[r for r in res if r['numerics']=='table'];best=min((r['moon_best'] for r in table),key=lambda x:x['rms']);joint=min((r['joint_best'] for r in table),key=lambda x:x['rms']);band=min((r['lunar_band_best'] for r in table),key=lambda x:x['rms'])
    out=dict(status='REJECTED',reason='No feasible seven-body interval at prior diagnostic gate',input=b.TARGETS,unsupported_bodies=['Uranus','Neptune','Pluto','Lilith'],tolerance_note='User omitted thresholds; prior 0.02-degree per-body and 0.05-degree RMS used for diagnostic comparison only.',per_body_tol_deg=TOL,rms_gate_deg=RMS,moon_roots=total,analytic_speed_upper_deg_day=dict(zip(b.NAMES,map(float,vel))),analytic_moon_lower_deg_day=lower_moon,branches=res,moon_exact_primary=best,lunar_band_best=band,joint_best_diagnostic=joint,moon_chart=chart(b.Native(best['numerics'],best['ayana_sign']),best['native_day']),lunar_band_chart=chart(b.Native(band['numerics'],band['ayana_sign']),band['native_day']),native_kernel_hash=hashlib.sha256(Path('native_model.py').read_bytes()).hexdigest(),stellar_method='J2000 to candidate date using native ayana delta, mean obliquity of date, no proper motion; no observed epoch direction',calendar='proleptic Gregorian, fixed UTC+05:30, native Ujjain-origin convention')
    Path('results.json').write_text(json.dumps(out,indent=2))
    logging.info('DONE moon exact %s | joint diagnostic %s',best,joint)
if __name__=='__main__':main()
