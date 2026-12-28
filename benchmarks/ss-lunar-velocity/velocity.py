"""SS trajectory and independent velocity projections. No external ephemeris."""
from bisect import bisect_left
import cmath
import math

from diagnostics import event, main, require, stage
from ss_accuracy import lunar_phases as ph, lunar_resampling as rs, manda_karna as mk, ss_only as ss
import displacement as prev
from jya_cells import cell,STEP

R = float(mk.R)
HI, LO = (float(v)/360 for v in mk.rules.MP['MOON'])
LAT = math.radians(mk.rules.BETA['MOON']/60)
MEAN, SUN, APSE, NODE = map(math.radians,mk.rates('REPOSITORY'))
FREQ = dict(M=MEAN-APSE,E=MEAN-2*SUN+APSE)
TABLE = mk.exact.TABLES[ss.wkey(mk.TABLE)]


def sine(x,tab,*,side=None):
    """Normalized jyā and local slope per radian. Knots use a one-sided slope."""
    u = cell(x)
    if u.is_integer():
        # At extrema follow the same sign as II.49. Else take the interval
        # beginning at the folded sine index, as in exact.sine_sample.
        if side is None:
            side = 1 if u%48<=24 else -1
        k = int(u)
        def sample(index):
            t = index%48
            return (1 if index%96<48 else -1)*tab[min(t,48-t)]
        value = sample(k)
        slope = side*(sample(k+side)-value)
        return math.copysign(abs(value)/R,value or side*slope),slope/(R*STEP)
    sign = 1 if u<48 else -1
    u %= 48
    t = min(u,48-u)
    i = min(23,int(t))
    delta = tab[i+1]-tab[i]
    return sign*(tab[i]+delta*(t-i))/R, sign*(1 if u<24 else -1)*delta/(R*STEP)


def curve(m,tab=TABLE):
    """Log K/R + i manda arc, then its derivative with respect to M, in radians."""
    # Both components must use the same one-sided derivative of the anomaly.
    u = cell(math.pi-m)
    side = 1 if u%48<=24 else -1
    j,dj = sine(math.pi-m,tab,side=side)
    k,dk = sine(1.5*math.pi-m,tab,side=side)
    rho = HI-(HI-LO)*abs(j)
    drho = (HI-LO)*math.copysign(1,j)*dj
    b,x = rho*j,1+rho*k
    db,dx = drho*j-rho*dj,drho*k-rho*dk
    q = x*x+b*b
    y = abs(b)*R
    require(q>0 and y<=R,'TRIANGLE_DOMAIN',m=m)
    # inverse_sine_jya assigns equality to the lower interval. Allow for
    # roundoff in the unreduced angle propagated into the scaled ordinate.
    upper = bisect_left(tab,y)
    guard = max(8*math.ulp(R*HI),4*math.ulp(m)*R*HI)
    if upper>1 and y-tab[upper-1]<=guard:
        upper -= 1
        y = tab[upper]
    i = max(0,upper-1)
    slope = STEP/(tab[i+1]-tab[i])
    arc = math.copysign(i*STEP+(y-tab[i])*slope,b)
    return complex(.5*math.log(q),arc),complex((x*dx+b*db)/q,R*slope*db)


def segments(tab):
    # Split also where the inverse jyā moves from one table interval to another.
    cuts = [i*STEP for i in range(97)]
    for threshold in tab[1:]:
        if threshold>=LO*R:
            break
        lo,hi = 0.,math.pi/2
        for _ in range(52):
            t = (lo+hi)/2
            j = sine(t,tab)[0]
            if (HI-(HI-LO)*j)*j*R<threshold:
                lo = t
            else:
                hi = t
        t = (lo+hi)/2
        cuts.extend((t,math.pi-t,math.pi+t,math.tau-t))
    return sorted(cuts)


def independent(tab=TABLE,parts=8):
    """Two-point Gauss integration on each smooth piece, repeated on finer grids."""
    require(type(parts) is int and parts>0,'BAD_SUBDIVISION')
    cuts = segments(tab)
    p = n = vp = vn = 0j
    for left,right in zip(cuts,cuts[1:]):
        h = (right-left)/(2*parts)
        for i in range(parts):
            for offset in (-1/math.sqrt(3),1/math.sqrt(3)):
                m = left+(2*i+1+offset)*h
                z,dz = curve(m,tab)
                u = cmath.exp(1j*m)*h/math.tau
                p += z*u.conjugate()
                n += z*u
                vp += dz*u.conjugate()/1j
                vn += dz*u/(-1j)
    err = max(abs(vp-p),abs(vn-n))
    require(err<1e-9,'RATE_INTEGRAL',error=err)
    # E = 2D - M. Averaging the velocity first over independent elongations.
    solar = sum(cmath.exp(2j*math.tau*i/96) for i in range(96))/96
    ep = -vn*solar.conjugate()*FREQ['M']/FREQ['E']
    en = -vp*solar*FREQ['M']/FREQ['E']
    require(max(abs(ep),abs(en))<1e-14,'EVECTION_LEAK')
    return dict(points=2*parts*(len(cuts)-1),position=prev.pack(p,n),
                velocity=prev.pack(vp,vn),evection=prev.pack(ep,en),error=err)


def components(log_r,radial,lon_rate,beta,lat_rate):
    """All three velocity components divided by distance, radians/day or 1/day."""
    require(all(map(math.isfinite,(log_r,radial,lon_rate,beta,lat_rate))) and
            lon_rate>0 and abs(beta)<math.pi/2,'INVALID_VELOCITY')
    east = lon_rate*math.cos(beta)
    sky = math.hypot(east,lat_rate)
    path = math.hypot(sky,radial)
    # log r = inverse + latitude + radial_projection + path_speed.
    inverse = math.log(MEAN/lon_rate)
    lat = math.log(lon_rate/sky)
    tilt = math.log(sky/path)
    speed = log_r+math.log(path/MEAN)
    require(abs(inverse+lat+tilt+speed-log_r)<1e-12,'SPEED_IDENTITY')
    return inverse,lat,tilt,speed,radial/path


def clocks(jd):
    t = jd-ph.AXIS+ph.ep.KALI_DAYS
    l,s,a,node = (math.radians(rate*t%360) for rate in (ph.L,ph.S,ph.A,ph.N))
    m = l-a-math.pi
    return l,node,m,2*(l-s)-m


def native(jd):
    l,node,m,e = clocks(jd)
    z,slope = curve(m)
    dz = slope*FREQ['M']
    lon_rate = MEAN+dz.imag
    j,dj = sine(l+z.imag-node,TABLE)
    return m,e,z,dz,components(z.real,dz.real,lon_rate,LAT*j,LAT*dj*(lon_rate-NODE))


def spectrum(rows,step):
    """Hann projections on evenly spaced dates. Correct for the window derivative."""
    count = len(rows)
    require(count>=4 and step>0,'INVALID_WINDOW')
    w = [math.sin(math.pi*i/(count-1))**2 for i in range(count)]
    dw = [math.pi*math.sin(math.tau*i/(count-1))/((count-1)*step) for i in range(count)]
    norm = math.fsum(w)
    center = sum(v*r[2] for r,v in zip(rows,w))/norm
    out = dict(samples=count,peak_radial_fraction=max(abs(r[4][4]) for r in rows))
    for index,key in enumerate(('M','E')):
        angles = [r[index] for r in rows]
        pos = prev.modes([r[2] for r in rows],angles,True)
        p = n = 0j
        for r,t,weight,gradient in zip(rows,angles,w,dw):
            value = weight*r[3]+gradient*(r[2]-center)
            u = cmath.exp(1j*t)
            p += value*u.conjugate()
            n += value*u
        vel = p/(1j*FREQ[key]*norm),n/(-1j*FREQ[key]*norm)
        def harmonic(values):
            return 2*prev.modes(values,angles,True)[0]
        terms = [harmonic([r[4][i] for r in rows]) for i in range(4)]
        observed = pos[0]+pos[1].conjugate()
        require(abs(sum(terms)-observed)<1e-12,'HARMONIC_IDENTITY',clock=key)
        out[key] = dict(position=prev.pack(*pos),velocity=prev.pack(*vel),
            rate_error=max(abs(a-b) for a,b in zip(pos,vel)),
            inverse_gap=abs(observed-terms[0]),latitude_term=abs(terms[1]),
            radial_term=abs(terms[2]),path_speed_term=abs(terms[3]),
            projection_term=abs(terms[1]+terms[2]),
            constant_path_log_range=abs(sum(terms[:3])))
    return out


def predict():
    grids,windows = {},{}
    for witness in ss.WITNESSES:
        tab = mk.exact.TABLES[ss.wkey(witness)]
        with stage('independent',witness=witness):
            grids[witness] = {str(i):independent(tab,i) for i in (4,8,16)}
            event('RATE_CHECK',witness=witness,error=grids[witness]['16']['error'])
    for year in rs.YEARS:
        with stage('dated',year=year):
            dates = [jd for jd,_ in rs.grid(year)]
            step = dates[1]-dates[0]
            require(all(b-a==step for a,b in zip(dates,dates[1:])),'IRREGULAR_DATES')
            r = windows[str(year)] = spectrum([native(jd) for jd in dates],float(step))
            event('DATED',year=year,samples=r['samples'],rate_error_M=r['M']['rate_error'],
                  rate_error_E=r['E']['rate_error'])
    return dict(grids=grids,windows=windows,historical_amplitudes=None)


if __name__=='__main__':
    main(predict)
