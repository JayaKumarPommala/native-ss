import datetime as dt, json, csv, logging, math
from pathlib import Path
from itertools import product
import numpy as np
from scipy.optimize import minimize_scalar
from native_model import Native, EPOCH, D, wrap, mod

# User's input; no target date used as a seed.
TARGETS={'Sun':98.1833,'Moon':205.7500,'Mercury':120.0833,'Venus':132.2167,'Mars':102.6667,'Jupiter':83.4833,'Saturn':345.0167}
NAMES=list(TARGETS); TARGET=np.array(list(TARGETS.values()))
START=dt.datetime(500,1,1); END=dt.datetime(2026,12,26)
LAT=17.3850; LON=78.4867; EPS=23.43577; REF_LON=75.78; IST=5.5
# Native origin interpreted as local mean midnight at its reference meridian.
# Gregorian civil date labels throughout, fixed UTC+05:30 extrapolated before IST adoption.
def datetime_to_native(d):
    jd=d.toordinal()+1721424.5+(d.hour+d.minute/60+d.second/3600+d.microsecond/3.6e9-IST)/24
    return jd-(EPOCH-.5)+REF_LON/360
def native_to_datetime(t):
    delta=t+(EPOCH-.5)-REF_LON/360-1721424.5+IST/24
    return dt.datetime(1,1,1)+dt.timedelta(days=delta-1)
def positions(m,t,bodies=NAMES):
    a=m.ayana(t)
    return np.stack([mod(m.graha(t,k)+a) for k in bodies],axis=-1)
def residual(m,t):
    a=m.ayana(t)
    native=np.stack([m.graha(t,k) for k in NAMES],axis=-1)
    supplied_native=mod(TARGET-np.asarray(a)[...,None])
    return wrap(native-supplied_native)
def score(m,t):
    return float(np.sum(residual(m,t)**2))
def record(m,t,kind):
    p=positions(m,t);r=residual(m,t)
    return dict(numerics=m.numerics,ayana_sign=m.sign,kind=kind,native_day=float(t),local_time=native_to_datetime(t).isoformat(timespec='milliseconds'),rms=float(np.sqrt(np.mean(r*r))),max_abs=float(np.max(abs(r))),ayana=float(m.ayana(t)),positions=dict(zip(NAMES,map(float,p))),residual=dict(zip(NAMES,map(float,r))))
def scan(m):
    a,b=datetime_to_native(START),datetime_to_native(END)
    days=np.linspace(a,b,int(round(b-a))+1)
    pv=positions(m,days); moon=wrap(pv[:,1]-TARGET[1])
    increments=wrap(np.diff(pv[:,1])); assert np.all((increments>0)&(increments<20))
    ix=np.flatnonzero((moon[:-1]<=0)&(moon[1:]>0)&(increments<20))
    l=days[ix].copy();h=days[ix+1].copy()
    for _ in range(40):
        mid=(l+h)/2;x=wrap(positions(m,mid,['Moon'])[:,0]-TARGET[1]);l=np.where(x<0,mid,l);h=np.where(x>=0,mid,h)
    roots=(l+h)/2; roots=roots[roots<b]
    rv=residual(m,roots); assert np.max(abs(rv[:,1]))<1e-7
    s=np.sum(rv**2,axis=1); ranking=np.argsort(s)
    best=record(m,roots[ranking[0]],'moon_exact')
    logging.info('%s %s date samples=%d moon roots=%d max root error %.9g best=%s rms=%.6f',m.numerics,m.sign,len(days),len(roots),np.max(abs(rv[:,1])),best['local_time'],best['rms'])
    # Joint optimization: any improvement on the Moon-root upper bound must have
    # each absolute residual <= sqrt(SSE_best). Conservative day-neighbor allowances
    # for all grahas, verified sampled speeds; preserve all eligible daily segments.
    radius=math.sqrt(s[ranking[0]])
    speed=np.array([3.,20.,8.,8.,5.,3.,3.]);sp=np.abs(wrap(np.diff(pv,axis=0)))
    logging.info('max daily angular displacements %s; guard %s',sp.max(axis=0),speed)
    assert np.all(sp<=speed)
    pr=np.abs(wrap(pv-TARGET))
    # left endpoint of each one-day segment; conservative margin 1 day.
    eligible=np.all(pr[:-1]<=radius+speed+1e-8,axis=1)
    idx=np.flatnonzero(eligible)
    fits=[]
    for i in idx:
        lo,hi=days[i],days[i+1]
        # Partition into eight subintervals and minimize each, retaining endpoints.
        # This avoids assuming a whole day is unimodal near a table kink.
        g=np.linspace(lo,hi,9);sv=np.sum(residual(m,g)**2,axis=1)
        top=int(np.argmin(sv));fits.append((float(sv[top]),float(g[top])))
        for j in range(8):
            # Conservative lower bound using residual at either endpoint and rate guard.
            p0=np.abs(residual(m,g[j]));p1=np.abs(residual(m,g[j+1]))
            lower=np.maximum(0,np.maximum(p0,p1)-speed*(g[j+1]-g[j]))
            if np.sum(lower**2)>radius**2+1e-7:continue
            x=minimize_scalar(lambda off:score(m,g[j]+off),bounds=(0,g[j+1]-g[j]),method='bounded',options={'xatol':1e-10})
            fits.append((float(x.fun),float(g[j]+x.x)))
    fits=sorted(fits);jbest=record(m,fits[0][1],'joint_fit') if fits else best
    logging.info('joint candidate days=%d minimized points=%d best=%s rms=%.6f',len(idx),len(fits),jbest['local_time'],jbest['rms'])
    records=[record(m,roots[i],'moon_exact') for i in ranking[:20]]
    # Archive every Moon root, not only winners.
    return dict(numerics=m.numerics,ayana_sign=m.sign,sampled_dates=len(days),moon_roots=len(roots),max_lunar_root_error=float(np.max(abs(rv[:,1]))),max_daily_displacement=list(map(float,sp.max(axis=0))),joint_candidate_days=len(idx),moon_best=best,joint_best=jbest,top20=records),roots,rv
def zodiac(d):
    signs=['Aries','Taurus','Gemini','Cancer','Leo','Virgo','Libra','Scorpio','Sagittarius','Capricorn','Aquarius','Pisces']
    return signs[int(d//30)],float(d%30)
STARS={'Regulus':((10,8,22.3),(11,58,2),1)}
def chart(m,t):
    ep=math.radians(EPS);ay=float(m.ayana(t))
    b=['Sun','Moon','Mars','Mercury','Jupiter','Venus','Saturn','Rahu','Ketu']
    grahas=[]
    naks=['Ashvini','Bharani','Krittika','Rohini','Mrigashirsha','Ardra','Punarvasu','Pushya','Ashlesha','Magha','Purva Phalguni','Uttara Phalguni','Hasta','Chitra','Svati','Vishakha','Anuradha','Jyeshtha','Mula','Purva Ashadha','Uttara Ashadha','Shravana','Dhanishtha','Shatabhisha','Purva Bhadrapada','Uttara Bhadrapada','Revati']
    def nak(d):
        index=int(d/(40/3));return naks[index],int((d%(40/3))/(10/3))+1
    for k in b:
        s=float(m.graha(t,k));p=float(mod(s+ay));v=float(wrap(m.graha(t+.0005,k)+m.ayana(t+.0005)-m.graha(t-.0005,k)-m.ayana(t-.0005))/.001)
        grahas.append(dict(body=k,tropical=p,nirayana=s,tropical_sign=zodiac(p)[0],degree_in_sign=zodiac(p)[1],nakshatra=nak(s)[0],pada=nak(s)[1],motion_deg_day=v))
    theta=float(mod(m.mean(t,'Sun')+ay+180+360*np.remainder(t,1)+LON-REF_LON));th=math.radians(theta);phi=math.radians(LAT)
    X=math.cos(phi)*math.cos(th);Y=math.cos(phi)*math.sin(th)*math.cos(ep)+math.sin(phi)*math.sin(ep)
    asc=float(mod(math.degrees(math.atan2(X,-Y))));mc=float(mod(math.degrees(math.atan2(math.sin(th)/math.cos(ep),math.cos(th)))))
    ascsid=float(mod(asc-ay));lag_sign=int(asc//30)
    for g in grahas:g['whole_sign_house']=(int(g['tropical']//30)-lag_sign)%12+1
    # No proper motion supplied. Use native ayana difference from assumed J2000 reference
    # in fixed-obliquity ecliptic frame, not modern precession.
    j2000=datetime_to_native(dt.datetime(2000,1,1,17,30))
    delta=float(wrap(ay-m.ayana(j2000))); stars=[]
    for name,(rs,ds,sgn) in STARS.items():
        ra=math.radians((rs[0]+rs[1]/60+rs[2]/3600)*15);dec=math.radians(sgn*(ds[0]+ds[1]/60+ds[2]/3600))
        x,y,z=math.cos(dec)*math.cos(ra),math.cos(dec)*math.sin(ra),math.sin(dec)
        ecl_lon=math.atan2(y*math.cos(ep)+z*math.sin(ep),x);beta=math.asin(z*math.cos(ep)-y*math.sin(ep))
        l=ecl_lon+math.radians(delta);x,y,z=math.cos(beta)*math.cos(l),math.cos(beta)*math.sin(l),math.sin(beta)
        r=float(mod(math.degrees(math.atan2(y*math.cos(ep)-z*math.sin(ep),x))));dd=math.degrees(math.asin(y*math.sin(ep)+z*math.cos(ep)))
        stars.append(dict(name=name,tropical_longitude=float(mod(math.degrees(l))),ecliptic_latitude=math.degrees(beta),ra_deg=r,dec_deg=dd))
    s=grahas[0]['nirayana'];mo=grahas[1]['nirayana'];phase=float(mod(mo-s));yo=float(mod(mo+s))
    local=native_to_datetime(t);utc=local-dt.timedelta(hours=IST)
    return dict(local_ist=local.isoformat(timespec='milliseconds'),utc=utc.isoformat(timespec='milliseconds'),weekday=local.strftime('%A'),latitude=LAT,longitude=LON,obliquity_deg=EPS,ayana=ay,ascendant_tropical=asc,ascendant_nirayana=ascsid,ascendant_nakshatra=nak(ascsid),MC_tropical=mc,local_sidereal_hours=theta/15,planets=grahas,stars=stars,star_native_precession_deg=delta,phase=phase,tithi=int(phase//12)+1,karana_half_tithi_index=int(phase//6)+1,yoga_index=int(yo/(40/3))+1,yoga_longitude=yo,moon_nakshatra=nak(mo))
def main():
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(message)s',handlers=[logging.StreamHandler(),logging.FileHandler('reverse_scan.log',mode='w')])
    summaries=[]
    with open('moon_roots.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['numerics','ayana_sign','native_day','local_ISO_IST','rms_deg',*['residual_'+k for k in NAMES]])
        for num,sg in product(['table','smooth'],[1,-1]):
            m=Native(num,sg);res,roots,rv=scan(m);summaries.append(res)
            w.writerows([num,sg,float(t),native_to_datetime(t).isoformat(timespec='milliseconds'),float(np.sqrt(np.mean(r*r))),*map(float,r)] for t,r in zip(roots,rv))
    best_moon=min((x['moon_best'] for x in summaries if x['numerics']=='table'),key=lambda r:r['rms'])
    best_joint=min((x['joint_best'] for x in summaries if x['numerics']=='table'),key=lambda r:r['rms'])
    out=dict(input=TARGETS,scan_start=START.isoformat(),scan_end_exclusive=END.isoformat(),model='Native SS V3 dated kernel, unmodified graha rates, both native ayana signs, fixed supplied obliquity for horizon and star transformation',calendar='proleptic Gregorian; fixed UTC+05:30; epoch local mean midnight reference longitude 75.78E',exact_moon_primary=best_moon,joint_fit_secondary=best_joint,branches=summaries,moon_chart=chart(Native(best_moon['numerics'],best_moon['ayana_sign']),best_moon['native_day']),joint_chart=chart(Native(best_joint['numerics'],best_joint['ayana_sign']),best_joint['native_day']))
    Path('reverse_results.json').write_text(json.dumps(out,indent=2));logging.info('DONE')
if __name__=='__main__':main()
