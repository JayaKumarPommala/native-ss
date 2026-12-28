"""II.47–49 treated as a local rate. No Swiss dependency or fitted scale."""
from collections import Counter
import cmath
import logging
import math

from diagnostics import event,main,require,stage
import displacement as prev
from jya_cells import cell,STEP
from ss_accuracy import gati, lunar_axes, lunar_resampling as rs, manda_karna as mk, ss_only as ss

H,L = [float(p)/360 for p in mk.rules.MP['MOON']]
R = float(mk.R)
C = lunar_axes.CIRCUITS['moon']
TABLE = mk.exact.TABLES[ss.wkey(mk.TABLE)]
N,S,A,_ = map(math.radians,mk.rates('REPOSITORY'))
W = N-A
FREQ = {'M':W,'E':N-2*S+A}


def _terms(m,tab=TABLE,w=W):
    """Integral, local rate, and the current scaled jyā expressed as an arc in radians."""
    require(math.isfinite(m) and 0<w<N,'BAD_RATE_INPUT',m=str(m),w=str(w))
    t = cell(math.pi-m)
    u = t%48
    folded = min(u,48-u)
    i = min(23,int(folded))
    delta = tab[i+1]-tab[i]
    j = (tab[i]+delta*(folded-i))/R
    rho = H-(H-L)*j
    excess = (1 if 24<=t<72 else -1)*w*delta*rho/225
    # Within each cell dJ/dM is constant. Integrate the changing circumference.
    arc = (1 if t<48 else -1)*math.pi*R/10800*j*(H-(H-L)*j/2)
    require(N+excess>0,'NONDIRECT_LUNAR_RATE',m=m)
    scaled = (1 if t<48 else -1)*math.pi*R/10800*j*rho
    return arc,excess,scaled


def local(m,tab=TABLE,w=W):
    return _terms(m,tab,w)[:2]


def commentary(m,tab=TABLE,w=W):
    """II.49 sensitivity check using the scaled sine in arcminutes on each date."""
    return _terms(m+w,tab,w)[2]-_terms(m,tab,w)[2]


def forward(m,tab=TABLE,w=W):
    return local(m+w,tab,w)[0]-local(m,tab,w)[0]


def quadrature(parts,tab=TABLE,w=W):
    # The one-day difference changes interval both at a knot and one day before it.
    require(isinstance(parts,int) and parts>0,'BAD_GRID')
    knots = sorted({k*STEP for k in range(97)} |
                   {(i*STEP+shift)%math.tau for i in range(96) for shift in (-w,-w/2,w/2)})
    for a,b in zip(knots,knots[1:]):
        h = (b-a)/(2*parts)
        for i in range(parts):
            for d in (-1/math.sqrt(3),1/math.sqrt(3)):
                yield a+h*(2*i+1+d),h/math.tau


def derive(tab=TABLE,w=W,parts=4):
    sums = {s:[0j]*6 for s in (1,-1)}
    avg = sq_forward = sq_center = sq_change = 0.
    for m,weight in quadrature(parts,tab,w):
        f,rate,scaled = _terms(m,tab,w)
        change = commentary(m,tab,w)
        day = forward(m,tab,w)
        avg += weight*rate
        sq_change += weight*(change-day)**2
        sq_forward += weight*(day-rate)**2
        sq_center += weight*(forward(m-w/2,tab,w)-rate)**2
        for s,(a,b,c,d,g,h) in sums.items():
            u = weight*cmath.exp(-1j*s*m)
            sums[s] = [a+rate*u,b+day*u,c+1j*f*u,d-math.log1p(rate/N)*u,g+change*u,h+1j*scaled*u]
    def pair(kind):
        out = []
        for s in (1,-1):
            a,b,c,d,g,h = sums[s]
            out.append({'local':a/(s*w),'forward':1j*b/(cmath.exp(1j*s*w)-1),
                        'integrated':c,'inverse_trial':c+d,'scaled':h,
                        'commentary':1j*g/(cmath.exp(1j*s*w)-1)}[kind])
        return prev.pack(*out)
    result = {k:pair(k) for k in ('local','forward','integrated','inverse_trial','scaled','commentary')}
    err = max(abs(complex(*result[k][s])-complex(*result['integrated'][s]))
              for k in ('local','forward') for s in ('positive','negative'))
    err = max(err,*(abs(complex(*result['commentary'][s])-complex(*result['scaled'][s]))
                    for s in ('positive','negative')))
    require(err<1e-8 and abs(avg)<1e-12,'INTEGRAL_MISMATCH',error=err,mean=avg)
    # Average over elongation independently. E=2D−M reverses the anomaly sign.
    alpha = sum(cmath.exp(2j*math.tau*i/96) for i in range(96))/96
    e = prev.pack(sums[-1][0]*alpha.conjugate()/FREQ['E'],-sums[1][0]*alpha/FREQ['E'])
    require(max(e['positive_size'],e['negative_size'])<1e-14,'LEAK')
    return dict(**result,evection=e,mean_excess=avg,max_error=err,
                speed_amplitude_deg_day=math.degrees(2*abs(sums[1][0])),
                apparent_phase_lead_deg=math.degrees(cmath.phase(sums[1][1]/sums[1][0])),
                daily_attenuation=abs(sums[1][1]/sums[1][0]),
                commentary_day_amplitude_deg=math.degrees(2*abs(sums[1][4])),
                commentary_gap_rms_arcmin_day=60*math.degrees(math.sqrt(sq_change)),
                start_rms_arcmin_day=60*math.degrees(math.sqrt(sq_forward)),
                midpoint_rms_arcmin_day=60*math.degrees(math.sqrt(sq_center)))


def audit(tab=TABLE,w=W):
    # Both limiting speeds at every table knot. Linear interpolation within a cell.
    values, jumps = [],[]
    for i in range(96):
        m = i*STEP
        def rate(x):
            return N+local(x,tab,w)[1]
        left = 2*rate(m-STEP/4)-rate(m-STEP/2)
        right = 2*rate(m+STEP/4)-rate(m+STEP/2)
        jumps.append((abs(right-left),m,abs(N/right-N/left)))
        values.extend([left,right])
    counts = {}
    for h in (1.,.5):
        counter = Counter()
        for i in range(960):
            m = math.tau*(i+.5)/960
            label,reason = gati.classify(*map(str,(rate(m-h*w),rate(m),rate(m+h*w),N)))
            counter[label or reason] += 1
        counts[str(h)] = dict(counter)
    return dict(rate_deg_day=[math.degrees(x) for x in (min(values),max(values))],
                on_mean_circle_yojana_day=[x*C/math.tau for x in (min(values),max(values))],
                max_step_arcmin_day=math.degrees(max(jumps)[0])*60,
                inverse_radius_jump=max(x[2] for x in jumps),classes=counts)


def spectral(samples,angles):
    def amplitude(series):
        return math.degrees(2*abs(prev.modes(series,angles,True)[0]))
    return dict(local_deg_day=amplitude([r[0] for r in samples]),
                day_deg_day=amplitude([r[1] for r in samples]),
                mean_circle=prev.pack(*prev.modes([1j*r[2] for r in samples],angles,True)))


def dated(year):
    angles = {'M':[],'E':[]}
    rows = []
    for jd,d in rs.grid(year):
        m,elong,_,e = prev.at_date(jd)
        require(elong==d,'DATE_MISMATCH',year=year)
        m = math.radians(m)
        f,rate = local(m)
        rows.append((rate,forward(m),f))
        angles['M'].append(m)
        angles['E'].append(math.radians(e))
    return dict(samples=len(rows),**{k:spectral(rows,x) for k,x in angles.items()})


def predict():
    variants,windows = {},{}
    for witness in ss.WITNESSES:
        tab = mk.exact.TABLES[ss.wkey(witness)]
        for profile in mk.COUNTS:
            l,_,a,_ = mk.rates(profile)
            w = math.radians(l-a)
            with stage('phase',witness=witness,profile=profile):
                results = {str(k):derive(tab,w,k) for k in (2,4,8)}
                limits = audit(tab,w)
                variants[witness+'_'+profile] = dict(limits=limits,grids=results)
                event('TABLE_STEP',logging.WARNING,witness=witness,profile=profile,
                      arcmin_day=limits['max_step_arcmin_day'],inverse_jump=limits['inverse_radius_jump'])
    for year in rs.YEARS:
        with stage('window',year=year):
            windows[str(year)] = dated(year)
    return dict(variants=variants,windows=windows,mean_yojana_day=C*N/math.tau,
                historical_amplitudes=None,instantaneous_distance_law=None)


if __name__=='__main__':
    main(predict)
