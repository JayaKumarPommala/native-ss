"""Refresh the static browser kernel's constants and independent parity fixtures.

Run with PYTHONPATH=optimized; the ordinary Pages build needs only stdlib.
No private requests or observational data are embedded.
"""
import json
from fractions import Fraction as Q
from pathlib import Path
import numpy as np
from native_model import D, REV, AC, NODE_KALPA, MEAN0, AP0, NODE0, MP, SP, YUGA_YEARS
from ss_accuracy import exact, geometry_rules, planet_rules, ss_only
from ss_accuracy.birth_time import EPOCH_Q, parse_instant, clock_zone
from ss_accuracy.birth_workflow import WitnessNative, bounds, TABLES, BODIES, NAKS

HERE=Path(__file__).resolve().parent
def js(q):
    return float(q) if isinstance(q,Q) else q
def main():
    model={'version':'SS-GEOMETRY-FRAME-01','source_commit':'bc4a07ccc34420074b2521909aa61ebda2fb75a5',
           'nativeDayAtUnixEpoch':float(Q(4881175,2)-EPOCH_Q),'civilDays':D,'yugaYears':YUGA_YEARS,
           'rev':REV,'apsisRev':AC,'nodeRev':NODE_KALPA,'mean0':MEAN0,'apsis0':AP0,'node0':NODE0,'manda':MP,'sighra':SP,
           'referenceLongitude':75.78,'betaArcminutes':{k.title():v for k,v in planet_rules.BETA.items()},
           'bodies':list(BODIES),'nakshatras':NAKS,'witnesses':{},
           'obliquity':geometry_rules.obliquity('GRETIL_NUMBER_WORDS'),
           'kaksa':geometry_rules.kaksa(),'stars':ss_only.star_catalogue()['junction_stars']+ss_only.star_catalogue()['other_stars']}
    fixtures=[]
    days=[-3000000.123456,-1811945.42453,-.5,0,.25,1811945.42453,1850000.125,3000000.875]
    # All values are synthetic/model test instants.
    for w,k in TABLES.items():
        m=WitnessNative(w,-1);lb,bb,_=bounds(m)
        model['witnesses'][w]={'table':exact.TABLES[k],'lonBounds':lb,'latBounds':bb}
        for sign in (-1,1):
            m=WitnessNative(w,sign)
            for t in days:
                a=np.array([t]);rows={}
                for b in BODIES:
                    lon=float(m.graha(a,b)[0]);lat=float(m.beta(a,b)[0])
                    rows[b]={'nirayana':lon,'tropical':(lon+float(m.ayana(a)[0]))%360,'latitude':lat}
                fixtures.append({'witness':w,'sign':sign,'nativeDay':t,'ayana':float(m.ayana(a)[0]),'rows':rows})
    t=float(parse_instant({'datetime':'2000-01-01T12:00:00','timezone':'UTC'},clock_zone('UTC'),75.78))
    m=WitnessNative('GRETIL_NUMBER_WORDS',-1)
    model['sampleDay']=t
    model['sampleConstraints']=[{'id':b.lower(),'kind':'longitude','body':b,'longitude_deg':
            (float(m.graha(np.array([t]),b)[0])+float(m.ayana(np.array([t]))[0]))%360,'tolerance_deg':.035 if b in ('Sun','Moon') else .05}
             for b in ('Sun','Moon','Jupiter','Saturn')]
    (HERE/'sector-data.js').write_text('/* Generated from native SS Python source; do not hand-edit. */\nwindow.SS_DATA = '+json.dumps(model,default=js,separators=(',',':'),allow_nan=False)+';\n',encoding='utf-8')
    (HERE/'sector-clock-fixtures.json').write_text(json.dumps(fixtures,indent=2,allow_nan=False)+'\n',encoding='utf-8')
if __name__=='__main__':main()
