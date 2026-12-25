"""Idempotent SS-only binding audit. Never overwrite Sanskrit or earlier evidence."""
from pathlib import Path
from collections import Counter
import csv,json,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'optimized'))
from ss_accuracy.ss_only import OPERATORS
def read(n):
    with (ROOT/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(n,rs):
    with (ROOT/n).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
# Every formula group gets an active SS-only binding; the earlier bindings
# remain evidence, not dependencies. Multiple groups may share an operation.
mapping='''
ahargana ahargana_calendar
altitude altitude
amplitude amplitude
angle_units angle_units source_sphere_order
angular_motion angular_motion
arc_from_sine inverse_sine_jya
armillary armillary
ayana_season ayana_season
ayanamsa ayanamsa
bhujantara bhujantara
cara cara
cities cities
clocks water_clock
conj_status conjunction
conjunction conjunction conjunction_scan
contacts r94_eclipse_pipeline r94_atomic_rule
corner_altitude corner_altitude
correction_sequence planet_state
crescent crescent
day_counts day_counts
decl_from_agra decl_from_agra
declination declination
desantara desantara
diameters diameters
digits r94_eclipse_pipeline r94_atomic_rule
directions directions
drkkarma drkkarma
earth_circumference earth_circumference_symbolic
eclipse_colour r94_eclipse_pipeline r94_atomic_rule
eclipse_condition r94_syzygies r94_eclipse_pipeline r94_atomic_rule
eclipse_magnitude r94_eclipse_pipeline r94_atomic_rule
elapsed elapsed_creation
epoch epoch_anchors
equation_sign correction
gandanta gandanta
geo_longitude geo_longitude
gnomon gnomon
gnomon_demo gnomon_demo
grasa_at r94_eclipse_pipeline r94_atomic_rule
half_duration r94_duration_rule r94_eclipse_pipeline r94_atomic_rule
height orbit_height
heliacal_days heliacal
heliacal_kalamsa heliacal
heliacal_rule heliacal
horn horn
hour_angle_from_shadow hour_angle_from_shadow
jupiter_cycle jupiter_year jupiter_cycle_from_days
jupiter_year jupiter_heliacal_year
kalamsa heliacal
ksetramsa ksetramsa
lagna lagna
lambana r94_parallax_rule r94_atomic_rule
latitude latitude_from_stage
latitude_direction latitude_from_stage
latitude_from_shadow latitude_from_shadow
lords lords source_sphere_order
lunar_eclipse r94_eclipse_pipeline
madhyalagna madhyalagna
manda correction
mean_from_true mean_from_true
mean_longitude mean_longitude phase_state
measures measures
meeting_kind meeting_kind conjunction_appearance
month_names month_names
moon_bright moon_bright
moon_rise_set moon_rise_set
motion_class motion_classes station_rule
nati r94_parallax_rule r94_atomic_rule
noon_shadow noon_shadow
noon_shadow_dir noon_shadow_dir
observed_ayanamsa observed_ayanamsa
orbit orbit_length
overhead_sun overhead_sun
panchanga panchanga_angles
panchanga_end panchanga_linear_end
parallax_full r94_parallax_rule r94_atomic_rule
pata pata_duration mahapata
perceptible r94_eclipse_pipeline r94_atomic_rule
phase_on_path r94_eclipse_pipeline r94_atomic_rule
pitr_day pitr_day
pitr_paksa pitr_paksa
planet_day planet_day
planet_diameters planet_diameters
polar_day cara
pole pole
prime_vertical prime_vertical
projection r94_eclipse_pipeline r94_atomic_rule
punyakala punyakala
retrogression station_rule planet_state
revolutions mean_motion
rising_times rising_times
rohini_cart rohini
sadasiti sadasiti
separation separation
shadow_base shadow_base
shadow_from_altitude shadow_from_altitude
shadow_path shadow_path
shadow_tip shadow_tip
sighra correction planet_state
sine_interp sine_sample
sine_recursion sine_recursion
solar_eclipse r94_eclipse_pipeline
star_catalogue star_catalogue
star_conjunction star_conjunction conjunction
star_dhruvaka star_dhruvaka
star_orbit star_orbit
star_visibility heliacal
sun_from_shadow sun_from_shadow
sun_moon_true planet_state
tatkalika tatkalika
third_vyatipata third_vyatipata
time_chain time_chain
time_for_grasa r94_duration_rule r94_atomic_rule
time_from_lagna time_from_lagna
tropics tropics
true_declination declination
true_motion planet_state
valana r94_eclipse_pipeline r94_atomic_rule
variable_epicycle correction
versine sine_sample
vyatipata mahapata pata_duration
weekday weekday_remainders weekday_lords
weekday_start weekday_start
yuddha yuddha conjunction_appearance
yugas yuga_structure
'''
bindings={'F.'+x[0]:x[1:] for line in mapping.splitlines() if (x:=line.split())}
promote=set('altitude ayanamsa cara conj_status diameters drkkarma lagna madhyalagna measures moon_bright retrogression rising_times separation star_dhruvaka'.split())
notes={
 'motion_class':'II.12–13 names eight motions and direct/retrograde grouping; no authenticated quantitative subclass thresholds.',
 'retrogression':'II.53–54 literal entry/exit, [entry,exit); not zero of bhukti or physical station. II.55 sign-stage consistency.',
 'ayanamsa':'III.9–10 and Raṅganātha III.10: triangular ±27°, 600 cycles; first correction sign explicitly selected.',
 'conjunction':'VII.2–6 signed constant-bhukti quotient plus separately identified sampled equal-longitude refinement.',
 'conj_status':'VII.2–6 signed quotient on explicit nearest angular branch; equal motion/half-circle returns UNKNOWN.',
 'drkkarma':'VII.7–11 exact signed ākṣa term and āyana arcsecond conversion; explicit observer geometry.',
 'star_catalogue':'VIII.1–12,20–21 polar catalogue of 28 junction and 7 named additional stars; actual identification and VIII.16–19 remain open.',
 'star_visibility':'IX.12–18 named thresholds and separate six never-lost assertion; actual visibility UNKNOWN.',
 'heliacal_rule':'IX.2–4 explicit direction and horizon; intermediate Mercury/Venus case UNKNOWN.',
 'heliacal_days':'IX.10–11 signed local time motion quotient; threshold comparison only, not independent timing.',
 'heliacal_kalamsa':'IX.4–5,11 explicit local sunrise/sunset, apparent longitude, half-circle shift and local rising table.',
 'kalamsa':'IX.5 signed oriented ascensional difference divided by sixty.',
 'horn':'X.6–8 explicit signed base, 12-aṅgula perpendicular, labelled square root.',
 'moon_rise_set':'X.2–5 source constant-bhukti sunset iteration; same-sign branch explicit; numeric convergence only.',
 'moon_bright':'X.9,14–15 source linear bright/dark width, not illuminated area.',
 'pata':'XI.14–15 source longitudinal half-duration exact with supplied diameters/rates; midpoint root approximate.',
 'vyatipata':'XI.1–2,6–15,19; bounded additive tabular declination roots with explicit search windows; other commentary readings remain open.',
 'rising_times':'III.42–45 textual Laṅkā 1670/1795/1935 plus II.60–63 tabular cara, exact sum 21600.',
 'cara':'II.60–63 signed earth-sine and diurnal-radius proportion; polar limit does not extrapolate inverse table.',
 'measures':'XIV.1–21 nine named measures from I revolution counts, exact mean ratios.',
 'star_dhruvaka':'VIII.1 explicit completed portions ×800′ plus encoded tens of arcminutes.',
 'diameters':'IV.1–5 exact source mean diameter and motion ratios, R94 source taper retained.',
 'star_conjunction':'VIII.14–15 planet apparent and star polar longitude, zero star bhukti; no physical star identification.',
 'armillary':'XIII.3–15 partial day-circle geometry from declared radius only; no invented instrument construction.',
 'gnomon':'III.8 exact square, labeled radical approximation.',
 'directions':'III.1–4 observed equal-length shadow tips define chord and perpendicular; no solar change correction.',
 'shadow_tip':'III.5,7–8,28 supplied amplitude, north component and Pythagorean east component.',
 'latitude_from_shadow':'III.13–14 tabular inverse after 60-digit radical, no modern atan substitution.',
 'mean_from_true':'III.20 pure SS single-manda inverse iteration; residual verified, no ICRE calculation.',
 'noon_shadow':'III.13–19 noon geometry from explicitly declared latitude/declination.',
 'polar_day':'II.60–63/XII polar limit explicit, circle interpretation only.',
}
rows=read('MASTER_FORMULA_LEDGER.csv')
assert set(bindings)=={x['formula_id'] for x in rows}
assert all(k in OPERATORS for ops in bindings.values() for k in ops)
for x in rows:
    k=x['formula_id'][2:]
    if 'accuracy04_prior_scope' not in x:x['accuracy04_prior_scope']=x['present_scope']
    x['present_scope']='EXACT_DECLARED_ARITHMETIC' if k in promote else x['accuracy04_prior_scope']
    x['accuracy04_ss_only_binding']=';'.join('SS_SOURCE_RULES_V4:'+op for op in bindings[x['formula_id']])
    if 'accuracy04_archived_binding' not in x:x['accuracy04_archived_binding']=x['executable_binding']
    x['executable_binding']=x['accuracy04_ss_only_binding']
    x['accuracy04_source_evidence']=notes.get(k,'Previously source-scoped SS arithmetic or R94 SS reconstruction retained; no new textual closure claimed.')
    x['accuracy04_authentication']='OPEN — complete edition/commentary collation and interpretation; no observational certification'
    x['accuracy04_test_scope']='NEW_SS_ONLY_REGRESSION' if k in notes or k in promote else 'CARRIED_FORWARD_SOURCE_RULE'
write('MASTER_FORMULA_LEDGER.csv',rows)
review=[{'formula_id':x['formula_id'],'chapters':x['chapters'],'verse_ids':x['verse_ids'],
 'previous_scope':x['accuracy04_prior_scope'],'current_scope':x['present_scope'],
 'ss_only_binding':x['accuracy04_ss_only_binding'],'source_evidence':x['accuracy04_source_evidence'],
 'authentication':x['accuracy04_authentication']} for x in rows]
write('SS_ONLY_BINDING_AUDIT_04.csv',review)
chs=read('CHAPTER_STATUS.csv')
for ch in chs:
    fs=[x for x in rows if ch['chapter'] in x['chapters'].split(';')]
    ch['formula_groups_exact_declared_arithmetic']=sum(x['present_scope']=='EXACT_DECLARED_ARITHMETIC' for x in fs)
    ch['formula_groups_partial_binding']=sum(x['present_scope']=='PARTIAL_EXECUTABLE_BINDING' for x in fs)
    ch['accuracy04_ss_only_groups']=len(fs)
write('CHAPTER_STATUS.csv',chs)
summary=json.loads((ROOT/'LEDGER_SUMMARY.json').read_text())
summary.update(formula_scope=dict(Counter(x['present_scope'] for x in rows)),source_v4_profile='SS_SOURCE_RULES_V4',
               source_v4_operations=len(OPERATORS),source_v4_formula_groups_bound=len(rows),
               source_v4_new_exact_declared_groups=sum(x['present_scope']!=x['accuracy04_prior_scope'] for x in rows),
               source_v4_previous_partial_groups_reviewed=sum(x['accuracy04_prior_scope']=='PARTIAL_EXECUTABLE_BINDING' for x in rows),
               source_v4_authentication_complete=0)
(ROOT/'LEDGER_SUMMARY.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
print(summary['formula_scope'],summary['source_v4_operations'],summary['source_v4_new_exact_declared_groups'])
