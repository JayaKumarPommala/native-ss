"""Public-domain Burgess worked examples: source arithmetic, not observations."""
import json
from pathlib import Path
from fractions import Fraction as Q
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'optimized')]
from ss_accuracy import epoch_rules as a, planet_rules as p
from ss_accuracy.api import _plain
from native_model import jdn,EPOCH
def deg(x):
    s,d,m,v=x;return 30*s+d+Q(m,60)+Q(v,3600)
def residual(actual,ref):
    return ((actual-ref+180)%360-180)*3600
# Digitized public-domain Burgess/Whitney (1860), ch I.53, printed pp 38–39.
# Values are numeric data, not a copied commentary passage. Moon 5' discrepancy
# retained as retrieved table reading; direct printed image not rechecked.
published={'SUN':(8,17,48,7),'MERCURY_SIGHROCCA':(4,15,13,8),'VENUS_SIGHROCCA':(10,21,8,59),
 'MARS':(5,24,17,36),'JUPITER':(2,26,0,7),'SATURN':(3,20,11,12),
 'MOON':(11,15,28,24),'MOON_APOGEE':(10,9,42,26),'MOON_NODE':(9,24,26,4)}
x=a.ahargana_calendar(4960,9,7,year_origin='KALI_START',intercalation_adjustment=0)
z=a.phase_state(x['kali_ahargana'],'KALI_CIVIL_AHARGANA')
rows=[]
for b,v in published.items():
    ref=deg(v);actual=z['phases_deg'][b];err=residual(actual,ref)
    rows.append({'key':b,'published_s_d_m_s':v,'actual_degrees':float(actual),'signed_residual_arcsec':float(err),'within_2_arcsec':abs(err)<=2})
assert sum(r['within_2_arcsec'] for r in rows)==8
# I.57–58 commentary table corrected by Burgess: values of nodes are retrograde
# advances, not eastward node coordinates.
slow={'SUN_APSIS':(0,7,28,12),'MERCURY_APSIS':(5,4,4,48),'VENUS_APSIS':(11,13,21,0),
      'MARS_APSIS':(3,3,14,24),'JUPITER_APSIS':(0,9,0,0),'SATURN_APSIS':(7,19,35,24),
      'MERCURY_NODE':(8,11,16,48),'VENUS_NODE':(4,17,25,48),'MARS_NODE':(9,11,20,24),
      'JUPITER_NODE':(8,8,56,24),'SATURN_NODE':(4,20,13,12)}
krta=a.epoch_anchors()['krta_phases_deg']
slow_rows=[]
for b,v in slow.items():
    actual=(-krta[b])%360 if b.endswith('_NODE') else krta[b]
    err=residual(actual,deg(v));assert err==0
    slow_rows.append({'key':b,'published_s_d_m_s':v,'actual_degrees':float(actual),'signed_residual_arcsec':0})
# II.39–42 worked Mercury first śīghra step (Washington, not Ujjain).
# Use the historical input angles directly; no extra geographic correction.
m=p.correction('MERCURY','SIGHRA',deg((8,18,13,13)),deg((4,16,57,22)),'V4_DECLARED')
mercury=[{'field':k,'published':v,'actual':float(m[k]),'difference':float(m[k]-v)} for k,v in
 [('jya',-2938),('kojya',-1784),('epicycle_deg',Q(132)+Q(9,60)),('bhujaphala_jya',-1078),('kotiphala_jya',-655),('hypotenuse_approx',2984),('equation_deg',Q(-106,5))]]
# 1860 Gregorian-01-01 corresponds to 1859 Julian-12-20. This arithmetic
# matches the V4 nominal calendar day label, not a historical time-scale.
assert jdn(1859,12,20)-EPOCH==1811945
out={'source':'Burgess/Whitney 1860 public-domain translation, I.48–58 and II.39–42',
     'url':'https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf',
     'ahargana_worked':_plain(x),'mean_places_1860':rows,'end_krta_slow_points':slow_rows,
     'mercury_first_sighra_worked':mercury,
     'nominal_day_label_comparison':'1860-01-01 Gregorian = 1859-12-20 Julian; V4 anchor difference 1811945 exactly.',
     'qualification':'Source-computation reproduction, not independent observational accuracy. Digitized one-column Moon reading may reflect print/OCR; no direct scan-level adjudication. No bīja applied.'}
(ROOT/'research/ss-accuracy/HISTORICAL_WORKED_03.json').write_text(json.dumps(_plain(out),indent=2)+'\n')
print('Historical mean places within 2 arcsec:',sum(r['within_2_arcsec'] for r in rows),'of',len(rows))
print('Historical end-Krta slow point exact matches:',len(slow_rows))
print('Mercury first sighra difference arcsec:',float((m['equation_deg']+Q(106,5))*3600))
