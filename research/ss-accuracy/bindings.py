"""Conservative mapping of the 125 recovered formula descriptions to code.

A binding is evidence of an executable part, NOT textual or observational closure.
Unmapped rows remain explicit gaps. Exact = exact arithmetic on declared inputs,
not certification of all source verses. Existing V4 is never switched.
"""
EXACT = {
 'time_chain':'time_chain','day_counts':'day_counts','ahargana':'ahargana',
 'mean_longitude':'mean_longitude','jupiter_cycle':'jupiter_year',
 'tatkalika':'tatkalika','yugas':'yuga_structure','elapsed':'elapsed_creation',
 'revolutions':'mean_motion','angle_units':'angle_units','sine_interp':'sine_sample',
 'arc_from_sine':'inverse_sine_jya','versine':'sine_sample','pitr_day':'pitr_day',
 'weekday':'weekday_remainders','desantara':'desantara','geo_longitude':'geo_longitude',
 'weekday_start':'weekday_start','epoch':'epoch_phase','earth_circumference':'earth_circumference_symbolic',
 'orbit':'orbit_length','angular_motion':'angular_motion','height':'orbit_height',
 'sine_recursion':'sine_recursion','planet_day':'planet_day','panchanga':'panchanga_angles',
 'panchanga_end':'panchanga_linear_end',
}
# Current endpoints, or named source code when not exposed. All are explicitly
# partial at the linked-verse group level until interpretation is adjudicated.
ACTIVE = {
 'earth_circumference':'ICRE:earth_circumference',
 'epoch':'V4:native_model.MEAN0/AP0/NODE0; EXACT:mean_longitude (explicit phase origin only)',
 'declination':'ICRE:source_declination; ICRE:SSAstronomy.declination',
 'variable_epicycle':'ICRE:SuryaSiddhanta.epicycle; V4:native_model',
 'manda':'ICRE:SuryaSiddhanta.manda; V4:native_model',
 'sighra':'ICRE:SuryaSiddhanta.sighra; V4:native_model',
 'correction_sequence':'ICRE:SuryaSiddhanta.position; UNVE:unve_native.stages; V4:native_model',
 'sun_moon_true':'ICRE:state; V4:native_model',
 'true_motion':'ICRE:verse_daily_motion, verse_true_daily_motion, source_motion; UNVE:unve_native.traditional_speed',
 'retrogression':'ICRE:retrograde_commutation; UNVE:unve_native.speed; V4:phase_model',
 'latitude':'ICRE:source_latitude; V4:native_model',
 'true_declination':'ICRE:source_declination (source signed addition vs spherical diagnostic)',
 'planet_day':'V4:native_model (sunrise/daylight, not every planetary day)',
 'cara':'ICRE:ascensional_difference, local_rising_table',
 'panchanga':'ICRE:calendar_angular_primitives; V4:vj (distinct Lagadha context)',
 'equation_sign':'ICRE:SuryaSiddhanta.manda/sighra; V4:native_model',
 'latitude_direction':'ICRE:source_latitude; V4:native_model',
 'motion_class':'ICRE:source_motion, retrograde_commutation (not all eight classes)',
 'gnomon':'ICRE:gnomon_hypotenuse',
 'ayanamsa':'ICRE:trepidation_branches; V4:native_model (distinct declared variants)',
 'latitude_from_shadow':'ICRE:latitude_from_equinoctial_shadow',
 'altitude':'ICRE:altitude (continuous geometric reconstruction)',
 'rising_times':'ICRE:local_rising_table',
 'lagna':'ICRE:local_ascendant, lanka_lagna',
 'directions':'ICRE:shadow_circle_directions',
 'shadow_tip':'ICRE:shadow_circle_directions (subset)',
 'noon_shadow':'ICRE:shadow_from_altitude (given altitude)',
 'shadow_from_altitude':'ICRE:shadow_from_altitude',
 'madhyalagna':'ICRE:meridian_lagna',
 'diameters':'ICRE:shadow_and_discs; UNVE:SS-E01/02/03/04/05',
 'eclipse_magnitude':'UNVE:SS-E09',
 'half_duration':'UNVE:SS-E10; SS-E11 (callback, not JSON)',
 'valana':'UNVE:SS-E15',
 'eclipse_condition':'UNVE:SS-E06/E07/E08; ICRE:eclipse_screens (not actual visibility)',
 'lunar_eclipse':'ICRE:ss_native_procedures.native_lunar_eclipse_scan (callback); UNVE:SS-E01–E15',
 'contacts':'UNVE:SS-E12; ICRE:ss_native_procedures.lunar_eclipse_contacts (callback)',
 'grasa_at':'UNVE:SS-E13; ICRE:eclipsed_linear_arcmin',
 'time_for_grasa':'ICRE:time_for_eclipse_grasa; UNVE:SS-E14 (callback)',
 'digits':'UNVE:SS-E16',
 'lambana':'UNVE:SS-P01/P07; ICRE:lambana, observer_parallax',
 'nati':'UNVE:SS-P02/P09/P10; ICRE:nati, observer_parallax',
 'parallax_full':'UNVE:SS-P01–P07/P09/P10, scalar_parallax; ICRE:observer_parallax',
 'solar_eclipse':'UNVE:SS-P11/P12/P13 (core/observer dependencies for P12/P13); ICRE:native_solar_contacts_from_local_rising (callbacks)',
 'projection':'UNVE:SS-X01–X08; ICRE:eclipse_projection',
 'phase_on_path':'UNVE:SS-X09/X10',
 'perceptible':'UNVE:SS-X07; ICRE:eclipse_perceptible',
 'eclipse_colour':'UNVE:SS-X11 (historical classification, not actual atmospheric colour)',
 'conjunction':'ICRE:conjunction_roots, source_planetary_conjunction',
 'drkkarma':'ICRE:native_drikkarma (source inputs must be supplied)',
 'conj_status':'ICRE:source_planetary_conjunction (linear approximation)',
 'separation':'ICRE:source_planet_separation',
 'star_dhruvaka':'ICRE:traditional_star_dhruvaka',
 'star_catalogue':'ICRE:declared_stellar_catalog, star_catalogue_28',
 'rohini_cart':'ICRE:rohini_numerical_bheda (numerical predicate only; cart shape unresolved)',
 'star_conjunction':'ICRE:native_asterism_conjunction_step; native_stellar_conjunction_scan (callbacks)',
 'kalamsa':'ICRE:native_heliacal_time_degrees, heliacal_visibility',
 'heliacal_kalamsa':'ICRE:native_heliacal_time_degrees, heliacal_visibility',
 'heliacal_days':'ICRE:heliacal_days',
 'star_visibility':'ICRE:native_asterism_heliacal_limit (historical threshold)',
 'moon_bright':'ICRE:illuminated_width (source width, not physical illumination)',
 'moon_rise_set':'ICRE:native_moon_rise_set_iteration (source sunset required)',
 'horn':'ICRE:lunar_horn_triangle',
 'vyatipata':'ICRE:native_pata_ayana_candidates, native_pata_midpoint_scan, pata_source_predicate',
 'pata':'ICRE:native_pata_duration, native_pata_midpoint_scan',
 'orbit':'ICRE:orbit_from_revolutions, orbit_yojanas',
 'height':'ICRE:source_orbit_dimension',
 'polar_day':'ICRE:ascensional_difference (continuous geometric horizon)',
 'armillary':'ICRE:armillary_day_circles (day-circle subset)',
 'measures':'ICRE:time_unit_chain, source_time_conversion (subset of nine measures)',
}
# Recovered evidence remains candidate only, not promoted, and these names
# refer to source artifacts recorded in the respective archived release.
CANDIDATES = {
 'desantara':'ICRE chapter_extensions.ss_longitude_time_shift (continuous rotation conversion)',
 'bhujantara':'UNVE and ICRE time-equation research; inspect exact verse sequence before adoption',
 'weekday':'ICRE Core calendar policy; explicit native day/month/year origin needed',
 'weekday_start':'UNVE source_calendar_r93 and ICRE Core geographic calendar policy',
 'panchanga_end':'ICRE event-root helpers and V4 exact interval tools; source end-time formula not reconciled',
 'sun_from_shadow':'ICRE chapter_extensions/advanced_procedures candidate geometry',
 'hour_angle_from_shadow':'ICRE chapter_extensions.hour_angle_for_altitude geometric candidate',
 'crescent':'ICRE chapter_completion.crescent_illumination modern proxy only; not source construction',
 'clocks':'ICRE chapter_completion.gnomon_equatorial_sundial geometric subset; other instruments unresolved',
 'lords':'ICRE Core policy; V4 Lagadha calendar is not a substitute',
 'month_names':'ICRE Core calendar policy; UNVE historical source rules candidate',
 'jupiter_year':'Exact F.jupiter_cycle is not heliacal rising year; separate root/visibility required',
 'pitr_paksa':'ICRE Core calendar policy; no automatic modern classification',
 'punyakala':'ICRE Core calendar policy; preserve source-specific duration rule',
 'ayana_season':'ICRE Core calendar policy; source trepidation and seasonal convention unresolved',
 'third_vyatipata':'ICRE Core instantaneous yoga policy',
 'gandanta':'ICRE Core calendar policy; source-specific boundaries needed',
}
# Independently tested this iteration for exact computation or for selected
# reused components. Other existing bindings remain carried-forward evidence.
NEW_TESTED = set(EXACT) | {
 'parallax_full','lambana','nati','solar_eclipse','grasa_at','time_for_grasa','perceptible',
 'declination','latitude','retrogression','cara','moon_bright','orbit','star_catalogue',
 'conjunction','eclipse_condition','moon_rise_set','vyatipata','pata','drkkarma','star_conjunction',
 'earth_circumference','shadow_from_altitude','separation','altitude','panchanga',
 'latitude_from_shadow','kalamsa','star_visibility',
}

# Accuracy-02: all previously unbound/candidate groups have at least a
# source-scoped executable component, not necessarily full verse closure.
# Exact scope includes discrete classification, not modern model accuracy.
SOURCE_V2_EXACT = {k:k for k in (
    'bhujantara','amplitude','shadow_base','prime_vertical','corner_altitude',
    'decl_from_agra','hour_angle_from_shadow','shadow_path','observed_ayanamsa',
    'time_from_lagna','planet_diameters','ksetramsa','third_vyatipata','gandanta',
    'pole','tropics','noon_shadow_dir','lords','star_orbit','sadasiti',
    'pitr_paksa','punyakala','month_names')}
SOURCE_V2_PARTIAL = {k:k for k in (
    'sun_from_shadow','meeting_kind','gnomon_demo','yuddha','heliacal_rule',
    'crescent','cities','overhead_sun','ayana_season','jupiter_year')}
SOURCE_V2_PARTIAL.update({'mean_from_true':'mean_from_true_icre','clocks':'water_clock'})
assert len(SOURCE_V2_EXACT)==23 and len(SOURCE_V2_PARTIAL)==12
NEW_TESTED |= set(SOURCE_V2_EXACT)|set(SOURCE_V2_PARTIAL)
