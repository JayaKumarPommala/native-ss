"""Audit all 125 groups and 26 previously flagged links without rewriting history."""
from pathlib import Path
from collections import Counter
import csv,json,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'optimized'))
from ss_accuracy.chapter_registry import GROUPS
def read(n):
    with (ROOT/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(n,data):
    with (ROOT/n).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator="\n");w.writeheader();w.writerows(data)

# Each mapping denotes at least one independent representative comparison,
# not every operation, branch or manuscript reading in the group.
EVIDENCE={
 'mean_longitude':'Mean phases at native samples','revolutions':'Native mean phase rates, source constants',
 'epoch':'Creation epoch reproduced by independent I–II reference','panchanga':'All four angular divisions; native crossings',
 'panchanga_end':'Independent linear boundary times and non-linear crossings',
 'arc_from_sine':'Independent I–II reference and inverse table tests','sine_interp':'Independent I–II circular table',
 'manda':'Independent position stages','sighra':'Independent position stages','variable_epicycle':'Independent position stages',
 'correction_sequence':'Independent position stages','equation_sign':'Signed stage sequence and independent longitude',
 'sun_moon_true':'Independent positions','latitude':'Independent position latitude','latitude_direction':'Signed latitude comparisons',
 'true_motion':'One-sided derivative and traditional rates kept distinct','motion_class':'Motion context operator; sampled rates, no invented tie',
 'retrogression':'730-day sub-day station audit and independent secants','ayanamsa':'Independent triangular libration',
 'declination':'Independent source solar declination','true_declination':'Solar declination and independent lunar equality samples',
 'cara':'Independent tabular day length','noon_shadow':'Independent noon shadow triangle',
 'shadow_from_altitude':'Independent noon shadow triangle','diameters':'Independent IV.1–5 corrected fields',
 'lambana':'Independent V.7–9 parallax scalar','nati':'Independent V.10–12 signed latitude shifts','parallax_full':'Scalar parallax and coupled local contact diagnostic; not full observer pipeline',
 'contacts':'Coupled source contact bracket checks','half_duration':'Coupled contact diagnostics; staged procedure remains distinct',
 'eclipse_condition':'Computed syzygy and source clearance','lunar_eclipse':'Independent anchored native lunar contact checks',
 'solar_eclipse':'Explicit local fixtures and native geocentric screening; actual observer geometry not inferred',
 'projection':'Independent matsya center/radius','phase_on_path':'Independent matsya geometry only',
 'conjunction':'Signed linear meeting and native phase crossing','conj_status':'Signed linear meeting',
 'star_dhruvaka':'Independent polar longitude values','heliacal_kalamsa':'Independent ascensional elongation',
 'heliacal_rule':'Ascensional elongation fixture comparisons; no photometry','kalamsa':'Ascensional elongation',
 'moon_bright':'Independent linear drawing width','horn':'Independent source horn triangle',
 'moon_rise_set':'Independent fixed point residual on declared sunset geometry',
 'pata':'Independent XI equality residual and duration','vyatipata':'Independent XI equality residual and duration',
 'polar_day':'Independent tabular day length and polar cases','pole':'Independent signed pole altitude',
 'armillary':'Independent day-circle offset/radius; withheld drive remains open',
 'clocks':'Independent source sink fractions; physical mechanism not certified',
 'sadasiti':'Independent 86-degree boundaries','punyakala':'Independent disc crossing duration',
}
def main():
    ledger={r['formula_id']:r for r in read('MASTER_FORMULA_LEDGER.csv')}
    assert set(ledger)==set(GROUPS)
    out=[]
    for id,g in GROUPS.items():
        x=EVIDENCE.get(id[2:])
        out.append(dict(formula_id=id,chapters=';'.join(map(str,g['chapters'])),scope=g['scope'],
            v20_evidence_scope='REPRESENTATIVE_INDEPENDENT_ARITHMETIC_OR_ADDITIVE_DIAGNOSTIC' if x else 'PRIOR_SOURCE_FIXTURE_ONLY',
            evidence=x or 'Existing source bind and V9 fixture; no new independent comparison claimed',
            observational_certification='OPEN',manuscript_critical_certification='OPEN'))
    write('FORMULA_SCOPE_20.csv',out)
    links=[]
    for x in read('LINK_REVIEW_18.csv'):
        op=x['step'].split(':')[-1]
        if x['status']=='COMPLETE_WITH_DECLARED_SOURCE_BOUNDARY':new='PRIOR_SOURCE_BOUNDARY_COMPLETE'
        elif op=='motion_taxonomy':new='MOTION_CONTEXT_AVAILABLE_FOR_NATIVE_TIME; ORIGINAL_FIXTURE_LACKS_CONTEXT'
        elif op in ('r94_eclipse_pipeline','tabular_solar_eclipse'):new='NEW_COUPLED_CONTACT_DIAGNOSTIC; HISTORICAL_PROFILE_MARKERS_RETAINED'
        elif x['calculation_open_markers']=='0':new='INDEPENDENT_OBSERVATION_REQUIRED'
        else:new='SOURCE_INPUT_OR_TEXT_LIMIT_REMAINS'
        links.append(dict(step=x['step'],prior_status=x['status'],prior_remaining_markers=x['remaining_markers'],
             prior_calculation_open_markers=x['calculation_open_markers'],v20_disposition=new,legacy_marker_change='NONE'))
    write('LINK_SCOPE_20.csv',links)
    print(json.dumps(dict(formulas=len(out),scope_counts=dict(Counter(r['v20_evidence_scope'] for r in out)),links=len(links),link_scope=dict(Counter(x['v20_disposition'] for x in links)))))
if __name__=='__main__':main()
