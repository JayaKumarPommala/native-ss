"""Source-qualified replay of Burgess's 6 February 1860 lunar example.

The book's printed calendar inputs and printed day disagree. Strict mode stops
at that boundary; printed-day mode makes the competing witness explicit.
Neither mode changes SS constants, epochs or default engine behavior.
"""
import logging
import math
from fractions import Fraction as Q
from scipy.optimize import brentq
from . import diagnostics as diag, epoch_rules as ep, exact as e, r94_workflows as r, ss_only
from ss_recovered import ss_source_eclipse_rules as iv

PRINTED_DAY=1811981
SIDEREAL_TO_CIVIL=Q(e.CIVIL,e.SIDEREAL)
MERIDIAN_SIDEREAL_DAYS=Q('0.42453')
W='V4_DECLARED'


def _dms(s,d,m=0,sec=0):return 30*s+d+m/60+sec/3600
def _wrap(v):return (v+180)%360-180


def visual_collation():
    """Readings checked against the 1935 reprint, not a second manuscript.

    The printed 724 propagates into the one-pass inner half-durations.  This
    reconstructs the arithmetic using Burgess's own rounded inputs; it does
    not change the eclipse algorithm, constants, or the uncollated 1860 original.
    """
    radius=27+55/60
    speed=793+48/60
    latitudes=(14+36/60,18+13/60)
    printed=(1+42/60+3/360,1+29/60+4/360)
    def duration(square,latitude):return 60*math.sqrt(square-latitude**2)/speed
    contacts=[{'side':side,'printed_latitude_arcmin':lat,'printed_half_ghati':target,
               'reconstructed_from_printed_724_ghati':duration(724,lat),
               'corrected_square_same_latitude_ghati':duration(radius**2,lat)}
              for side,lat,target in zip(('immersion','emergence'),latitudes,printed)]
    result={'source':'1935 Calcutta reprint, Appendix pp. 339–340, 347–350; PDF pages 392–393, 400–403',
            'source_sha256':'f765db0ab38947af21e394d2ceac308712d05d571e01b7827128c13656d2d231',
            'printed_calendar':{'elapsed_kali_years':4960,'elapsed_months':10,'elapsed_tithis':14,'ahargana':1811981},
            'half_difference_arcmin':radius,'printed_square_arcmin2':724,
            'correct_square_arcmin2':radius**2,'one_pass_contacts':contacts,
            'status':'PRINTED_SQUARE_ARITHMETIC_ERROR',
            'qualification':'Visual collation of this reprint only. Same-latitude correction isolates the arithmetic; a complete corrected contact calculation must recompute latitude and iterate. Original 1860 journal image not collated.'}
    diag.event('burgess.visual_collation',logging.DEBUG,collation=result)
    return result


def replay(*,boundary='STRICT_PRINTED'):
    """Replay the worked example with explicit calendar disagreement handling."""
    if boundary not in ('STRICT_PRINTED','PRINTED_DAY'):
        raise ValueError('choose STRICT_PRINTED or PRINTED_DAY')
    literal=ep.ahargana_calendar(4960,10,14,year_origin='KALI_START',intercalation_adjustment=0)
    # The .42453 meridian fraction is of a sidereal day in the cited example.
    local_midnight=r.EPOCH+PRINTED_DAY+MERIDIAN_SIDEREAL_DAYS*SIDEREAL_TO_CIVIL
    core=r.Core(W,manda_witness=W)
    sun=core.corrected(local_midnight,'Sun')['longitude_deg']
    moon=core.corrected(local_midnight,'Moon')['longitude_deg']
    elapsed_tithis=int(((moon-sun)%360)//12)
    # I.48–50 uses mean intercalation and omitted-day counts. A true tithi
    # at another meridian and instant is not automatically the dated input.
    uj=r.EPOCH+PRINTED_DAY
    def tithi_at(t,kind):
        if kind=='mean':
            p=core.reduced(t);s,m=p['Sun'],p['Moon']
        else:
            s=core.corrected(t,'Sun')['longitude_deg'];m=core.corrected(t,'Moon')['longitude_deg']
        return ((m-s)%360)/12
    def boundary_after_ujjain(kind):
        root=brentq(lambda dt:tithi_at(uj+Q(str(dt)),kind)-14,0,1,xtol=1e-11)
        return root
    tithis={'ujjain_midnight_mean':tithi_at(uj,'mean'),
            'ujjain_midnight_true':tithi_at(uj,'true'),
            'washington_midnight_mean':tithi_at(local_midnight,'mean'),
            'washington_midnight_true':tithi_at(local_midnight,'true'),
            'mean_14_completion_days_after_ujjain_midnight':boundary_after_ujjain('mean'),
            'true_14_completion_days_after_ujjain_midnight':boundary_after_ujjain('true'),
            'qualification':'Source-model mean and corrected elongations and distinct meridians; fractional tithi is not a calendar day or independently observed historical time.'}
    actual=ep.ahargana_calendar(4960,10,elapsed_tithis,year_origin='KALI_START',intercalation_adjustment=0)
    calendar={'printed_elapsed_tithis':14,'printed_kali_day':PRINTED_DAY,
              'literal_calculated_kali_day':literal['kali_ahargana'],
              'literal_minus_printed_days':literal['kali_ahargana']-PRINTED_DAY,
              'source_tithis_elapsed_at_printed_washington_midnight':elapsed_tithis,
              'source_day_from_local_tithi_diagnostic':actual['kali_ahargana'],
              'source_day_from_local_tithi_diagnostic_qualification':'Legacy numerical diagnostic: this uses a local true tithi as a calendar input without proving the date/meridian relationship. It is not evidence of Burgess’s input or a valid general conversion.',
              'source_tithi_boundary_trace':tithis,
              'status':'CONFLICT' if literal['kali_ahargana']!=PRINTED_DAY else 'MATCH',
              'qualification':'Literal elapsed 14 versus printed day conflict; a local true tithi is not automatically the calendar date input at another meridian. Distinct times and origins are diagnostic, not proof of Burgess’s reasoning or a general one-day correction.'}
    diag.event('burgess.calendar',logging.DEBUG,**calendar)
    diag.event('burgess.tithi_boundary',logging.DEBUG,**tithis)
    if calendar['status']=='CONFLICT' and boundary=='STRICT_PRINTED':
        return {'status':'BLOCKED_CALENDAR_CONFLICT','boundary':boundary,'calendar':calendar,'stages':[]}
    rows=[]
    def check(stage,name,value,printed,unit,tolerance,*,circular=False,conditional=False):
        difference=_wrap(value-printed) if circular else value-printed
        row={'stage':stage,'quantity':name,'value':float(value),'printed':float(printed),'unit':unit,
             'difference':float(difference),'tolerance':float(tolerance),
             'status':('CONDITIONAL_PASS' if conditional else 'PASS') if abs(difference)<=tolerance else 'DISAGREES'}
        rows.append(row);diag.event('burgess.stage',logging.DEBUG,comparison=row)
    uj=r.EPOCH+PRINTED_DAY;p0=core.reduced(uj);p=core.reduced(local_midnight)
    for key,expect in (('Sun',_dms(9,23,17,1)),('Moon',_dms(3,9,44,19)),('Moon.apsis',_dms(10,13,43,1)),('Rahu',_dms(9,22,31,35))):
        check('II','ujjain_mean_'+key,p0[key],expect,'degrees',2/3600,circular=True)
    for key,expect in (('Sun',_dms(9,23,42,3)),('Moon',_dms(3,15,19,2)),
                       ('Moon.apsis',_dms(10,13,45,51)),('Sun.apsis',_dms(2,17,17,24)),('Rahu',_dms(9,22,30,14))):
        check('II','washington_mean_'+key,p[key],expect,'degrees',3/3600,circular=True)
    for body,truth,speed in (('Sun',_dms(9,25),60+48/60),('Moon',_dms(3,12,54),849+33/60)):
        check('III',body+'_true_midnight',core.corrected(local_midnight,body)['longitude_deg'],truth,'degrees',.6/60,circular=True)
        check('III',body+'_sidereal_daily_midnight',core.traditional_speed(local_midnight,body)*60*float(SIDEREAL_TO_CIVIL),speed,'arcmin/sidereal_day',3/60)
    session=r.Session(str(local_midnight),str(local_midnight+2),W,manda_witness=W)
    roots=session.events('FULL_MOON')['events']
    if len(roots)!=1:raise RuntimeError('expected exactly one source opposition')
    mid=roots[0]['jd'];nadi=float((mid-local_midnight)/SIDEREAL_TO_CIVIL*60)
    check('IV','opposition_since_mean_midnight',nadi,55+3/60,'sidereal_ghati',.02)
    pm=core.reduced(mid);s=core.corrected(mid,'Sun');m=core.corrected(mid,'Moon')
    for name,val,printed in (('Sun_true_opposition',s['longitude_deg'],_dms(9,25,56)),
                             ('Moon_true_opposition',m['longitude_deg'],_dms(3,25,56)),
                             ('Moon_node_opposition',pm['Rahu'],_dms(9,22,27,19))):
        check('IV/VII',name,val,printed,'degrees',1/60,circular=True)
    # Stage V is a conditional arithmetic replay of the source's stated
    # sunrise and equation-of-time components, not an independent site model.
    sunrise=(55+3/60)-(13/60)-(17+19/60)
    check('V','opposition_after_sunrise_from_printed_components',sunrise,37+31/60,'sidereal_ghati',1e-9,conditional=True)
    cara=ss_only.cara('-16.283333333333333','9.68','GRETIL_NUMBER_WORDS',planet_day_prana=21661)
    check('V','ascensional_difference',abs(float(cara['cara_prana'])),819,'prana',2,conditional=True)
    vs=core.traditional_speed(mid,'Sun')*float(SIDEREAL_TO_CIVIL)
    vm=core.traditional_speed(mid,'Moon')*float(SIDEREAL_TO_CIVIL)
    mean_s=float(r.RATES['Sun']*SIDEREAL_TO_CIVIL);mean_m=float(r.RATES['Moon']*SIDEREAL_TO_CIVIL)
    ds=iv.corrected_diameter(iv.SUN_D,vs,mean_s)
    dm=iv.lunar_angular_diameter(iv.corrected_diameter(iv.MOON_D,vm,mean_m))
    sh=iv.shadow_diameter(ds,vm,mean_m);umbra=sh['diameter_arcmin']
    check('VI','sun_diameter_yojana',ds,6702.81,'yojana',.4)
    check('VI','moon_angular_diameter',dm,34+41/60,'arcmin',.03)
    check('VI','shadow_angular_diameter',umbra,90+30/60,'arcmin',.03)
    beta=iv.lunar_latitude_for_core(core,m['longitude_deg'],pm['Rahu'])
    nodal_arc=abs(_wrap(m['longitude_deg']-pm['Rahu']+180))
    check('VII','moon_node_bhuja',nodal_arc,3+29/60,'degrees',1/60)
    jya=float(e.sine_sample(str(nodal_arc),W)['jya'])
    check('VII','moon_node_bhuja_jya',jya,209,'radius_units',1)
    mag=iv.magnitude(dm,umbra,beta)
    check('VII','moon_latitude',beta,-(16+25/60),'arcmin',.08)
    check('VII','raw_obscuration',mag['source_obscuration_arcmin'],46+12/60,'arcmin',.08)
    relative=(vm-vs)*60
    node_speed=-core.speed(mid,'Rahu')*float(SIDEREAL_TO_CIVIL)
    lat=iv.linear_motion_latitude(m['longitude_deg'],pm['Rahu'],vm,node_speed,witness=W)
    durations=iv.refine_durations(dm,umbra,relative,lat)
    for key,printed in (('external_first',4+39/60+2/360),('external_last',4+26/60+3/360),
                        ('internal_first',1+42/60+3/360),('internal_last',1+29/60+4/360)):
        check('VIII',key+'_half_duration',durations[key]['half_ghatika'],printed,'sidereal_ghati',.02)
    # IX and X check the source projection functions at explicitly printed
    # intermediate inputs, not a recreation of the full hour-angle pipeline.
    for label,hour,lon,expected in (('middle',-(26+57/60),136+21/60,-.50),
                                    ('first',-(49+36/60),135+15/60,10.03),
                                    ('last',-(5+20/60),137+24/60,-11.93)):
        z=iv.valana(38+54/60,hour,lon)
        check('IX',label+'_valana_at_printed_inputs',z['valana_signed_angula'],expected,'angula',.05,conditional=True)
    scale=iv.projection_scale(2*6416,4495,[dm,umbra])
    check('X','projection_scale_at_printed_inputs',scale['arcmin_per_angula'],3.7,'arcmin/angula',.005,conditional=True)
    evidence=visual_collation()
    arithmetic={'half_difference_arcmin':evidence['half_difference_arcmin'],
                'computed_square_arcmin2':evidence['correct_square_arcmin2'],
                'searchable_transcription_square_arcmin2':724,
                'visually_confirmed_printed_square_arcmin2':724,
                'status':evidence['status'],'one_pass_contacts':evidence['one_pass_contacts'],
                'qualification':evidence['qualification']}
    diag.event('burgess.arithmetic_conflict',logging.DEBUG,**arithmetic)
    return {'status':'CONDITIONAL_REPLAY_CALENDAR_CONFLICT','boundary':boundary,'calendar':calendar,
            'stages':rows,'source_opposition_nominal_jd':str(mid),'source_classification':mag['classification'],
            'printed_example_classification':'total','burgess_reported_actual_classification':'partial',
            'contact_arithmetic':arithmetic,
            'qualification':'Published rounded worked calculation; conditional replay of printed day, not historical observation or calibration.'}
