"""Exact rational arithmetic for explicitly scoped received SS identities.

No civil-date conversion, fitted constants, or substitution into the V4 model.
Integer ratios remain exact on output; decimal approximations are not silently
used for floor, phase, table interpolation, or unit calculations.
"""
from fractions import Fraction as Q

MY = 4_320_000
SUN = MY
MOON = 57_753_336
SIDEREAL = 1_582_237_828
CIVIL = SIDEREAL-SUN
LUNAR_MONTHS = MOON-SUN
SOLAR_MONTHS = 12*SUN
ADHIKA = LUNAR_MONTHS-SOLAR_MONTHS
LUNAR_DAYS = 30*LUNAR_MONTHS
KSAYA = LUNAR_DAYS-CIVIL
RADIUS = 3438
# Declared source profiles; never silently replace either one.
JYA_V4 = (0,225,449,671,890,1105,1315,1520,1719,1910,2093,2267,2431,2585,2728,2859,2978,3084,3179,3256,3321,3372,3401,3431,3438)
JYA_R94 = (0,225,449,671,890,1105,1315,1520,1719,1910,2093,2267,2431,2585,2728,2859,2978,3084,3177,3256,3321,3372,3409,3431,3438)
TABLES = {'V4_DECLARED':JYA_V4, 'UNVE_R94_DECLARED':JYA_R94}
REV = {'SUN':SUN,'MOON':MOON,'MARS':2296832,'MERCURY_MEAN':SUN,
       'MERCURY_SIGHROCCA':17937060,'VENUS_MEAN':SUN,'VENUS_SIGHROCCA':7022376,
       'JUPITER':364220,'SATURN':146568,'MOON_APOGEE':488203,'MOON_NODE':-232238}
KALPA_REV = {'SUN_APSIS':387,'MARS_APSIS':204,'MERCURY_APSIS':368,
             'JUPITER_APSIS':900,'VENUS_APSIS':535,'SATURN_APSIS':39,
             'MARS_NODE':-214,'MERCURY_NODE':-488,'JUPITER_NODE':-174,
             'VENUS_NODE':-903,'SATURN_NODE':-662}

def q(value):
    # String fractions and decimal strings preserve the supplied precision.
    if isinstance(value,bool) or not isinstance(value,(int,float,str,Q)):
        raise ValueError('explicit integer, decimal or rational required')
    try: return Q(str(value))
    except (ValueError,ZeroDivisionError): raise ValueError('invalid finite rational') from None

def integer(v,label):
    if type(v) is not int: raise ValueError(label+' must be an integer')
    return v

def time_chain(prana):
    p=q(prana)
    if p<0:raise ValueError('nonnegative duration required')
    return {'prana':p,'vinadi':p/6,'nadi':p/360,'sidereal_day':p/21600,
            'diurnal_arcminutes':p,'verse_ids':['SS.1.11','SS.1.12']}

def angle_units(longitude_deg):
    total=q(longitude_deg)%360
    sign=int(total//30); within=total-sign*30; bhaga=int(within)
    minutes=(within-bhaga)*60; kala=int(minutes); vikala=(minutes-kala)*60
    return {'normalized_degrees':total,'rasi_zero_based':sign,'rasi_one_based':sign+1,
            'bhaga':bhaga,'kala':kala,'vikala':vikala,'verse_ids':['SS.1.27','SS.1.28']}

def day_counts():
    return {'sidereal_days':SIDEREAL,'civil_days':CIVIL,'lunar_months':LUNAR_MONTHS,
            'solar_months':SOLAR_MONTHS,'adhimasa':ADHIKA,'lunar_days':LUNAR_DAYS,
            'ksaya':KSAYA,'verse_ids':['SS.1.34','SS.1.35','SS.1.36','SS.1.37','SS.1.38','SS.1.39']}

def yuga_structure():
    ages={k:MY*n//10 for k,n in [('krta',4),('treta',3),('dvapara',2),('kali',1)]}
    twilight={k:Q(v,12) for k,v in ages.items()} # the two twilights together are 1/6 of the total; each is total/12
    return {'mahayuga_solar_years':MY,'ages_including_twilight':ages,'each_twilight_years':twilight,
            'main_age_years':{k:ages[k]-2*twilight[k] for k in ages},
            'manvantara_years':71*MY,'manvantara_sandhi_years':ages['krta'],
            'kalpa_years':14*71*MY+15*ages['krta'],'verse_ids':[f'SS.1.{i}' for i in range(15,23)],
            'twilight_reading':'two twilights together one sixth of the inclusive age; each one twelfth'}

def elapsed_creation():
    y=yuga_structure()['ages_including_twilight']
    end_krta_before_creation=6*71*MY+7*y['krta']+27*MY+y['krta']
    creation=47_400*360
    end=end_krta_before_creation-creation
    return {'end_krta_since_kalpa_start':end_krta_before_creation,'creation_years':creation,
            'end_krta_since_creation':end,'kali_start_since_creation':end+y['treta']+y['dvapara'],
            'verse_ids':['SS.1.22','SS.1.23','SS.1.24','SS.1.45','SS.1.46','SS.1.47']}

def ahargana(years,months,tithis):
    y,m,t=integer(years,'years'),integer(months,'months'),integer(tithis,'tithis')
    if y<0 or not 0<=m<12 or not 0<=t<30:raise ValueError('nonnegative elapsed years; months 0..11; tithis 0..29')
    solar=12*y+m
    adhika=solar*ADHIKA//SOLAR_MONTHS
    lunar=30*(solar+adhika)+t
    ksaya=lunar*KSAYA//LUNAR_DAYS
    return {'solar_months':solar,'adhika_months':adhika,'lunar_tithis':lunar,'omitted_tithis':ksaya,
            'civil_days':lunar-ksaya,'verse_ids':['SS.1.48','SS.1.49','SS.1.50'],
            'qualification':'specified traditional elapsed year/month/tithi origin, not regional civil date'}

def mean_motion(body):
    if body in REV: n,d,cycle=REV[body],CIVIL,'MAHAYUGA'
    elif body in KALPA_REV:n,d,cycle=KALPA_REV[body],1000*CIVIL,'KALPA'
    else:raise ValueError('unknown source revolution body')
    return {'body':body,'revolutions':n,'cycle':cycle,'cycle_civil_days':d,
            'daily_motion_degrees':Q(360*n,d),'period_days':Q(d,abs(n)),
            'verse_ids':['SS.1.29','SS.1.30','SS.1.31','SS.1.32','SS.1.33','SS.1.37','SS.1.41','SS.1.42','SS.1.43','SS.1.44']}

def mean_longitude(body,elapsed_civil_days,origin_deg):
    rate=mean_motion(body)['daily_motion_degrees']; t=q(elapsed_civil_days); origin=q(origin_deg)
    return {'body':body,'elapsed_civil_days':t,'explicit_origin_degrees':origin,
            'unwrapped_degrees':origin+t*rate,'mean_longitude_degrees':(origin+t*rate)%360,
            'verse_ids':['SS.1.53','SS.1.54'],
            'qualification':'caller declares phase origin; no invented historical epoch'}

def tatkalika(longitude_deg,daily_motion_deg,nadi):
    l,v,t=map(q,(longitude_deg,daily_motion_deg,nadi))
    return {'correction_degrees':v*t/60,'longitude_degrees':(l+v*t/60)%360,'verse_ids':['SS.1.67']}

def jupiter_year(revolutions,sign_zero_based):
    rev=integer(revolutions,'revolutions'); s=integer(sign_zero_based,'sign')
    if rev<0 or not 0<=s<12:raise ValueError('elapsed revolutions and sign 0..11 required')
    return {'cycle_index_zero_based_from_vijaya':(12*rev+s)%60,'verse_ids':['SS.1.55'],
            'qualification':'index relative to declared Vijaya origin; no named civil-year assignment'}

def pitr_day():
    return {'synodic_month_mean_civil_days':Q(CIVIL,LUNAR_MONTHS),
            'half_synodic_month_days':Q(CIVIL,2*LUNAR_MONTHS),'verse_ids':['SS.12.74','SS.14.14']}

def _table_sine(a,table):
    a=a%360
    quadrant=a%180
    folded=min(quadrant,180-quadrant)
    index=min(23,int(folded//Q(15,4)))
    fraction=(folded-index*Q(15,4))/Q(15,4)
    jya=(table[index]+fraction*(table[index+1]-table[index]))*(-1 if a>180 else 1)
    return jya,folded,index,fraction

def sine_sample(angle_deg,witness):
    if witness not in TABLES:raise ValueError('explicit supported sine witness required')
    table=TABLES[witness]; a=q(angle_deg)%360
    jya,folded,index,fraction=_table_sine(a,table)
    kojya,*_=_table_sine(a+90,table)
    return {'witness':witness,'radius':RADIUS,'folded_deg':folded,
            'segment_index':index,'segment_fraction':fraction,
            'jya':jya,'normalized_sine':jya/RADIUS,'kojya':kojya,'versine':RADIUS-kojya,
            'verse_ids':['SS.2.17','SS.2.18','SS.2.19','SS.2.20','SS.2.21','SS.2.22','SS.2.30','SS.2.31','SS.2.32'],
            'qualification':'exact interpolation and complementary versine of declared table; not a proof of every historical rounding convention'}

def inverse_sine_jya(jya,witness):
    if witness not in TABLES:raise ValueError('explicit supported sine witness required')
    x=q(jya); table=TABLES[witness]
    if abs(x)>RADIUS:raise ValueError('jyā outside radius')
    sign=-1 if x<0 else 1;a=abs(x)
    i=next(i for i in range(24) if a<=table[i+1])
    frac=(a-table[i])/(table[i+1]-table[i])
    return {'witness':witness,'principal_arc_degrees':sign*(i+frac)*Q(15,4),
            'verse_ids':['SS.2.33'],'qualification':'principal signed arc; other quadrant requires source context'}

def weekday_remainders(civil_days):
    a=integer(civil_days,'civil days')
    if a<0:raise ValueError('elapsed civil days must be nonnegative')
    return {'day_remainder_from_sunday':a%7,'months_elapsed_30_day':a//30,
            'years_elapsed_360_day':a//360,'month_lord_remainder':(2*(a//30)+1)%7,
            'year_lord_remainder':(3*(a//360)+1)%7,'verse_ids':['SS.1.51','SS.1.52'],
            'qualification':'source numerical remainders only; no regional local date assignment or inferred lord numbering'}

def desantara(daily_motion_deg,eastward_distance_yojana,local_circumference_yojana):
    motion,d,c=map(q,(daily_motion_deg,eastward_distance_yojana,local_circumference_yojana))
    if c<=0:raise ValueError('positive locally corrected circumference required')
    return {'signed_longitude_correction_deg':-motion*d/c,
            'signed_local_day_difference_nadi':60*d/c,'verse_ids':['SS.1.60','SS.1.61'],
            'qualification':'distance east positive; caller supplies source corrected circumference'}

def geo_longitude(observed_minus_computed_nadi,local_circumference_yojana):
    t,c=map(q,(observed_minus_computed_nadi,local_circumference_yojana))
    if c<=0:raise ValueError('positive locally corrected circumference required')
    return {'eastward_distance_yojana':t*c/60,'longitude_difference_deg':t*6,
            'direction':'EAST' if t>0 else 'WEST' if t<0 else 'MERIDIAN',
            'verse_ids':['SS.1.62','SS.1.63','SS.1.64','SS.1.65'],
            'qualification':'same eclipse phase and compatible local time inputs; not independently observed event times'}

def weekday_start(eastward_distance_yojana,local_circumference_yojana):
    d,c=map(q,(eastward_distance_yojana,local_circumference_yojana))
    if c<=0:raise ValueError('positive locally corrected circumference required')
    return {'signed_offset_from_local_midnight_nadi':-60*d/c,'verse_ids':['SS.1.66'],
            'qualification':'negative before midnight, positive after; source arithmetic, no civil calendar anchoring'}

def epoch_phase(body,elapsed_solar_years,explicit_origin_deg):
    motion=mean_motion(body)
    years=MY if motion['cycle']=='MAHAYUGA' else 1000*MY
    a=q(explicit_origin_deg)+360*q(elapsed_solar_years)*motion['revolutions']/years
    return {'body':body,'phase_degrees':a%360,'unwrapped_degrees':a,'verse_ids':['SS.1.57','SS.1.58'],
            'qualification':'declared phase origin only; not certification of historical epoch or all luminary origins'}

def earth_circumference_symbolic(diameter_yojana=1600):
    from decimal import Decimal,localcontext
    d=q(diameter_yojana)
    if d<=0:raise ValueError('positive diameter required')
    with localcontext() as ctx:
        ctx.prec=51
        decimal=str(Decimal(d.numerator)/Decimal(d.denominator)*Decimal(10).sqrt())
    return {'exact_coefficient':d,'radicand':10,'decimal_approximation_51_significant_digits':decimal,
            'verse_ids':['SS.1.59'],'qualification':'source circumference exactly diameter × sqrt(10), not modern π'}

SKY_ORBIT=324000*MOON*1000
def orbit_length(body):
    # SS XII.81–90 source circle model; inner planets use śīghrocca revolutions.
    name={'MERCURY':'MERCURY_SIGHROCCA','VENUS':'VENUS_SIGHROCCA'}.get(body,body)
    if name not in REV:raise ValueError('explicit supported mahayuga revolution body required')
    n=abs(REV[name])
    return {'body':body,'rotor':name,
            'circle_role':('SIGHROCCA_CIRCLE' if name.endswith('_SIGHROCCA') else
                           'AUXILIARY_PHASE_CIRCLE' if name in ('MOON_APOGEE','MOON_NODE') else 'MEAN_GRAHA_CIRCLE'),
            'sky_orbit_yojana':SKY_ORBIT,'source_orbit_yojana':Q(SKY_ORBIT,1000*n),
            'mean_graha_orbit_yojana':Q(SKY_ORBIT,1000*REV[name.split('_')[0]+'_MEAN']) if name.endswith('_SIGHROCCA') else None,
            'verse_ids':['SS.12.81','SS.12.82','SS.12.85','SS.12.86','SS.12.87','SS.12.88','SS.12.89','SS.12.90'],
            'qualification':'traditional source orbital circumference; not modern distance or physical orbit'}

def angular_motion(orbit_yojana):
    o=q(orbit_yojana)
    if o<=0:raise ValueError('positive source orbit required')
    linear=Q(324000*MOON,CIVIL)
    return {'common_source_linear_speed_yojana_day':linear,'motion_arcminutes_day':linear*21600/o,
            'verse_ids':['SS.1.25','SS.1.26','SS.12.75','SS.12.76','SS.12.77','SS.12.82','SS.12.83'],
            'qualification':'exact ratio derived from source lunar orbit, not rounded 11858.72 or physical linear speeds'}

def orbit_height(orbit_yojana,earth_diameter_yojana,earth_circumference_yojana):
    o,d,c=map(q,(orbit_yojana,earth_diameter_yojana,earth_circumference_yojana))
    if min(o,d,c)<=0:raise ValueError('positive source dimensions required')
    diameter=o*d/c
    return {'orbit_diameter_yojana':diameter,'height_yojana':(diameter-d)/2,'verse_ids':['SS.12.84'],
            'qualification':'exact given supplied circumference; source cosmographic construction'}

def sine_recursion(witness):
    if witness not in TABLES:raise ValueError('explicit witness required')
    # Explicit unrounded literal difference recurrence; do not pretend the
    # discrete printed sequence necessarily uses this rounding interpretation.
    table=TABLES[witness]; vals=[Q(0),Q(225)];diff=Q(225)
    for _ in range(2,25):
        diff-=vals[-1]/225
        vals.append(vals[-1]+diff)
    return {'witness':witness,'unrounded_recurrence':vals,'declared_table':table,
            'difference_from_printed':[v-t for v,t in zip(vals,table)],
            'verse_ids':['SS.2.15','SS.2.16'],'qualification':'unrounded recurrence diagnostic; historical rounding and reading unresolved'}

def planet_day(motion_arcminutes_day,sign_rising_prana):
    v,r=map(q,(motion_arcminutes_day,sign_rising_prana))
    if r<=0:raise ValueError('positive sign rising time required')
    day=21600+v*r/1800
    if day<=0:raise ValueError('result outside valid source day domain')
    return {'planet_day_prana':day,'motion_correction_prana':v*r/1800,'verse_ids':['SS.2.59'],
            'qualification':'supplied signed motion and traditional rising time, source approximation'}

def panchanga_angles(sun_longitude_deg,moon_longitude_deg):
    sun,moon=map(q,(sun_longitude_deg,moon_longitude_deg));l=(moon%360)*60
    elong=((moon-sun)%360)*60;sum_angle=((moon+sun)%360)*60
    return {'nakshatra_index_zero_based':int(l//800),'tithi_index_zero_based':int(elong//720),
            'yoga_index_zero_based':int(sum_angle//800),'karana_half_tithi_index_zero_based':int(elong//360),
            'remaining_arcmin_to_next_nakshatra':800-l%800,'remaining_arcmin_to_next_tithi':720-elong%720,
            'remaining_arcmin_to_next_yoga':800-sum_angle%800,'remaining_arcmin_to_next_karana':360-elong%360,
            'verse_ids':['SS.2.64','SS.2.65','SS.2.66','SS.2.67','SS.2.68','SS.2.69'],
            'qualification':'angular classification only; exact boundary means time to NEXT boundary; no sunrise date ownership or karana name'}

def panchanga_linear_end(sun_longitude_deg,moon_longitude_deg,sun_true_motion_arcmin_day,moon_true_motion_arcmin_day):
    out=panchanga_angles(sun_longitude_deg,moon_longitude_deg)
    sun,moon=map(q,(sun_true_motion_arcmin_day,moon_true_motion_arcmin_day))
    rates={'nakshatra':moon,'tithi':moon-sun,'yoga':moon+sun,'karana':moon-sun}
    if min(rates.values())<=0:raise ValueError('positive forward relative source rates required')
    return {'next_boundary_nadi':{k:out['remaining_arcmin_to_next_'+k]*60/r for k,r in rates.items()},
            'source_angular_values':out,'verse_ids':['SS.2.64','SS.2.65','SS.2.66','SS.2.67','SS.2.68','SS.2.69','SS.1.67'],
            'qualification':'source constant-motion estimate, not a continuously refined event root'}

OPERATORS = {x.__name__:x for x in (time_chain,angle_units,day_counts,yuga_structure,elapsed_creation,ahargana,
    mean_motion,mean_longitude,tatkalika,jupiter_year,pitr_day,sine_sample,inverse_sine_jya,
    weekday_remainders,desantara,geo_longitude,weekday_start,epoch_phase,earth_circumference_symbolic,
    orbit_length,angular_motion,orbit_height,sine_recursion,planet_day,panchanga_angles,panchanga_linear_end)}
