"""SS I.29–58: exact source phase laws and separately declared calendar axes.
No bīja, fitted phase, historical TT/UT conversion or V4 default change.
"""
from fractions import Fraction as Q
from . import exact as e

PROFILE = 'SS_SOURCE_RULES_V3'
AXES = {
    'KALI_CIVIL_AHARGANA': Q(0),
    'ICRE_DECLARED_JD_TT_APPROX': Q('588465.5'),
    'R94_NOMINAL_JD': Q('588465.5') - Q(75*60+46,60*360),
}
# Offsets describe separate coordinates, not a physical historical time conversion.
WEEK = ('Sun','Moon','Mars','Mercury','Jupiter','Venus','Saturn')
KRTA_YEARS = e.elapsed_creation()['end_krta_since_creation']
KALI_YEARS = e.elapsed_creation()['kali_start_since_creation']
KALI_DAYS = Q(KALI_YEARS*e.CIVIL,e.MY)
KRTA_DAYS = Q(KRTA_YEARS*e.CIVIL,e.MY)
assert KALI_DAYS.denominator == KRTA_DAYS.denominator == 1
BODIES = ('SUN','MOON','MERCURY','VENUS','MARS','JUPITER','SATURN')
INNER = ('MERCURY','VENUS')
PLANETS = BODIES[2:]

def rational(x):
    if isinstance(x,float): raise ValueError('use exact integer or decimal/rational string, not binary float')
    return e.q(x)

def phase_from_creation(body, days):
    """The full creation-day law; reduce before any floating evaluation."""
    rate=e.mean_motion(body)['daily_motion_degrees']
    return (rational(days)*rate)%360

def epoch_anchors():
    keys=tuple(e.REV)+tuple(e.KALPA_REV)
    krta={k:phase_from_creation(k,KRTA_DAYS) for k in keys}
    kali={k:phase_from_creation(k,KALI_DAYS) for k in keys}
    return {'krta_elapsed_solar_years':KRTA_YEARS,'kali_elapsed_solar_years':KALI_YEARS,
            'krta_elapsed_civil_days':int(KRTA_DAYS),'kali_elapsed_civil_days':int(KALI_DAYS),
            'krta_phases_deg':krta,'kali_phases_deg':kali,
            'krta_to_kali_elapsed_days':KALI_DAYS-KRTA_DAYS,
            'epoch_axis_origins':AXES,
            'nominal_icre_minus_r94_day':AXES['ICRE_DECLARED_JD_TT_APPROX']-AXES['R94_NOMINAL_JD'],
            'verse_ids':['SS.1.29–44','SS.1.45–54','SS.1.56–58'],
            'qualification':'Exact mean phases at text-defined epochs, not independently observed conjunctions or reconstructed absolute historical time.'}

def elapsed_day(value,axis):
    if axis not in AXES:raise ValueError('explicit source time axis required')
    return rational(value)-AXES[axis]

def phase_state(value,axis):
    t=elapsed_day(value,axis)
    p={k:phase_from_creation(k,KALI_DAYS+t) for k in tuple(e.REV)+tuple(e.KALPA_REV)}
    bodies={}
    for b in BODIES:
        mean=p[b+'_MEAN'] if b in INNER else p[b]
        aps=p['MOON_APOGEE'] if b=='MOON' else p[b+'_APSIS']
        nd=p['MOON_NODE'] if b=='MOON' else p.get(b+'_NODE')
        c=(p[b+'_SIGHROCCA'] if b in INNER else p['SUN']) if b in PLANETS else None
        bodies[b]={'mean_longitude_deg':mean,'apsis_deg':aps,'node_deg':nd,'sighrocca_deg':c}
    return {'axis':axis,'elapsed_kali_civil_days':t,'elapsed_creation_civil_days':KALI_DAYS+t,
            'phases_deg':p,'grahas':bodies,'rahu_deg':p['MOON_NODE'],
            'ketu_deg':(p['MOON_NODE']+180)%360,
            'verse_ids':['SS.1.29–44','SS.1.53–58']}

def ahargana_calendar(years,months,tithis,*,year_origin,intercalation_adjustment):
    """I.48–51: distinguish mean intercalation and explicitly supplied +1.
    Commentator 1.51.1 permits +1 when actual adhika has occurred but the mean
    quotient has not yet counted it. No automatic calendar naming/observation.
    """
    y=e.integer(years,'years');m=e.integer(months,'months');t=e.integer(tithis,'tithis')
    a=e.integer(intercalation_adjustment,'intercalation adjustment')
    if year_origin not in ('CREATION_COMPLETION','KALI_START','KRTA_END'):
        raise ValueError('explicit traditional year origin required')
    if y<0 or not 0<=m<12 or not 0<=t<30 or a not in (0,1):
        raise ValueError('elapsed year/month/tithi and explicit mean or one extra adhika required')
    offset={'CREATION_COMPLETION':0,'KALI_START':KALI_YEARS,'KRTA_END':KRTA_YEARS}[year_origin]
    base=e.ahargana(y+offset,m,t)
    solar=base['solar_months']; adhika=base['adhika_months']+a
    lunar=30*(solar+adhika)+t
    skipped=lunar*e.KSAYA//e.LUNAR_DAYS; days=lunar-skipped
    return {'year_origin':year_origin,'years_elapsed_since_creation':y+offset,'solar_months':solar,
            'mean_adhika_months':base['adhika_months'],'intercalation_adjustment':a,
            'adhika_months_used':adhika,'adhika_fraction':Q(solar*e.ADHIKA,e.SOLAR_MONTHS)%1,
            'lunar_tithis':lunar,'omitted_tithis':skipped,
            'omitted_fraction':Q(lunar*e.KSAYA,e.LUNAR_DAYS)%1,
            'creation_ahargana':days,'kali_ahargana':days-int(KALI_DAYS),
            'delta_from_mean_days':days-base['civil_days'],
            'mean_creation_ahargana':base['civil_days'],'lords':weekday_lords(days),
            'qualification':'Traditional elapsed months exclude extra month from regular enumeration. +1 requires independently known observed intercalation. No civil-calendar conversion.',
            'verse_ids':['SS.1.48','SS.1.49','SS.1.50','SS.1.51','SS.1.52']}

def weekday_lords(creation_ahargana):
    """I.51–52; completed versus current ordinals kept separately."""
    n=e.integer(creation_ahargana,'creation ahargana')
    if n<0:raise ValueError('nonnegative creation day count required')
    m,y=n//30,n//360
    return {'creation_ahargana':n,'day_current':WEEK[n%7],
            'day_completed':WEEK[(n-1)%7] if n else None,
            'month_current':WEEK[(2*m)%7],'year_current':WEEK[(3*y)%7],
            'day_ordinal_one_based':n+1,'month_ordinal_one_based':m+1,'year_ordinal_one_based':y+1,
            'month_lord_ordinal_mod_7':(2*m+1)%7,'year_lord_ordinal_mod_7':(3*y+1)%7,
            'qualification':'30- and 360-day blocks, not named regional lunar or solar month/year.'}

def jupiter_cycle_from_days(creation_ahargana):
    d=rational(creation_ahargana)
    if d<0:raise ValueError('nonnegative creation ahargana required')
    x=d*e.REV['JUPITER']*12/e.CIVIL
    completed=int(x//1)
    return {'completed_signs':completed,'current_sign_index_zero_based':completed%12,
            'current_cycle_index_zero_based_from_vijaya':completed%60,
            'current_cycle_ordinal_one_based_from_vijaya':completed%60+1,
            'fraction_of_current_jupiter_year':x%1,
            'source_jupiter_year_civil_days':Q(e.CIVIL,12*e.REV['JUPITER']),
            'verse_ids':['SS.1.55'],'qualification':'Mean Jupiter year, not XIV.17 heliacal year.'}

OPERATORS = {f.__name__:f for f in (epoch_anchors,phase_state,ahargana_calendar,weekday_lords,jupiter_cycle_from_days)}
