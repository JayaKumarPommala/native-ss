"""SS lunar geometry. A projection onto the solar axis, never an orbital correction."""
from fractions import Fraction as Q
import math

from . import epoch_rules as ep, lunar_phases as ph, manda_karna as mk, planet_rules as rules
from . import ss_only as ss


def native(jd,witness=mk.TABLE):
    """True ecliptic longitudes, signed lunar latitude and relative distance K/R."""
    day = ep.elapsed_day(jd,"R94_NOMINAL_JD")
    t = ep.KALI_DAYS+day
    sun = ep.phase_from_creation("SUN",t)
    apogee = ep.phase_from_creation("SUN_APSIS",t)
    eq = rules.correction("SUN","MANDA",sun,apogee,ss.wkey(witness))["equation_deg"]
    moon = mk.state(day,"REPOSITORY",witness)
    return tuple(map(float,(moon["longitude_deg"],moon["latitude_arcmin"]/60,
                            (sun+eq)%360,moon["karna"]/mk.R)))


def components(lon,lat,sun,r):
    """Cartesian components in the ecliptic basis turned to the solar longitude."""
    if not all(map(math.isfinite,(lon,lat,sun,r))) or r<=0 or abs(lat)>=90:
        raise ValueError("expected finite lunar direction, solar longitude and positive radius")
    psi,b = math.radians(lon-sun),math.radians(lat)
    h = r*math.cos(b)
    return h*math.cos(psi),h*math.sin(psi),r*math.sin(b)


def inverse(x,y,z,sun):
    """Use both signed directions. A squared separation by itself is insufficient."""
    if not all(map(math.isfinite,(x,y,z,sun))) or not math.hypot(x,y):
        raise ValueError("undefined solar-frame direction")
    return ((sun+math.degrees(math.atan2(y,x)))%360,
            math.degrees(math.atan2(z,math.hypot(x,y))),math.hypot(x,y,z))


def factors(n,witness=mk.TABLE):
    """Independent phase averages on the SS table. No epoch or ephemeris input."""
    if type(n) is not int or n<96 or n%96:
        raise ValueError("use a positive multiple of the 96 jyā intervals")
    m,delta,weight,vertical = [],[],[],[]
    alternate,tab_vertical,tab_horizontal = [],[],[]
    for j in range(n):
        angle = Q(360*j,n)
        g = mk.geometry(180-angle,witness)
        m.append(math.radians(angle))
        delta.append(math.radians(g["manda_deg"]))
        weight.append(float((g["karna"]/mk.R)**2))
        alternate.append(float((g["fixed_sine_karna"]/mk.R)**2))
        lat = rules.latitude_from_stage("MOON",angle,0,ss.wkey(witness))
        vertical.append(math.sin(math.radians(lat["latitude_arcmin"]/60))**2)
        tab_vertical.append(float(ss.jy(lat["latitude_arcmin"]/60,witness)/mk.R)**2)
        tab_horizontal.append(float(ss.jy(angle,witness)/mk.R)**2)
    return m,delta,weight,vertical,alternate,tab_vertical,tab_horizontal


def derive(n=960,witness=mk.TABLE):
    """Signed cosine coefficients of squared transverse distance / mean r²."""
    m,delta,weight,vertical,alternate,tab_vertical,tab_horizontal = factors(n,witness)
    norm = math.fsum(weight)
    def second(values):
        return 2*math.fsum(v*math.cos(2*u) for v,u in zip(values,m))/n

    def experiment(weights=weight,angle=True,heights=vertical,h2=-0.5):
        y0 = math.fsum(heights)/n
        def side(sign):
            total = math.fsum(w*math.cos((2*f if angle else 0)+sign*a)
                              for a,f,w in zip(m,delta,weights))
            return h2*(1-y0)*total/math.fsum(weights)
        return dict(evection_phase=side(1),opposite_phase=side(-1),
                    solar_node_phase=-h2*second(heights)/2)

    check = mk.matched("REPOSITORY",witness)
    return dict(samples_per_circle=n,mean_squared_radius=norm/n,
                projected=dict(full=experiment(),constant_radius=experiment(weights=[1.]*n),
                               no_manda_angle=experiment(angle=False),
                               no_latitude=experiment(heights=[0.]*n),
                               fixed_sine_karna=experiment(weights=alternate),
                               tabular=experiment(heights=tab_vertical,h2=second(tab_horizontal))),
                intrinsic_deg=dict(evection=check["manda_deg"],
                                   latitude_scale_modulation=check["scale_deg"]))


def measure(samples):
    """Project geometry and angular outputs separately on the unchanged mean SS clock.

    Each record is (JD, lunar longitude, latitude, solar longitude, radius, local pole).
    The caller provides a pole from neighboring directions in the same frame.
    """
    if len(samples)<3:
        raise ValueError("need at least three dates")
    step = samples[1][0]-samples[0][0]
    if step<=0 or any(b[0]-a[0]!=step for a,b in zip(samples,samples[1:])):
        raise ValueError("expected increasing evenly spaced nominal dates")
    norm = math.fsum(r*r for _,_,_,_,r,_ in samples)/len(samples)
    if not norm or not math.isfinite(norm):
        raise ValueError("invalid distance scale")
    recovered,phases,transverse,flat,vertical = [],[],[],[],[]
    errors = [0.,0.,0.]
    for jd,lon,lat,sun,r,tilt in samples:
        x,y,z = components(lon,lat,sun,r)
        a,b,k = inverse(x,y,z,sun)
        for j,err in enumerate(((a-lon+180)%360-180,b-lat,k/r-1)):
            errors[j] = max(errors[j],abs(err))
        recovered.append((jd,a,tilt))
        _,d,m,t = ph.angles(jd)
        phases.append((2*d-m,2*d+m,t))
        transverse.append((y*y+z*z)/norm)
        flat.append(r*r*math.sin(math.radians(lon-sun))**2/norm)
        vertical.append(transverse[-1]-flat[-1])
    if max(errors)>1e-10:
        raise ArithmeticError("solar frame round trip failed")
    # Direct windowed coefficients, including both quadratures. Apply the same
    # weights to all three series so complex addition is preserved.
    n = len(samples)
    weights = [1-math.cos(math.tau*j/(n-1)) for j in range(n)]
    gain = 2/math.fsum(weights)

    def amplitude(values,angles):
        mean = gain/2*math.fsum(v*w for v,w in zip(values,weights))
        def part(fn):
            return gain*math.fsum(w*(v-mean)*fn(math.radians(a))
                                  for w,v,a in zip(weights,values,angles))
        return math.hypot(part(math.cos),part(math.sin))

    def bands(values):
        return dict(zip(("evection_phase","opposite_phase","solar_node_phase"),
                        [amplitude(values,a) for a in zip(*phases)]))
    fit = ph.estimate(recovered,sidebands=True)
    if any(fit[key] is None for key in ("evection","inclination")):
        raise ArithmeticError("unresolved orbital amplitude")
    return dict(samples=n,projected=bands(transverse),flat=bands(flat),
                latitude_contribution=bands(vertical),
                angular_deg={key:fit[key]["amplitude_deg"] for key in ("evection","inclination")},
                roundtrip=dict(longitude_deg=errors[0],latitude_deg=errors[1],relative_radius=errors[2]))
