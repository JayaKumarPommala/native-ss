"""SS-ACCURACY-04: isolated, source-scoped computations. No ICRE dependency.

Exact fractions for linear/source-table operations; explicitly bounded numerical
searches are diagnostics, not proof of all events or observed accuracy.
"""
from fractions import Fraction as Q
from functools import lru_cache
from . import exact as e, epoch_rules as ep, planet_rules as p, source_rules as sr

PROFILE='SS_SOURCE_RULES_V4'
AXIS='KALI_CIVIL_AHARGANA'
# Numeric arrays retained by exact.py; names here identify textual readings,
# rather than implementation projects. The recurrence is verified independently.
WITNESSES={'GRETIL_NUMBER_WORDS':'V4_DECLARED','RANGANATHA_RECURRENCE':'UNVE_R94_DECLARED'}
R=Q(3438)
LANKA=(1670,1795,1935,1935,1795,1670)*2

def q(x):return ep.rational(x)
def wkey(w):
    if w not in WITNESSES:raise ValueError('choose a named SS textual sine witness')
    return WITNESSES[w]
def jy(x,w):return p.sine(x,wkey(w))
def arc(x,w):return p.inv(x,wkey(w))
def wrap(x):return (x+180)%360-180
def tag(ref,**x):return {'verse_ids':ref.split(),**x}
def unknown(reason,**x):return {'status':'UNKNOWN','reason':reason,**x}

def ayanamsa(elapsed_days,*,first_correction):
    """III.9–10: signed triangular libration, no modern precession."""
    if first_correction not in ('ADD','SUBTRACT'):raise ValueError('explicit first quarter correction sign required')
    t=q(elapsed_days);a=(360*t*600/e.CIVIL)%360
    b=90-abs((a+90)%360-180)
    return tag('SS.3.9 SS.3.10',argument_deg=a,signed_bhuja_deg=b,
        ayanamsa_deg=b*Q(3,10)*(1 if first_correction=='ADD' else -1),
        first_correction=first_correction,qualification='Literal libration; sign branch declared, not a physical precession model.')

def phase_state(elapsed_days):
    return ep.phase_state(q(elapsed_days),AXIS)

def planet_state(elapsed_days,body,witness,*,motion_radius):
    out=p.planet_trace(q(elapsed_days),AXIS,body,wkey(witness),motion_radius=motion_radius,_legacy_diagnostic=False)
    out['witness']=witness
    for stage in out['stages'].values():
        if isinstance(stage,dict):stage['witness']=witness
    if body in p.THRESH:
        out['commutation']=station_rule(body,out['stages']['fourth_sighra']['argument_deg'])
        # II.53–54 literal threshold intervals, distinct from bhukti.
        out['threshold_retrograde']=out['commutation']['state']=='RETROGRADE'
    return out

def station_rule(body,commutation_deg):
    if body not in p.THRESH:raise ValueError('five star-planets only')
    a=q(commutation_deg)%360;t=p.THRESH[body]
    return tag('SS.2.53 SS.2.54 SS.2.55',entry_deg=t,exit_deg=360-t,commutation_deg=a,
        state='RETROGRADE' if t<=a<360-t else 'DIRECT',boundary='ENTRY' if a==t else 'EXIT' if a==360-t else None,
        qualification='Literal commutation interval [entry,exit); not the zero of a velocity derivative.')

def motion_classes(motion_arcmin_day):
    v=q(motion_arcmin_day)
    direct=['MANDĀ','MANDATARĀ','SAMĀ','ŚĪGHRATARĀ','ŚĪGHRĀ']
    retro=['VAKRĀ','ATIVAKRĀ','VIKALĀ']
    return tag('SS.2.12 SS.2.13 SS.2.14',classes=retro+direct,
        direction='DIRECT' if v>0 else 'RETROGRADE' if v<0 else 'STATIONARY',
        possible_textual_classes=direct if v>0 else retro if v<0 else [],
        specific_class=None,qualification='Text/commentary names and broad grouping; quantitative subclass boundaries not authenticated.')

def cara(declination_deg,equinoctial_shadow_angula,witness,*,planet_day_prana=21600):
    d,s,n=map(q,(declination_deg,equinoctial_shadow_angula,planet_day_prana))
    if abs(d)>90 or n<=0:raise ValueError('valid declination and day required')
    j=jy(d,witness);r=jy(90-d,witness);earth=j*s/12
    if r==0:return unknown('zero diurnal radius')
    c=earth*R/r
    if abs(c)>R:
        return tag('SS.2.60 SS.2.61 SS.2.62 SS.2.63',status='POLAR_LIMIT',earth_jya=earth,day_radius_jya=r,cara_jya=c,
                   day_prana=n if c>0 else Q(0),night_prana=Q(0) if c>0 else n,
                   qualification='No ordinary horizon intersection; polar classification, not continuation of inverse table.')
    a=arc(c,witness);cp=a*60
    if abs(cp)>n/4:return unknown('source half-day negative on supplied planetary day')
    return tag('SS.2.60 SS.2.61 SS.2.62 SS.2.63',status='COMPUTED',declination_jya=j,day_radius_jya=r,earth_jya=earth,cara_jya=c,
               cara_deg=a,cara_prana=cp,day_prana=n/2+2*cp,night_prana=n/2-2*cp)

def rising_times(equinoctial_shadow_angula,witness):
    """III.44–45 use stated Laṅkā equivalents and II.60–63 cara."""
    cs=[]
    for lon in (30,60,90):
        d=arc(jy(lon,witness)*1397/R,witness)
        c=cara(d,equinoctial_shadow_angula,witness)
        if c['status']!='COMPUTED':return unknown('ordinary local rising table unavailable',boundary_deg=lon)
        cs.append(c['cara_prana'])
    a,b,c=cs;deltas=(a,b-a,c-b)
    first=[Q(x)-y for x,y in zip(LANKA[:3],deltas)]
    second=[Q(x)+y for x,y in zip(LANKA[3:6],reversed(deltas))]
    six=first+second;full=six+six[::-1]
    if min(full)<=0:return unknown('nonpositive local sign rising time')
    assert sum(full)==21600
    return tag('SS.3.42 SS.3.43 SS.3.44 SS.3.45',status='COMPUTED',lanka_rising_prana=LANKA,
               cara_boundary_prana=cs,cara_khanda_prana=deltas,rising_prana=full)

def validate_table(table):
    if not isinstance(table,(list,tuple)) or len(table)!=12:raise ValueError('12 rising times required')
    r=tuple(map(q,table))
    if min(r)<=0 or sum(r)!=21600:raise ValueError('positive rising times summing to 21600 required')
    return r

def oa(lon,r):
    x=q(lon);turn=x//360;x=x%360;i=int(x//30)
    return 21600*turn+sum(r[:i],Q(0))+(x%30)*r[i]/30

def inverse_oa(x,r):
    x=q(x)%21600
    for i,z in enumerate(r):
        if x<z:return 30*i+30*x/z
        x-=z
    raise ArithmeticError('invalid rising table')

def lagna(sun_deg,elapsed_prana,rising_prana):
    r=validate_table(rising_prana);return tag('SS.3.46 SS.3.47 SS.3.48',longitude_deg=inverse_oa(oa(sun_deg,r)+q(elapsed_prana),r))
def madhyalagna(sun_deg,signed_meridian_distance_nadi):
    return tag('SS.3.49',longitude_deg=inverse_oa(oa(sun_deg,LANKA)+q(signed_meridian_distance_nadi)*360,LANKA))

def altitude(day_measure_jya,hour_angle_deg,day_radius_jya,colatitude_jya,witness):
    a,h,d,c=map(q,(day_measure_jya,hour_angle_deg,day_radius_jya,colatitude_jya))
    if not 0<=a<=2*R or not 0<min(d,c)<=max(d,c)<=R:raise ValueError('valid source jyas required')
    vers=R-jy(90+h,witness);alt=(a-vers)*d*c/R**2
    if abs(alt)>R:return unknown('inconsistent source triangle')
    return tag('SS.3.35 SS.3.36',altitude_jya=alt,altitude_deg=arc(alt,witness),above_horizon=alt>0)

def shadow_from_altitude(altitude_jya,*,gnomon_angula=12):
    s,g=map(q,(altitude_jya,gnomon_angula))
    if g<=0 or s>R:raise ValueError('positive gnomon and valid jya required')
    if s<=0:return unknown('no finite above-horizon shadow')
    return tag('SS.3.33 SS.3.34 SS.3.36',hypotenuse_angula=g*R/s,shadow_squared_angula=g*g*(R*R-s*s)/(s*s),
               shadow_angula_approx=g*p.root(R*R-s*s)/s,qualification='Exact squared length; square root rounded to 60 significant digits.')

def noon_shadow(latitude_deg,declination_deg,witness):
    z=q(latitude_deg)-q(declination_deg)
    if abs(q(latitude_deg))>90 or abs(q(declination_deg))>90:raise ValueError('valid latitude/declination required')
    if abs(z)>=90:return unknown('Sun at or below noon horizon')
    return {**shadow_from_altitude(jy(90-z,witness)), 'zenith_distance_deg':abs(z),
            'shadow_direction':'NORTH' if z>0 else 'SOUTH' if z<0 else 'NONE'}

def latitude_from_shadow(signed_equinoctial_shadow_angula,witness):
    s=q(signed_equinoctial_shadow_angula);h=p.root(144+s*s)
    return tag('SS.3.13 SS.3.14',hypotenuse_squared=144+s*s,latitude_deg_approx=arc(s*R/h,witness),
               qualification='Tabular inverse after 60-digit square root approximation.')

def gnomon(shadow_angula,*,height_angula=12):
    s,g=map(q,(shadow_angula,height_angula))
    if s<0 or g<=0:raise ValueError('positive gnomon, nonnegative shadow')
    return tag('SS.3.8',hypotenuse_squared_angula=s*s+g*g,hypotenuse_angula_approx=p.root(s*s+g*g))

def conjunction(first_deg,second_deg,first_motion_arcmin_day,second_motion_arcmin_day):
    """VII.2–6 signed, local branch (nearest angular distance, not nearest event)."""
    a,b,v,u=map(q,(first_deg,second_deg,first_motion_arcmin_day,second_motion_arcmin_day))
    d=wrap(b-a)
    if abs(d)==180:return unknown('ambiguous half-circle branch')
    if v==u:return unknown('equal daily motions; no unique linear meeting',coincident=d==0)
    t=60*d/(v-u);aa=a+t*v/60;bb=b+t*u/60
    assert (aa-bb)%360==0
    return tag('SS.7.2 SS.7.3 SS.7.4 SS.7.5 SS.7.6',status='COMPUTED',
        signed_separation_deg=d,signed_days=t,signed_nadi=t*60,
        event='PAST' if t<0 else 'FUTURE' if t>0 else 'NOW',common_longitude_deg=aa%360,
        first_correction_arcmin=t*v,second_correction_arcmin=t*u,
        divisor_arcmin_day=abs(v-u),qualification='Constant-bhukti source step, not an exact orbital event.')

def drkkarma(longitude_deg,latitude_arcmin,equinoctial_shadow_angula,meridian_distance_nadi,half_day_or_night_nadi,side,declination_plus_90_deg):
    l,b,s,n,h,d=map(q,(longitude_deg,latitude_arcmin,equinoctial_shadow_angula,meridian_distance_nadi,half_day_or_night_nadi,declination_plus_90_deg))
    if side not in ('EAST','WEST') or not 0<=n<=h or h<=0 or abs(d)>90:raise ValueError('explicit source meridian geometry required')
    ak=b*s*n/(12*h)*(1 if side=='WEST' else -1)
    ay=-b*d/60  # products in arcseconds, converted to arcminutes
    return tag('SS.7.7 SS.7.8 SS.7.9 SS.7.10 SS.7.11',aksa_arcmin=ak,ayana_arcmin=ay,corrected_longitude_deg=(l+(ak+ay)/60)%360)

def separation(first_latitude_arcmin,second_latitude_arcmin):
    a,b=map(q,(first_latitude_arcmin,second_latitude_arcmin))
    return tag('SS.7.12',separation_arcmin=abs(a-b))

def star_dhruvaka(elapsed_asterisms,value_tens_arcmin):
    n=e.integer(elapsed_asterisms,'elapsed asterisms');v=q(value_tens_arcmin)
    if not 0<=n<28 or v<0:raise ValueError('elapsed source portions and nonnegative value required')
    return tag('SS.8.1',polar_longitude_deg=((800*n+10*v)/60)%360,unwrapped_arcmin=800*n+10*v)

def star_conjunction(planet_apparent_deg,star_polar_deg,planet_motion_arcmin_day):
    return {**conjunction(planet_apparent_deg,star_polar_deg,planet_motion_arcmin_day,0),
            'verse_ids':['SS.8.14','SS.8.15'],'qualification':'Explicit apparent planet and polar star longitudes; star rate zero.'}

def rohini(longitude_deg,latitude_deg):
    l,b=q(longitude_deg)%360,q(latitude_deg)
    return tag('SS.8.13',source_numeric_predicate=46<=l<47 and b< -2,
        qualification='Seventeenth degree ordinal [46°,47°); cart shape and observed intersection not established.')

LIMITS={'MARS':17,'JUPITER':11,'SATURN':15,'MOON':12} # Moon from X.1–2, not IX.6–8
STAR_GROUPS={
 13:'SVATI AGASTYA MRGAVYADHA CITRA JYESTHA PUNARVASU ABHIJIT BRAHMAHRDAYA',
 14:'HASTA SRAVANA PURVA_PHALGUNI UTTARA_PHALGUNI SRAVISTHA ROHINI MAGHA VISAKHA ASVINI',
 15:'KRTTIKA ANURADHA MULA ASLESA ARDRA PURVA_ASADHA UTTARA_ASADHA',
 21:'BHARANI PUSYA MRGASIRSA',
 17:'PURVA_BHADRAPADA UTTARA_BHADRAPADA REVATI SATABHISA'
}
STAR_LIMITS={name:limit for limit,names in STAR_GROUPS.items() for name in names.split()}
NEVER_LOST={'ABHIJIT','BRAHMAHRDAYA','SVATI','SRAVANA','SRAVISTHA','UTTARA_BHADRAPADA'}

def heliacal(body,sun_deg,body_deg,body_apparent_deg,sun_motion_arcmin_day,body_motion_arcmin_day,rising_prana,*,horizon,reference):
    """IX.2–11, input positions at specified sunrise/sunset, no inferred visibility."""
    r=validate_table(rising_prana);s,b,a,vs,v=map(q,(sun_deg,body_deg,body_apparent_deg,sun_motion_arcmin_day,body_motion_arcmin_day))
    if vs<=0 or horizon not in ('EAST','WEST') or reference!=('SUNRISE' if horizon=='EAST' else 'SUNSET'):
        raise ValueError('explicit local solar horizon and positive solar bhukti required')
    star=body in STAR_LIMITS
    if star:
        if v!=0:raise ValueError('fixed source star has zero bhukti')
        limit=STAR_LIMITS[body];fast=False
    elif body in ('MERCURY','VENUS'):
        if 0<=v<=vs:return unknown('IX.2–3 classify retrograde or swifter than Sun, not this intermediate case')
        fast=v>vs;limit=(14 if fast else 12) if body=='MERCURY' else (10 if fast else 8)
    elif body in LIMITS:
        fast=body=='MOON'
        if fast and v<=vs or not fast and v>=vs:return unknown('source body and motion class inconsistent')
        limit=LIMITS[body]
    else:raise ValueError('unsupported source body or named star')
    separation=wrap(b-s)
    if abs(separation)==180 or (separation<0 and horizon!='EAST') or (separation>0 and horizon!='WEST'):
        return unknown('IX.2–3 true longitudes do not match specified horizon')
    shift=0 if horizon=='EAST' else 180
    # Ascensional difference oriented to the specific horizon.
    delta=(oa(a+shift,r)-oa(s+shift,r)+10800)%21600-10800
    k=delta*(1 if horizon=='WEST' else -1)/60
    if k<0:return unknown('body on wrong side of specified horizon',signed_time_degrees=k)
    event=('RISING' if fast else 'SETTING') if horizon=='WEST' else ('SETTING' if fast else 'RISING')
    vkt_s=vs*r[int(((s+shift)%360)//30)]/1800
    vkt_b=v*r[int(((a+shift)%360)//30)]/1800
    rel=(vkt_b-vkt_s)*(1 if horizon=='WEST' else -1)
    signed_days=(limit-k)*60/rel if rel else None
    return tag('SS.9.2 SS.9.3 SS.9.4 SS.9.5 SS.9.6 SS.9.7 SS.9.8 SS.9.9 SS.9.10 SS.9.11 SS.9.12 SS.9.13 SS.9.14 SS.9.15 SS.9.16 SS.9.17 SS.9.18',
        status='COMPUTED',body=body,horizon=horizon,event=event,time_degrees=k,threshold_time_degrees=limit,
        threshold_verse='SS.10.1' if body=='MOON' else 'SS.9.6–15',
        source_visibility='VISIBLE' if k>limit else 'INVISIBLE' if k<limit else 'AT_THRESHOLD',
        actual_visibility='UNKNOWN',text_says_never_lost=body in NEVER_LOST,source_linear_days=signed_days,
        solar_time_motion=vkt_s,body_time_motion=vkt_b,
        qualification='IX.5,11 local ascensional equivalents; numerical estimate and IX.18 separate textual statement, not a physical visibility prediction.')

def mean_from_true(true_sun_deg,apsis_deg,witness):
    t=q(true_sun_deg)%360;a=q(apsis_deg);m=t
    for i in range(64):
        n=(t-p.correction('SUN','MANDA',m,a,wkey(witness))['equation_deg'])%360
        # Limit fraction growth while retaining 24 decimal places.
        n=Q(round(n*10**24),10**24)
        if abs(wrap(n-m))<=Q(1,10**20):
            residual=wrap(n+p.correction('SUN','MANDA',n,a,wkey(witness))['equation_deg']-t)
            return tag('SS.3.20',mean_longitude_deg_approx=n,residual_deg=residual,iterations=i+1)
        m=n
    return unknown('inverse manda iteration did not converge')

def diameters(sun_true_motion_arcmin_day,moon_true_motion_arcmin_day):
    # Reuse validated R94 source scalar rules (Fraction arguments preserve ratios).
    from ss_recovered import ss_source_eclipse_rules as iv
    s,m=map(q,(sun_true_motion_arcmin_day,moon_true_motion_arcmin_day))
    vs=e.mean_motion('SUN')['daily_motion_degrees']*60;vm=e.mean_motion('MOON')['daily_motion_degrees']*60
    ds=iv.corrected_diameter(Q(6500),s,vs);dm=iv.corrected_diameter(Q(480),m,vm)
    return tag('SS.4.1 SS.4.2 SS.4.3 SS.4.4 SS.4.5',sun_arcmin=iv.solar_on_lunar_orbit(ds)['diameter_arcmin'],
        moon_arcmin=iv.lunar_angular_diameter(dm),shadow=iv.shadow_diameter(ds,m,vm))

def pata_duration(mid_day,sun_arcmin,moon_arcmin,sun_motion_arcmin_day,moon_motion_arcmin_day):
    t,s,m,v,u=map(q,(mid_day,sun_arcmin,moon_arcmin,sun_motion_arcmin_day,moon_motion_arcmin_day))
    if min(s,m,v)<=0 or u<=v:raise ValueError('positive dimensions and relative motion required')
    half=(s+m)/(2*(u-v))
    return tag('SS.11.14 SS.11.15',middle_day=t,begin_day=t-half,end_day=t+half,half_days=half,half_nadi=60*half,
        qualification='Source longitudinal bhukti duration; Raṅganātha explains this is an approximation.')

def mahapata(start_day,end_day,witness,*,first_correction,motion_radius,branch_window_deg,secondary_equator_window_deg,step_days='1/8'):
    """XI.1–2,6–15,19: reuse R94 source-qualified solver with tabular additive declination callback."""
    from . import mahapata_ss as mp
    lo,hi,step=map(q,(start_day,end_day,step_days))
    @lru_cache(maxsize=8192)
    def point(t):
        s=planet_state(t,'SUN',witness,motion_radius=motion_radius);m=planet_state(t,'MOON',witness,motion_radius=motion_radius)
        ay=ayanamsa(t,first_correction=first_correction)['ayanamsa_deg']
        sl=s['true_longitude_deg']+ay;ml=m['true_longitude_deg']+ay;b=m['latitude_arcmin']/60
        ds=arc(jy(sl,witness)*1397/R,witness);dm=arc(jy(ml,witness)*1397/R,witness)+b
        return mp.PataSample(float(sl),float(ml),float(b)),float(ds),float(dm)
    out=mp.solve_mahapata(lambda t:point(t)[0],lo,hi,step=step,declination_rule='SOURCE_ADDITIVE_LATITUDE',
        branch_window_deg=float(q(branch_window_deg)),secondary_equator_window_deg=float(q(secondary_equator_window_deg)),
        source_declinations_at=lambda t:point(t)[1:])
    for event in out['events']:
        t=event['jd'];s=planet_state(t,'SUN',witness,motion_radius=motion_radius);m=planet_state(t,'MOON',witness,motion_radius=motion_radius)
        vs=s['traditional_motion_arcmin_day'];vm=m['traditional_motion_arcmin_day'];d=diameters(vs,vm)
        event['duration']=pata_duration(t,d['sun_arcmin'],d['moon_arcmin'],vs,vm)
    # Archive solver calls its coordinate jd; this API accepts native day counts only.
    for item in out['events']+out['unresolved']+out['rejected_configurations']:
        for old,new in (('jd','elapsed_day'),('middle_jd','middle_day')):
            if old in item:item[new]=item.pop(old)
    out['axis']=AXIS;out['witness']=witness;out['qualification']='SS XI; tabular additive declinations; caller-declared screening windows; sampled, not exhaustive; no physical observations.'
    return out

# No operation here routes to the old ICRE profile. Use source names only.
OPERATORS={f.__name__:f for f in (ayanamsa,phase_state,planet_state,station_rule,motion_classes,cara,rising_times,lagna,madhyalagna,
    altitude,shadow_from_altitude,noon_shadow,latitude_from_shadow,gnomon,conjunction,drkkarma,separation,star_dhruvaka,
    star_conjunction,rohini,heliacal,mean_from_true,diameters,pata_duration,mahapata)}

def star_catalogue():
    """VIII.1–12,20–21: polar coordinates from the text, not modern IDs."""
    order='ASVINI BHARANI KRTTIKA ROHINI MRGASIRSA ARDRA PUNARVASU PUSYA ASLESA MAGHA PURVA_PHALGUNI UTTARA_PHALGUNI HASTA CITRA SVATI VISAKHA ANURADHA JYESTHA MULA PURVA_ASADHA UTTARA_ASADHA ABHIJIT SRAVANA SRAVISTHA SATABHISA PURVA_BHADRAPADA UTTARA_BHADRAPADA REVATI'.split()
    v=[48,40,65,57,58,4,78,76,14,54,64,50,60,40,74,78,64,14,6,4]
    longitudes=[Q(i*800+10*x,60) for i,x in enumerate(v)]
    longitudes += [Q(19*800+400,60),Q(20*800,60),Q(21*800,60),Q(21*800+600,60)]
    longitudes += [Q(i*800+10*x,60) for i,x in zip(range(23,27),(80,36,22,79))]
    lat=[10,12,5,-5,-10,-9,6,0,-7,0,12,13,-11,-2,37,Q(-3,2),-3,-4,-9,Q(-11,2),-5,60,30,36,Q(-1,2),24,26,0]
    assert len(order)==len(longitudes)==len(lat)==28
    data=[{'name':n,'polar_longitude_deg':l%360,'polar_latitude_deg':Q(b)} for n,l,b in zip(order,longitudes,lat)]
    extras=[('AGASTYA',90,-80),('MRGAVYADHA',80,-40),('AGNI',52,8),('BRAHMAHRDAYA',52,38),('PRAJAPATI',57,38),('APAMVATSA',180,3),('APAS',180,9)]
    return tag('SS.8.1 SS.8.2 SS.8.3 SS.8.4 SS.8.5 SS.8.6 SS.8.7 SS.8.8 SS.8.9 SS.8.10 SS.8.11 SS.8.12 SS.8.20 SS.8.21',
        junction_stars=data,other_stars=[{'name':n,'polar_longitude_deg':Q(l),'polar_latitude_deg':Q(b)} for n,l,b in extras],
        qualification='Received polar catalogue, not contemporary ecliptic coordinates. VIII.16–19 identification descriptors and independent sky matching remain open.')

def moon_bright(elongation_deg,moon_diameter_digits):
    a,d=map(q,(elongation_deg,moon_diameter_digits));a%=360
    if d<=0:raise ValueError('positive disc diameter required')
    return tag('SS.10.9 SS.10.14 SS.10.15',portion_kind='BRIGHT' if a<=180 else 'DARK',
               portion_width_digits=(a if a<=180 else a-180)*d/180,
               qualification='Source linear drawing measure, not physical illuminated area fraction.')

def horn(sun_declination_deg,moon_declination_deg,latitude_deg,moon_noon_hypotenuse_angula,witness):
    s,m,l,k=map(q,(sun_declination_deg,moon_declination_deg,latitude_deg,moon_noon_hypotenuse_angula))
    if max(abs(s),abs(m),abs(l))>90 or abs(l)==90 or k<12:raise ValueError('explicit valid source geometry required')
    b=(12*jy(l,witness)-jy(m-s,witness)*k)/jy(90-l,witness)
    return tag('SS.10.6 SS.10.7 SS.10.8',signed_base_angula=b,perpendicular_angula=12,
               hypotenuse_squared_angula=b*b+144,hypotenuse_angula_approx=p.root(b*b+144))

def moon_rise_set(sun_deg,moon_deg,sun_motion_arcmin_day,moon_motion_arcmin_day,rising_prana,*,phase):
    """X.2–5 iterative sunset offset, with X.2 same-sign arc reading exposed."""
    s,m,v,u=map(q,(sun_deg,moon_deg,sun_motion_arcmin_day,moon_motion_arcmin_day))
    if not 0<v<u or phase not in ('WAXING','WANING'):raise ValueError('positive lunar relative bhukti and explicit phase required')
    a=(m-s)%360
    if phase=='WAXING' and a>180 or phase=='WANING' and a<180:return unknown('phase does not match source elongation')
    r=validate_table(rising_prana)
    # At western horizon rotate both by half-circle; for waning moonrise
    # only Sun is rotated. Use original seed plus elapsed corrections.
    def interval(t):
        S=s+180+v*t/1296000;M=m+(180 if phase=='WAXING' else 0)+u*t/1296000
        x=S%360;y=M%360
        if phase=='WAXING' and int(x//30)==int(y//30):return (y-x)%360*60
        return (oa(M,r)-oa(S,r))%21600
    t=Q(0);trace=[]
    for i in range(64):
        n=interval(t);trace.append(n)
        if abs(n-t)<=Q(1,10**8):
            return tag('SS.10.2 SS.10.3 SS.10.4 SS.10.5',status='COMPUTED',event='MOONSET' if phase=='WAXING' else 'MOONRISE',
                offset_prana=n,offset_nadi=n/360,iterations=i+1,trace=trace,qualification='Constant-motion sunset offset; source same-sign branch is retained, numerical not physical time.')
        t=Q(round(n*10**12),10**12)
    return unknown('source iteration not converged or crossed discontinuity',trace=trace)

# Preserve earlier independently sourced scalar modules without importing archival
# implementations. For operations with textual tables adapt only the witness name.
def sine_sample(angle_deg,witness):
    out=e.sine_sample(q(angle_deg),wkey(witness));out['witness']=witness;return out
def inverse_sine_jya(jya,witness):
    out=e.inverse_sine_jya(q(jya),wkey(witness));out['witness']=witness;return out
def declination(longitude_deg,ayanamsa_deg,latitude_arcmin,witness):
    return p.declination(q(longitude_deg),q(ayanamsa_deg),q(latitude_arcmin),wkey(witness))
def correction(body,kind,position_deg,reference_deg,witness):
    out=p.correction(body,kind,q(position_deg),q(reference_deg),wkey(witness));out['witness']=witness;return out
def latitude_from_stage(body,longitude_deg,node_deg,witness,**kwargs):
    return p.latitude_from_stage(body,longitude_deg,node_deg,wkey(witness),**kwargs)

OPERATORS.update({f.__name__:f for f in (star_catalogue,moon_bright,horn,moon_rise_set,sine_sample,inverse_sine_jya,declination,correction,latitude_from_stage)})
# Unmodified source-only operators with no imported or inferred ICRE computation.
OPERATORS.update({k:v for k,v in e.OPERATORS.items() if k not in ('sine_sample','inverse_sine_jya','sine_recursion')})
OPERATORS.update({k:v for k,v in ep.OPERATORS.items() if k in ('ahargana_calendar','weekday_lords','jupiter_cycle_from_days')})
# Names that would overwrite a different source formula are excluded.
OPERATORS.update({k:v for k,v in sr.OPERATORS.items() if k not in (
    'mean_from_true_icre','sine_recursion_commentary','decl_from_agra','sun_from_shadow','hour_angle_from_shadow','jupiter_year'
)})
def _adapt(fn):
    def adapt(**args):
        witness=args['witness'];args['witness']=wkey(witness)
        result=fn(**args)
        if 'witness' in result:result['witness']=witness
        return result
    return adapt
for name in ('decl_from_agra','sun_from_shadow','hour_angle_from_shadow'):
    OPERATORS[name]=_adapt(sr.OPERATORS[name])
OPERATORS['jupiter_heliacal_year']=sr.jupiter_year

def directions(morning_tip,afternoon_tip):
    if len(morning_tip)!=2 or len(afternoon_tip)!=2:raise ValueError('two planar points required')
    x,y=map(q,morning_tip);a,b=map(q,afternoon_tip)
    if x*x+y*y!=a*a+b*b or (x,y)==(a,b):raise ValueError('distinct points on the same gnomon circle required')
    dx,dy=a-x,b-y
    return tag('SS.3.1 SS.3.2 SS.3.3 SS.3.4',east_vector=[dx,dy],north_line_vector=[-dy,dx],
               chord_midpoint=[(x+a)/2,(y+b)/2],qualification='Literal equal-shadow circle construction; no correction for solar change.')

def shadow_tip(shadow_length_angula,equinoctial_shadow_angula,signed_amplitude_angula,side):
    l,s,g=map(q,(shadow_length_angula,equinoctial_shadow_angula,signed_amplitude_angula))
    if l<0 or side not in ('MORNING','AFTERNOON'):raise ValueError('explicit shadow length and half-day required')
    north=s-g;rad=l*l-north*north
    if rad<0:return unknown('inconsistent observed source shadow geometry')
    return tag('SS.3.5 SS.3.7 SS.3.8 SS.3.28',north_angula=north,east_squared_angula=rad,east_angula_approx=p.root(rad)*(1 if side=='AFTERNOON' else -1))

def armillary(radius_angula,declinations_deg,witness):
    r=q(radius_angula)
    if r<=0 or not isinstance(declinations_deg,list) or any(abs(q(x))>90 for x in declinations_deg):raise ValueError('explicit scale radius and declinations required')
    return tag('SS.13.3 SS.13.4 SS.13.5 SS.13.6 SS.13.7 SS.13.8 SS.13.9 SS.13.10 SS.13.11 SS.13.12 SS.13.13 SS.13.14 SS.13.15',
               day_circles=[{'declination_deg':q(x),'circle_radius_angula':r*jy(90-q(x),witness)/R,
                             'signed_axis_offset_angula':r*jy(q(x),witness)/R} for x in declinations_deg],
               qualification='Day-circle construction subset; separately described instrument rings, woodwork and withheld mechanism not inferred.')

def measures():
    y=Q(e.CIVIL,e.MY);j=Q(e.CIVIL,e.REV['JUPITER']*12);l=Q(e.CIVIL,e.LUNAR_MONTHS)
    return tag('SS.14.1 SS.14.2 SS.14.12 SS.14.14 SS.14.15 SS.14.18 SS.14.20 SS.14.21',
        mean_civil_days={'BRAHMA_KALPA':1000*e.CIVIL,'DIVINE_DAY_NIGHT':y,'PITR_DAY_NIGHT':l,'PRAJAPATI_MANVANTARA':71*e.CIVIL,
             'JUPITER_YEAR':j,'SOLAR_YEAR':y,'CIVIL_DAY':Q(1),'LUNAR_TITHI':l/30,'SIDEREAL_DAY':Q(e.CIVIL,e.SIDEREAL)},
        qualification='Mean measures from I and XIV; distinct time units, not conversions to observed physical seconds.')

def sine_recursion():
    z=sr.sine_recursion_commentary()
    z['differences_by_witness']={name:z['differences_by_witness'][old] for name,old in WITNESSES.items()}
    return z

def epoch_anchors():
    z=ep.epoch_anchors();return {k:v for k,v in z.items() if k not in ('epoch_axis_origins','nominal_icre_minus_r94_day')}

from . import context_rules
OPERATORS.update(context_rules.OPERATORS)
OPERATORS.update({f.__name__:f for f in (directions,shadow_tip,armillary,measures,sine_recursion,epoch_anchors)})
# Explicitly named, separate continuous SS source pipeline. Never mix its
# nominal day axis and continuous jyā with the tabular ahargaṇa state.
def _r94_dispatch(name,**args):
    from . import r94_workflows
    return r94_workflows.OPERATORS[name](**args)
def _r94_operator(name):
    def run(**args):return _r94_dispatch(name,**args)
    return run
for name in ('syzygies','eclipse_pipeline','parallax_rule','duration_rule'):
    OPERATORS['r94_'+name]=_r94_operator(name)

def conjunction_scan(first,second,start_day,end_day,witness,*,motion_radius,step_days='1/4'):
    """Numerical refinement of VII equal-longitude conditions, not source bhukti step.
    Only bracketed crossings on declared tabular states; no exhaustive grazing claim.
    """
    from scipy.optimize import brentq
    if first not in ep.BODIES or second not in ep.BODIES or first==second:raise ValueError('two different source bodies required')
    a,b,step=map(q,(start_day,end_day,step_days));lo,hi=sorted((a,b))
    if not 0<hi-lo<=366 or not 0<step<=Q(1,4) or (hi-lo)/step>10000:raise ValueError('bounded nonempty search, step <= quarter day')
    @lru_cache(maxsize=4096)
    def point(t):
        A=planet_state(t,first,witness,motion_radius=motion_radius);B=planet_state(t,second,witness,motion_radius=motion_radius)
        return A,B,wrap(B['true_longitude_deg']-A['true_longitude_deg'])
    grid=[lo+i*step for i in range(int((hi-lo)//step)+1)]
    if grid[-1]!=hi:grid.append(hi)
    vals=[point(t)[2] for t in grid];roots=[];unresolved=[]
    for i in range(1,len(grid)):
        l,r=grid[i-1],grid[i];x,y=vals[i-1],vals[i]
        if x==y==0:
            unresolved.append({'bracket':[l,r],'reason':'flat sampled equality'});continue
        if y==0:t=r
        elif x*y<0 and abs(x-y)<180:
            off=brentq(lambda z:float(point(l+Q(str(z)))[2]),0,float(r-l),xtol=1e-10)
            t=l+Q(str(off))
        else:continue
        P,B,res=point(t)
        if abs(res)>Q(1,10**8):
            unresolved.append({'bracket':[l,r],'reason':'residual above tolerance'});continue
        roots.append({'elapsed_day':t,'first_longitude_deg':P['true_longitude_deg'],'second_longitude_deg':B['true_longitude_deg'],
                      'residual_deg':res,'latitude_interval_arcmin':abs(P['latitude_arcmin']-B['latitude_arcmin'])})
    if a>b:roots.reverse()
    return tag('SS.7.2 SS.7.3 SS.7.4 SS.7.5 SS.7.6 SS.7.12',events=roots,unresolved=unresolved,
        status='PARTIAL' if unresolved else 'COMPUTED',ownership='(low,high]',completeness='SAMPLED_NOT_CERTIFIED',
        qualification='Numerical refinement of source longitude equality, not a literal historical algorithm or sky observation; possible unsampled tangencies.')

OPERATORS['conjunction_scan']=conjunction_scan

def r94_atomic_rule(rule_id,arguments):
    from ss_recovered import ss_source_eclipse_rules as e4, ss_source_parallax_rules as e5, ss_source_projection_rules as e6
    registry={**e4.SOURCE_RULES,**e5.SOURCE_RULES,**e6.SOURCE_RULES}
    if rule_id not in registry or rule_id in {'SS-E11','SS-E14','SS-P08','SS-P12','SS-P13'}:
        raise ValueError('scalar SS IV–VI rule required; callback rules have separate explicit routes')
    if not isinstance(arguments,dict):raise ValueError('explicit rule arguments required')
    return registry[rule_id](**arguments)
OPERATORS['r94_atomic_rule']=r94_atomic_rule
