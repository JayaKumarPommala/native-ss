"""SS II, III, XII source geometry: named coordinates, not calibrated orbits.

Retain both the source tabular arc and the continuous interpretation of its
same jyā ratio. Do not feed distances, projected RA/declination or obliquity
back into the already geocentric longitude correction.
"""
from fractions import Fraction as Q
import math
import logging
from . import exact as e, ss_only, epoch_rules, planet_rules

LOG = logging.getLogger('ss.geometry_rules')
PROFILE = 'SS_GEOMETRY_TRACE_V1'
MODES = ('SS_TABULAR', 'SS_CONTINUOUS', 'CALLER_SUPPLIED')
PARAMAKRANTI_JYA = 1397  # SS II.28, also used by the existing source declination
# Independent transcription of XII.85–89; retain discrepancies, not fitted rates.
PRINTED = {
    'MOON': 324000, 'MERCURY_SIGHROCCA': 1043209, 'VENUS_SIGHROCCA': 2664637,
    'SUN': 4331500, 'MERCURY_MEAN': 4331500, 'VENUS_MEAN': 4331500,
    'MARS': 8146909, 'MOON_APOGEE': 38328484, 'JUPITER': 51375764,
    'MOON_NODE': 80572864, 'SATURN': 127668255, 'ASTERISMS': 259890012,
}

def obliquity(witness):
    key=ss_only.wkey(witness)
    arc=e.inverse_sine_jya(PARAMAKRANTI_JYA,key)['principal_arc_degrees']
    table=e.TABLES[key]
    i=next(i for i in range(24) if table[i]<=PARAMAKRANTI_JYA<=table[i+1])
    smooth=math.degrees(math.asin(PARAMAKRANTI_JYA/e.RADIUS))
    return {'witness':witness,'paramakranti_jya':PARAMAKRANTI_JYA,'trijya':e.RADIUS,
            'table_lower_arc_deg':float(Q(15,4)*i),'table_upper_arc_deg':float(Q(15,4)*(i+1)),
            'table_lower_jya':table[i],'table_upper_jya':table[i+1],
            'ss_tabular_deg':float(arc),'ss_tabular_exact':str(arc),'ss_continuous_deg':smooth,
            'tabular_minus_continuous_arcsec':(float(arc)-smooth)*3600,
            'epoch_dependent':False,'verse_ids':['SS.2.17–22','SS.2.28','SS.2.32–33'],
            'qualification':'Fixed maximum declination in SS; not an epoch-dependent physical tilt or age estimate.'}

def resolve_obliquity(req,witness):
    info=obliquity(witness)
    mode=req.get('obliquity_mode','CALLER_SUPPLIED' if 'obliquity_deg' in req else 'SS_TABULAR')
    if mode not in MODES:raise ValueError('obliquity_mode must be SS_TABULAR, SS_CONTINUOUS or CALLER_SUPPLIED')
    if mode=='CALLER_SUPPLIED':
        val=req.get('obliquity_deg')
        if isinstance(val,bool) or val is None:raise ValueError('CALLER_SUPPLIED requires obliquity_deg')
        try:eps=float(val)
        except (TypeError,ValueError,OverflowError):raise ValueError('invalid obliquity_deg') from None
        if not math.isfinite(eps) or not .001<=eps<=89.999:raise ValueError('obliquity outside supported range')
    else:
        if 'obliquity_deg' in req:raise ValueError('SS obliquity mode derives the angle; omit obliquity_deg')
        eps=info['ss_tabular_deg' if mode=='SS_TABULAR' else 'ss_continuous_deg']
    return eps,{**info,'geometry_mode':mode,'geometry_obliquity_deg':eps,
                'geometry_is_epoch_constraint':False}

def coordinate_origin(req):
    # No unsupported origin is silently reinterpreted as geocentric.
    origin=req.get('coordinate_origin','GEOCENTRIC')
    if origin!='GEOCENTRIC':
        raise ValueError('SS longitude inputs must be GEOCENTRIC; heliocentric, topocentric and apparent corrections require separate identified observations')
    return {'coordinate_origin':origin,
            'input_origin_basis':'EXPLICIT' if 'coordinate_origin' in req else 'LEGACY_ASSUMED_GEOCENTRIC',
            'longitude_coordinate':'ECLIPTIC_LONGITUDE',
            'nirayana_to_tropical':'lambda_tropical = (lambda_nirayana + ayana) mod 360',
            'tropical_to_nirayana':'lambda_nirayana = (lambda_tropical - ayana) mod 360',
            'site_longitude_changes_geocentric_longitude_at_fixed_native_day':False,
            'topocentric_parallax_applied':False,
            'qualification':'Longitude frame/origin must come from the observations; no automatic inference of their provenance.'}

def frame_trace(native_day,sign):
    t=epoch_rules.rational(native_day)
    if type(sign) is not int or sign not in (-1,1):raise ValueError('explicit ayana_sign -1 or +1 required')
    a=ss_only.ayanamsa(t,first_correction='ADD' if sign==1 else 'SUBTRACT')
    creation=ss_only.ayanamsa(epoch_rules.KALI_DAYS+t,first_correction='ADD' if sign==1 else 'SUBTRACT')
    if a['ayanamsa_deg']!=creation['ayanamsa_deg']:raise ArithmeticError('creation and Kali ayana axes disagree')
    return {'native_day_exact':str(t),'creation_day_exact':str(epoch_rules.KALI_DAYS+t),
            'ayana_argument_deg':float(a['argument_deg']),'signed_bhuja_deg':float(a['signed_bhuja_deg']),
            'ayana_deg':float(a['ayanamsa_deg']),'ayana_sign':sign,'epoch_axes_agree':True,
            'cycle_days_exact':str(Q(e.CIVIL,600)),'cycle_solar_years':e.MY//600,
            'range_deg':[-27,27],'verse_ids':['SS.3.9–12'],
            'qualification':'Epoch-dependent signed libration; not a changing obliquity, modern precession or fitted ayanamsa.'}

def kaksa():
    # XII.81–84: circumference/revolutions, then diameter-to-circumference
    # ratio sqrt(10), as specified in I.59. Asterism circle = 60 solar
    # circumferences (XII.89; Ranganatha). Auxiliary circles are not discs.
    rows=[]
    for k,printed in PRINTED.items():
        if k=='ASTERISMS':
            c=Q(e.SKY_ORBIT,1000*e.SUN)*60
            role='STELLAR_CIRCLE'
        else:
            c=e.orbit_length(k)['source_orbit_yojana']
            role=('SIGHROCCA_CIRCLE' if k.endswith('_SIGHROCCA') else
                  'AUXILIARY_PHASE_CIRCLE' if k in ('MOON_APOGEE','MOON_NODE') else 'MEAN_GRAHA_CIRCLE')
        r=float(c)/(2*math.sqrt(10))
        residual=c-printed
        rows.append({'rotor':k,'role':role,'circumference_yojana_exact':str(c),
                     'circumference_yojana':float(c),'printed_circumference_yojana':printed,
                     'derived_minus_printed_yojana':float(residual),
                     'printed_agrees_nearest_integer':round(c)==printed,
                     'center_radius_yojana':r,'height_above_earth_surface_yojana':r-800.,
                     'qualification':'Source circle geometry; auxiliary circles are not planetary distances.'})
        if round(c)!=printed:LOG.warning('KAKSA_PRINTED_DISCREPANCY rotor=%s calculated=%s printed=%d',k,float(c),printed)
    return {'rows':rows,'akasha_kaksa_yojana_exact':str(e.SKY_ORBIT),
            'earth_diameter_yojana':1600,'circumference_diameter_ratio':'sqrt(10)',
            'verse_ids':['SS.1.59','SS.12.81–90'],
            'qualification':'Mean and śīghrocca circles must not be conflated or interpreted as modern heliocentric orbits.'}

def delta(a,b):return (a-b+180)%360-180

def projection(native_day,body,witness,sign,eps):
    """Return the SS stage and explicit spherical reconstruction side by side."""
    t=epoch_rules.rational(native_day)
    if type(sign) is not int or sign not in (-1,1):raise ValueError('explicit ayana_sign -1 or +1 required')
    if not math.isfinite(eps) or not .001<=eps<=89.999:raise ValueError('invalid geometric obliquity')
    p=ss_only.planet_state(t,body,witness,motion_radius='TRIJYA')
    ay=ss_only.ayanamsa(t,first_correction='ADD' if sign==1 else 'SUBTRACT')['ayanamsa_deg']
    lon=p['true_longitude_deg']; beta=p['latitude_arcmin']/60; tropical=(lon+ay)%360
    l,b,tilt=map(math.radians,(float(tropical),float(beta),eps))
    x,y,z=math.cos(b)*math.cos(l),math.cos(b)*math.sin(l),math.sin(b)
    ey,ez=y*math.cos(tilt)-z*math.sin(tilt),y*math.sin(tilt)+z*math.cos(tilt)
    ra=math.degrees(math.atan2(ey,x))%360;dec=math.degrees(math.atan2(ez,math.hypot(x,ey)))
    # Explicit source additive approximation (II.58), not the spherical result.
    source=planet_rules.declination(lon,ay,p['latitude_arcmin'],ss_only.wkey(witness))
    sdec=float(source['source_true_declination_deg'])
    row={'body':body,'mean_deg':float(p['mean_state']['mean_longitude_deg']),
         'manda_apsis_deg':float(p['mean_state']['apsis_deg']),
         'mean_node_deg':None if p['mean_state']['node_deg'] is None else float(p['mean_state']['node_deg']),
         'sighrocca_deg':None if p['mean_state']['sighrocca_deg'] is None else float(p['mean_state']['sighrocca_deg']),
         'corrected_node_deg':None if p['corrected_node_deg'] is None else float(p['corrected_node_deg']),
         'latitude_argument_deg':None if p['latitude_argument_deg'] is None else float(p['latitude_argument_deg']),
         'viksepa_arcmin':float(p['latitude_arcmin']),'mean_viksepa_arcmin':planet_rules.BETA[body],
         'nirayana_deg':float(lon),'tropical_deg':float(tropical),'ayana_deg':float(ay),
         'ecliptic_latitude_deg':float(beta),'ecliptic_unit_xyz':[x,y,z],
         'equatorial_unit_xyz':[x,ey,ez],'right_ascension_deg':ra,
         'spherical_declination_deg':dec,'ss_additive_declination_deg':sdec,
         'spherical_minus_source_declination_deg':dec-sdec,
         'longitude_frame_roundtrip_deg':delta(float(tropical-ay),float(lon)),
         'sighra_triangle':None,
         'latitude_radius_jya':None if body=='SUN' else e.RADIUS if body=='MOON' else None,
         'qualification':'Native ecliptic longitude and source vikṣepa; spherical RA/declination are a separately identified geometric interpretation.'}
    if body in epoch_rules.PLANETS:
        s=p['stages']['fourth_sighra'];j,k,h=map(float,(s['bhujaphala_jya'],s['kotiphala_jya'],s['hypotenuse_approx']))
        w=float(p['stages']['manda_corrected_longitude_deg']);eq=float(s['equation_deg'])
        atan=math.degrees(math.atan2(j,e.RADIUS+k))
        row['latitude_radius_jya']=h
        row['sighra_triangle']={'base_longitude_deg':w,'bhujaphala_jya':j,'kotiphala_jya':k,
            'radial_side_jya':e.RADIUS+k,'hypotenuse_jya':h,
            'ss_tabular_equation_deg':eq,'continuous_vector_equation_deg':atan,
            'continuous_minus_tabular_arcsec':(atan-eq)*3600,
            'triangle_norm_residual_jya':math.hypot(j,e.RADIUS+k)-h,
            'tabular_longitude_reconstruction_error_deg':delta(w+eq,float(lon)),
            'qualification':'Final SS triangle is already geocentric; continuous vector angle is diagnostic only, never a second longitude correction.'}
    return row

def run_geometry_trace(req):
    allowed={'mode','profile','native_day','witness','ayana_sign','obliquity_mode','obliquity_deg','coordinate_origin'}
    if not isinstance(req,dict) or set(req)-allowed or req.get('mode')!='ss_geometry_trace' or req.get('profile',PROFILE)!=PROFILE or 'native_day' not in req:
        raise ValueError('invalid SS geometry trace request')
    t=epoch_rules.rational(req['native_day'])
    if abs(t)>5000000:raise ValueError('native day outside trace range')
    w=req.get('witness','GRETIL_NUMBER_WORDS');sign=req.get('ayana_sign',-1)
    eps,obl=resolve_obliquity(req,w);origin=coordinate_origin(req);fr=frame_trace(t,sign)
    ps=[projection(t,b,w,sign,eps) for b in epoch_rules.BODIES]
    LOG.info('SS_GEOMETRY_TRACE witness=%s day=%s obliquity_mode=%s ayana=%g',w,t,obl['geometry_mode'],fr['ayana_deg'])
    for p in ps:
        LOG.debug('SS_PROJECTION body=%s nirayana=%g tropical=%g viksepa=%g source_dec=%g spherical_dec=%g',p['body'],p['nirayana_deg'],p['tropical_deg'],p['viksepa_arcmin'],p['ss_additive_declination_deg'],p['spherical_declination_deg'])
    return {'profile':PROFILE,'status':'SOURCE_GEOMETRY_TRACED','witness':w,'coordinate_system':origin,'obliquity':obl,
            'frame':fr,'kaksa':kaksa(),'grahas':ps,
            'qualification':'Source arithmetic and separated geometric reconstruction, not observational certification.'}
