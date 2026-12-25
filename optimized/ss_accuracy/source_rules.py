"""SS-ACCURACY-02: source-scoped scalar rules, explicit variant choices.

All rational arithmetic is exact; irrational results retain a rational radicand
and a labelled decimal display. No default-model or historical-epoch changes.
Source interpretation and observational acceptance remain separate gates.
"""
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from .exact import q, integer, sine_sample, inverse_sine_jya, RADIUS, orbit_length, TABLES

R=Q(RADIUS)
PROFILE='SS_SOURCE_RULES_V2'

def _result(refs, **values):
    return {'verse_ids':['SS.'+v for v in refs.split()],**values}

def _positive(*values):
    if min(values)<=0:raise ValueError('positive dimensions or rates required')

def _sine(x):
    x=q(x)
    if abs(x)>R:raise ValueError('source jyā outside radius')
    return x

def _cosine(x):
    x=_sine(x);_positive(x);return x

def _decimal(x):return Decimal(x.numerator)/Decimal(x.denominator)

def _radical(radicand,offset=Q(0)):
    if radicand<0:raise ValueError('negative geometric radicand')
    with localcontext() as ctx:
        ctx.prec=51
        approx=str(_decimal(radicand).sqrt()+_decimal(offset))
    return {'radicand':radicand,'offset':offset,'decimal_approximation_51_significant_digits':approx}

def _arc(jya,witness):return inverse_sine_jya(jya,witness)['principal_arc_degrees']

def _quadrant(jya,quadrant,witness):
    quadrant=integer(quadrant,'quadrant')
    if not 1<=quadrant<=4:raise ValueError('explicit quadrant 1..4 required')
    if abs(jya)>R or (jya>0 and quadrant>2) or (jya<0 and quadrant<3):
        raise ValueError('declination and longitude quadrant disagree')
    arc=abs(_arc(jya,witness))
    return (arc,180-arc,180+arc,360-arc)[quadrant-1]%360

def bhujantara(true_longitude_deg,true_motion_arcmin_day,signed_solar_equation_arcmin):
    l,m,e=map(q,(true_longitude_deg,true_motion_arcmin_day,signed_solar_equation_arcmin))
    correction=m*e/21600
    return _result('2.46',signed_correction_arcmin=correction,longitude_deg=(l+correction/60)%360,
      qualification='same signed solar equation applied to true planet motion; eccentricity component only')

def amplitude(declination_jya,colatitude_jya):
    d,c=_sine(declination_jya),_cosine(colatitude_jya);a=d*R/c
    return _result('3.22 3.27',signed_amplitude_jya=a,horizon_intersection=abs(a)<=R,
      qualification='algebraic agrā; if outside radius no ordinary rising/setting')

def shadow_base(declination_jya,colatitude_jya,equinoctial_shadow_angula,hypotenuse_angula):
    p,k=map(q,(equinoctial_shadow_angula,hypotenuse_angula));_positive(k)
    if k<12:raise ValueError('hypotenuse shorter than twelve-aṅgula gnomon')
    a=amplitude(declination_jya,colatitude_jya)['signed_amplitude_jya']; g=a*k/R
    return _result('3.22 3.23 3.24 3.25 3.27 3.28',signed_amplitude_jya=a,
      signed_measure_of_amplitude_angula=g,signed_north_shadow_base_angula=p-g)

def prime_vertical(declination_jya,latitude_jya,colatitude_jya,equinoctial_shadow_angula):
    d,p,c=_sine(declination_jya),_sine(latitude_jya),_cosine(colatitude_jya);s=q(equinoctial_shadow_angula)
    if p==0 or not 0<d/p<=1:raise ValueError('no finite above-horizon prime-vertical crossing in this branch')
    # The two equivalent source expressions can disagree when supplied tabular
    # jyās/shadow have rounding error. Preserve both instead of averaging.
    a=c*s/d;b=12*p/d
    if a<=0:raise ValueError('shadow direction inconsistent with latitude')
    return _result('3.25 3.26 3.27',hypotenuse_from_equinoctial_shadow_angula=a,
      hypotenuse_from_latitude_jya_angula=b,source_input_disagreement_angula=a-b,
      qualification='same-hemisphere crossing, equality at zenith; no finite horizon crossing at zero declination')

def corner_altitude(amplitude_jya,equinoctial_shadow_angula):
    a,p=_sine(amplitude_jya),q(equinoctial_shadow_angula);den=72+p*p
    karani=144*(R*R/2-a*a)/den; phala=12*p*a/den; rad=karani+phala*phala
    if rad<0:raise ValueError('no real corner crossing')
    # Choose the source positive radical; reject impossible altitude explicitly.
    if phala<0 and rad<=phala*phala:raise ValueError('no above-horizon source upper root')
    if phala>=R or rad>(R-phala)**2:raise ValueError('altitude exceeds radius')
    alt=_radical(rad,phala)
    return _result('3.28 3.29 3.30 3.31 3.32 3.33 3.34',karani=karani,signed_phala=phala,
      altitude_jya=alt,qualification='source upper root; corner orientation and the alternative root require observer geometry')

def decl_from_agra(signed_measure_of_amplitude_angula,hypotenuse_angula,colatitude_jya,max_declination_jya,quadrant,witness):
    a,k=map(q,(signed_measure_of_amplitude_angula,hypotenuse_angula));_positive(k)
    c,m=_cosine(colatitude_jya),_cosine(max_declination_jya);d=a*c/k
    if abs(d)>m:raise ValueError('declination exceeds declared solar maximum')
    jl=d*R/m
    return _result('3.40 3.41',declination_jya=d,longitude_jya=jl,
      longitude_deg=_quadrant(jl,quadrant,witness),witness=witness)

def sun_from_shadow(latitude_deg,zenith_distance_deg,shadow_direction,max_declination_jya,quadrant,witness):
    lat,z=map(q,(latitude_deg,zenith_distance_deg))
    if abs(lat)>=90 or not 0<=z<90 or shadow_direction not in ('NORTH','SOUTH','NONE'):
        raise ValueError('finite noon shadow and direction required')
    if (z==0)!=(shadow_direction=='NONE'):raise ValueError('zero zenith distance requires NONE direction')
    d=lat-z if shadow_direction=='NORTH' else lat+z
    if abs(d)>90:raise ValueError('invalid reconstructed declination')
    jy=sine_sample(d,witness)['jya'];m=_cosine(max_declination_jya)
    if abs(jy)>m:raise ValueError('declination exceeds solar maximum')
    jl=jy*R/m
    return _result('3.15 3.16 3.17 3.18 3.19',declination_deg=d,declination_jya=jy,
      longitude_deg=_quadrant(jl,quadrant,witness),witness=witness,
      qualification='given noon zenith angle and direction; quadrant explicitly supplied, no inferred date')

def hour_angle_from_shadow(shadow_angula,hypotenuse_angula,colatitude_jya,diurnal_radius_jya,day_measure_jya,side,witness):
    s,k=map(q,(shadow_angula,hypotenuse_angula));c,r=_cosine(colatitude_jya),_cosine(diurnal_radius_jya);a=q(day_measure_jya)
    if s<0 or k<=0 or k*k!=s*s+144 or not 0<=a<=2*R or side not in ('EAST','WEST'):
        raise ValueError('exact 12-aṅgula shadow triangle, valid day-measure and side required')
    alt=12*R/k; z=s*R/k; cheda=alt*R/c; unnata=cheda*R/r; vers=a-unnata
    if not 0<=vers<=2*R:raise ValueError('no hour angle for supplied source inputs')
    h=90-_arc(R-vers,witness)
    return _result('3.37 3.38 3.39',altitude_jya=alt,zenith_distance_jya=z,cheda=cheda,unnata_jya=unnata,
      hour_angle_versine=vers,signed_hour_angle_deg=h if side=='WEST' else -h,
      signed_hour_angle_prana=h*60 if side=='WEST' else -h*60,witness=witness)

def shadow_path(points):
    if not isinstance(points,list) or len(points)!=3 or any(not isinstance(p,list) or len(p)!=2 for p in points):
        raise ValueError('three two-dimensional observed shadow-tip points required')
    (x1,y1),(x2,y2),(x3,y3)=[tuple(map(q,p)) for p in points]
    d=2*(x1*(y2-y3)+x2*(y3-y1)+x3*(y1-y2))
    if d==0:raise ValueError('collinear points have no finite circle')
    a,b,c=x1*x1+y1*y1,x2*x2+y2*y2,x3*x3+y3*y3
    x=(a*(y2-y3)+b*(y3-y1)+c*(y1-y2))/d;y=(a*(x3-x2)+b*(x1-x3)+c*(x2-x1))/d
    s=(x-x1)**2+(y-y1)**2
    return _result('3.41 3.42',center=[x,y],radius_squared=s,radius=_radical(s),
      qualification='literal three-point circle construction; true daily shadow locus generally not a circle')

def observed_ayanamsa(observed_solar_longitude_deg,computed_solar_longitude_deg):
    d=(q(observed_solar_longitude_deg)-q(computed_solar_longitude_deg)+180)%360-180
    if abs(d)==180:raise ValueError('ambiguous half circle difference')
    return _result('3.11 3.12',observed_minus_computed_deg=d,
      source_direction='EAST' if d>0 else 'WEST' if d<0 else 'NONE',
      qualification='source comparison at declared equinox/solstice, not modern precession fit')

def time_from_lagna(sun_longitude_deg,lagna_deg,rising_prana):
    if not isinstance(rising_prana,list) or len(rising_prana)!=12:raise ValueError('12 explicit sign rising times required')
    r=list(map(q,rising_prana));_positive(*r)
    if sum(r)!=21600:raise ValueError('rising table must sum to 21600 prāṇas')
    sun,lag=q(sun_longitude_deg)%360,q(lagna_deg)%360
    def oa(a):
        i=int(a//30);return sum(r[:i],Q(0))+(a%30)*r[i]/30
    arc=(lag-sun)%360;t=(oa(lag)-oa(sun))%21600
    return _result('3.50 3.51',elapsed_since_sunrise_prana=t,elapsed_since_sunrise_nadi=t/360,
      angular_difference_deg=arc,source_phase='SUNRISE' if arc==0 else 'DAY' if arc<180 else 'SUNSET' if arc==180 else 'NIGHT',
      qualification='piecewise given local rising table, no automatic civil-date attribution')

def meeting_kind(first,second):
    planets={'MARS','MERCURY','JUPITER','VENUS','SATURN'}
    if first==second or first not in planets|{'SUN','MOON'} or second not in planets|{'SUN','MOON'}:raise ValueError('two distinct luminaries required')
    pair={first,second}
    if pair<=planets:kind='WAR_OR_MEETING'
    elif pair&planets and 'MOON' in pair:kind='MEETING'
    elif pair&planets and 'SUN' in pair:kind='HELIACAL_SETTING'
    else:raise ValueError('Sun–Moon pairing not covered by VII.1')
    return _result('7.1',source_kind=kind,qualification='historical taxonomy, not an event detection')

DIAMETERS={'MARS':Q(30),'SATURN':Q(75,2),'MERCURY':Q(45),'JUPITER':Q(105,2),'VENUS':Q(60)}

def planet_diameters(body,fourth_hypotenuse,reading,third_hypotenuse=None):
    if body not in DIAMETERS:raise ValueError('one of five tārāgrahas required')
    k4=q(fourth_hypotenuse);_positive(k4)
    if reading=='RADIUS_PLUS_FOURTH':
        if third_hypotenuse is not None:raise ValueError('third hypotenuse not used in this reading')
        k3=R
    elif reading=='THIRD_PLUS_FOURTH':
        if third_hypotenuse is None:raise ValueError('explicit third hypotenuse required')
        k3=q(third_hypotenuse);_positive(k3)
    else:raise ValueError('select the explicit VII.14 commentary/compound reading')
    d=DIAMETERS[body];c=d*2*R/(k3+k4)
    return _result('7.13 7.14',reading=reading,mean_lunar_orbit_equivalent_yojana=d,
      corrected_lunar_orbit_equivalent_yojana=c,mean_arcmin=d/15,corrected_arcmin=c/15,
      qualification='historical apparent disc scale, not physical planetary diameters')

def gnomon_demo(altitude_jya,zenith_distance_jya):
    a,z=_cosine(altitude_jya),_sine(zenith_distance_jya)
    if z<0:raise ValueError('nonnegative zenith distance sine required')
    return _result('7.15 7.16 7.17',above_ground_hasta=4,shadow_hasta=4*z/a,hypotenuse_hasta=4*R/a,
      pythagorean_input_residual_jya_squared=a*a+z*z-R*R,
      qualification='single gnomon proportions; placement of both instruments and mirror interpretation remain open')

def heliacal_rule(body,relative_longitude_deg,motion_kind):
    if body not in ('MARS','JUPITER','SATURN','MERCURY','VENUS','MOON') or motion_kind not in ('DIRECT','RETROGRADE','STATIONARY'):
        raise ValueError('explicit valid body and motion branch required')
    d=(q(relative_longitude_deg)+180)%360-180
    if d in (0,-180):return _result('9.1 9.2 9.3 9.4',source_class='NOT_DETERMINED_AT_BOUNDARY')
    if body in ('MARS','JUPITER','SATURN') or (body in ('MERCURY','VENUS') and motion_kind=='RETROGRADE'):
        kind='WEST_SETTING' if d>0 else 'EAST_RISING'
    elif body=='MOON' or (body in ('MERCURY','VENUS') and motion_kind=='DIRECT'):
        kind='WEST_RISING' if d>0 else 'EAST_SETTING'
    else:raise ValueError('explicit supported body and motion branch required')
    return _result('9.1 9.2 9.3 9.4',source_class=kind,qualification='source near-Sun visibility branch only, not observed heliacal visibility')

def ksetramsa(visibility_time_degrees,sign_rising_prana):
    k,r=map(q,(visibility_time_degrees,sign_rising_prana));_positive(r)
    if k<0:raise ValueError('nonnegative visibility arc required')
    return _result('9.16',visibility_arc_degrees=k*1800/r,qualification='constant given sign rising time')

def third_vyatipata(sun_deg,moon_deg,longitude_frame):
    if longitude_frame!='SOURCE_AYANAMSA_CORRECTED':raise ValueError('Ranganatha requires explicit source ayanāṃśa-corrected luminary longitudes')
    a=(q(sun_deg)+q(moon_deg))%360;target=Q(17*800,60)
    return _result('11.20',sum_deg=a,event_boundary_deg=target,exact_end_boundary=a==target,within_seventeenth_yoga=Q(16*800,60)<=a<target,
      remaining_forward_deg=(target-a)%360,qualification='Ranganatha explicitly interprets the interval 16–17; endpoint retained only as literal diagnostic; half-open event ownership is declared')

def gandanta(moon_deg,relative_boundary_nadi=None):
    a=q(moon_deg)%360;d=a%120;quarter=Q(10,3)
    alternate=None
    if relative_boundary_nadi is not None:
        t=q(relative_boundary_nadi);alternate='GANDANTA_FIRST_TWO_NADI' if 0<=t<2 else 'BHA_SANDHI_LAST_TWO_NADI' if -2<=t<0 else 'NEITHER'
    return _result('11.21',source_class='GANDANTA_FIRST_PADA' if d<quarter else 'BHA_SANDHI_LAST_PADA' if d>=120-quarter else 'NEITHER',
      prior_boundary_deg=a-d,commentary_alternate_two_nadi_class=alternate,
      qualification='Raṅganātha records fourth/first pāda and alternate two ghaṭikā reading; alternate requires explicit time from relevant junction, not fixed angular conversion')

CITY_LONGITUDES={'LANKA':Q(0),'YAMAKOTI':Q(90),'SIDDHAPURI':Q(180),'ROMAKA':Q(270)}

def cities(subsolar_city):
    if subsolar_city not in CITY_LONGITUDES:raise ValueError('declared schematic subsolar city required')
    a=CITY_LONGITUDES[subsolar_city]; lab={0:'NOON',90:'SUNRISE',180:'MIDNIGHT',270:'SUNSET'}
    return _result('12.37 12.38 12.39 12.40 12.41 12.70 12.71',
      city_events={c:lab[(a-l)%360] for c,l in CITY_LONGITUDES.items()},
      qualification='ideal quarter-circle scheme, not geocoding of historical cities')

def overhead_sun(earth_circumference_yojana,declination_deg,max_declination_deg):
    c,d,m=map(q,(earth_circumference_yojana,declination_deg,max_declination_deg));_positive(c)
    if not 0<m<90 or abs(d)>m:raise ValueError('declination outside declared maximum')
    return _result('12.59 12.60 12.63 12.65',signed_distance_from_equator_yojana=c*d/360,
      tropic_distance_yojana=c*m/360,polar_circle_distance_yojana=c*(90-m)/360,
      qualification='ideal spherical source geometry; no physical Earth-scale claim')

def pole(latitude_deg):
    l=q(latitude_deg)
    if abs(l)>90:raise ValueError('latitude outside Earth')
    return _result('12.42 12.43 12.44 12.72 12.73',north_pole_altitude_deg=l,south_pole_altitude_deg=-l)

def tropics(earth_circumference_yojana):
    c=q(earth_circumference_yojana);_positive(c)
    return _result('12.68',distance_from_equator_yojana=c/15,source_tropic_latitude_deg=24,
      qualification='literal fifteenth circumference, not substituted modern obliquity')

def noon_shadow_dir(latitude_deg,declination_deg):
    l,d=map(q,(latitude_deg,declination_deg))
    if abs(l)>90 or abs(d)>90:raise ValueError('invalid latitude or declination')
    z=abs(l-d)
    return _result('12.69',source_direction='NO_VISIBLE_NOON_SHADOW' if z>=90 else 'NONE' if z==0 else 'NORTH' if l>d else 'SOUTH')

SPHERES=('SATURN','JUPITER','MARS','SUN','VENUS','MERCURY','MOON')
def lords():
    return _result('12.78 12.79',day_order_from_saturn=[SPHERES[3*i%7] for i in range(7)],
      year_order_from_saturn=[SPHERES[2*i%7] for i in range(7)],month_order_from_moon=list(reversed(SPHERES)),
      hour_order_from_saturn=list(SPHERES),qualification='inclusive fourth/third counting and specified starting sphere; no date anchor')

def star_orbit():
    solar=orbit_length('SUN')['source_orbit_yojana']
    return _result('12.80 12.89',declared_rounded_solar_orbit_yojana=4331500,printed_star_orbit_yojana=259890000,
      exact_revolution_derived_solar_orbit_yojana=solar,exact_revolution_derived_star_orbit_yojana=60*solar,
      derived_minus_printed_yojana=60*solar-259890000,
      qualification='bha-kakṣā source scale, preserve rounded vs derived constants separately')

def water_clock(sink_count):
    n=integer(sink_count,'sink count')
    if n<0:raise ValueError('nonnegative count required')
    return _result('13.23',elapsed_nadi=n,elapsed_day_night=Q(n,60),qualification='counting rule only, vessel calibration and other devices not supplied')

def sadasiti():
    points=[(180+86*k)%360 for k in range(1,5)]
    return _result('14.4 14.5',four_named_boundary_degrees=points,remainder_degrees=16,
      qualification='named solar arc boundaries; do not treat 86 degrees as exactly 86 elapsed civil days')

def pitr_paksa(solar_deg):
    a=q(solar_deg)%360
    return _result('14.6',solar_longitude_deg=a,in_remaining_virgo_arc=164<=a<180,
      qualification='literal 16-degree source interval, not regional lunar fortnight classification')

SEASONS=('SISIRA','VASANTA','GRISMA','VARSA','SARAD','HEMANTA')
def ayana_season(solar_deg):
    a=q(solar_deg)%360;x=(a-270)%360;i=int(a//30)
    return _result('14.7 14.8 14.9 14.10',sign_index_zero_based=i,ayana='UTTARAYANA' if x<180 else 'DAKSINAYANA',
      season=SEASONS[int(x//60)],at_named_equinox=a in (0,180),at_named_ayana_boundary=a in (90,270),
      at_visnupadi_first_ingress=a in (30,120,210,300),
      qualification='source zodiac not physical solstice; Raṅganātha explains first ingress after each equinox/ayana as Viṣṇupadī; no date or event time inferred')

def punyakala(solar_diameter_arcmin,solar_true_motion_arcmin_day):
    d,v=map(q,(solar_diameter_arcmin,solar_true_motion_arcmin_day));_positive(d,v)
    t=60*d/v
    return _result('14.11',total_nadi=t,before_ingress_nadi=t/2,after_ingress_nadi=t/2,
      qualification='constant motion disc crossing, no civil religious calendar claim')

MONTHS=('KARTTIKA','MARGASIRSA','PAUSA','MAGHA','PHALGUNA','CAITRA','VAISAKHA','JYAISTHA','ASADHA','SRAVANA','BHADRAPADA','ASVINA')
NAKS=('ASVINI','BHARANI','KRTTIKA','ROHINI','MRGASIRSA','ARDRA','PUNARVASU','PUSYA','ASLESA','MAGHA','PURVA_PHALGUNI','UTTARA_PHALGUNI','HASTA','CITRA','SVATI','VISAKHA','ANURADHA','JYESTHA','MULA','PURVA_ASADHA','UTTARA_ASADHA','SRAVANA','DHANISTHA','SATABHISAJ','PURVA_BHADRAPADA','UTTARA_BHADRAPADA','REVATI')
def month_names(full_moon_nakshatra):
    if full_moon_nakshatra not in NAKS:raise ValueError('one of 27 declared nakṣatras required')
    cursor=2
    for i,name in enumerate(MONTHS):
        count=3 if i in (4,10,11) else 2
        group=[NAKS[j%27] for j in range(cursor,cursor+count)];cursor+=count
        if full_moon_nakshatra in group:
            return _result('14.15 14.16',month_name=name,source_group=group,qualification='full-moon asterism naming scheme, not modern lunisolar month ownership')
    raise AssertionError('unreachable')

def mean_from_true_icre(true_sun_deg,apsis_deg):
    # Reuse exactly the adopted ICRE native manda path, keeping its floating
    # precision and tabular convention explicit, not a hybrid source profile.
    from ss_recovered.api import _icre,ICRE
    model=_icre();target=float(q(true_sun_deg)%360);apsis=float(q(apsis_deg)%360)
    mean=target
    for i in range(64):
        nxt=(target-model.manda('SUN',mean,apsis))%360
        change=(nxt-mean+180)%360-180;mean=nxt
        if abs(change)<=1e-12:break
    else:raise ValueError('inverse manda failed to converge')
    computed=(mean+model.manda('SUN',mean,apsis))%360
    res=(computed-target+180)%360-180
    if abs(res)>1e-10:raise ValueError('inverse manda residual exceeds declared tolerance')
    return _result('3.20',explicit_reused_profile=ICRE,mean_sun_deg=mean,forward_true_sun_deg=computed,
      residual_deg=res,iterations=i+1,qualification='source fixed-point inverse with recovered float64 manda and explicit apsis; not historical date inference')

def yuddha(separation_deg,touching,division,mingling_rays,one_faint):
    d=q(separation_deg)
    if not 0<=d<=180 or any(type(b) is not bool for b in (touching,division,mingling_rays,one_faint)):
        raise ValueError('separation and explicit qualitative observations required')
    kinds=[]
    if touching:kinds.append('ULLEKHA')
    if division:kinds.append('BHEDA')
    if mingling_rays:kinds.append('AMSU_VIMARDA')
    if d<1 and one_faint:kinds.append('APASAVYA')
    return _result('7.18 7.19 7.24',candidate_source_classifications=kinds,
      qualification='input predicates are explicit observations; unclear bheda and photometric criterion not invented; no astrological outcome')

def crescent(signed_base_digits,moon_diameter_digits,portion_width_digits,phase):
    p,d,w=map(q,(signed_base_digits,moon_diameter_digits,portion_width_digits));_positive(d)
    if not 0<=w<=d or phase not in ('WAXING','WANING'):raise ValueError('valid width and source phase required')
    r=d/2;b=p if phase=='WAXING' else -p
    # Local frame: x is toward Sun, y is perpendicular to hypotenuse. Give
    # exact orientation vector and radical length rather than rounded vertices.
    x=r-w;points=[[Q(0),r],[Q(0),-r],[x,Q(0)]]
    if x==0:edge={'kind':'STRAIGHT_LINE','x':Q(0)}
    else:edge={'kind':'CIRCLE',**{k:v for k,v in shadow_path(points).items() if k in ('center','radius_squared','radius')}}
    return _result('10.10 10.11 10.12 10.13 10.14 10.15',sun_point=[Q(0),Q(0)],base_tip=[Q(0),b],
      moon_center=[Q(12),b],westward_perpendicular_digits=12,local_sunward_orientation=[Q(-12),-b],
      local_orientation_length=_radical(144+b*b),moon_radius_digits=r,edge_construction_points=points,
      internal_edge=edge,portion_kind='ILLUMINATED' if phase=='WAXING' else 'DARK',
      qualification='literal source circular projection with supplied width; not a physical terminator ellipse or independently computed cusp elevation')

def jupiter_year(event_day_moon_nakshatra,event,jupiter_event_nakshatra=None):
    if event not in ('RISING','SETTING'):raise ValueError('explicit heliacal event required')
    a=month_names(event_day_moon_nakshatra)
    alt=month_names(jupiter_event_nakshatra)['month_name'] if jupiter_event_nakshatra is not None else None
    return _result('14.17',event=event,year_name=a['month_name'],asterism_group=a['source_group'],
      burgess_jupiter_nakshatra_diagnostic=alt,
      qualification='Raṅganātha explicitly specifies event-day lunar asterism; optional Jupiter asterism gives separate Burgess diagnostic; supplied heliacal event, not event detection or 60-year-cycle dating')

def sine_recursion_commentary():
    # Raṅganātha on II.15–16: nearest integer quotient, normally; cited
    # Brahmasiddhānta exceptions omit the excess-half increment at 6,7,12,
    # 15,17,20,21. The resulting 24 nonzero entries exactly reproduce the
    # separate ICRE/R94 tables, including the two disputed printed entries.
    exceptions={6,7,12,15,17,20,21};v=[0,225];d=225;trace=[]
    for i in range(1,24):
        quotient=Q(v[i],225);subtract=int(quotient) if i in exceptions else int(quotient+Q(1,2));d-=subtract;v.append(v[-1]+d)
        trace.append({'one_based_jya_index':i,'jya':v[i],'quotient':quotient,'rounded_quotient':subtract,
            'exception':i in exceptions,'next_difference':d,'next_jya':v[-1]})
    return _result('2.15 2.16',computed_table=v,exception_indices=sorted(exceptions),steps=trace,
      differences_by_witness={k:[{'index':i,'computed':a,'declared':b} for i,(a,b) in enumerate(zip(v,t)) if a!=b] for k,t in TABLES.items()},
      qualification='explicit Ranganatha-commentary recurrence, not a replacement for a printed source table or default V4')

OPERATORS={f.__name__:f for f in (sine_recursion_commentary,mean_from_true_icre,yuddha,crescent,jupiter_year,bhujantara,amplitude,shadow_base,prime_vertical,corner_altitude,decl_from_agra,sun_from_shadow,hour_angle_from_shadow,shadow_path,observed_ayanamsa,time_from_lagna,meeting_kind,planet_diameters,gnomon_demo,heliacal_rule,ksetramsa,third_vyatipata,gandanta,cities,overhead_sun,pole,tropics,noon_shadow_dir,lords,star_orbit,water_clock,sadasiti,pitr_paksa,ayana_season,punyakala,month_names)}
