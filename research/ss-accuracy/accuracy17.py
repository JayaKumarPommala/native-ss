"""Replay all 26 original flagged operations and record their disposition."""
import json
from collections import Counter
from diagnose import ROOT, link_case, literal, run_accuracy_request
from ss_accuracy import resolution17
from accuracy05_text_audit import read, write


def audit():
    rows=[];fields=[]
    for original in read('LINK_REVIEW_16.csv'):
        ch,f,op=original['step'].split(':',2)
        args,path,_=link_case(f,op)
        step=dict(id=original['step'],chapter=int(ch),formula_id=f,operation=op,arguments=literal(args))
        result=run_accuracy_request(dict(mode='source_accuracy',profile=resolution17.PROFILE,
            operation='review',arguments=dict(step=step)))['result']
        counts=Counter(i['disposition'] for i in result['issues'])
        if len(result['issues'])!=int(original['markers']) or 'UNREVIEWED' in counts:
            raise ValueError('original warnings changed')
        rows.append(dict(step=original['step'],original_markers=original['markers'],
                         source_disposition=result['source_disposition'],
                         evidence_status=result['observation_certification'],
                         dispositions=json.dumps(counts,sort_keys=True)))
        fields.extend(dict(step=original['step'],**i) for i in result['issues'])
    if len(rows)!=26:
        raise ValueError('missing flagged links')
    return rows,fields


if __name__=='__main__':
    rows,fields=audit()
    write('LINK_REVIEW_17.csv',rows)
    write('FIELD_REVIEW_17.csv',fields)
    print(Counter(r['source_disposition'] for r in rows))
    print(Counter(f['disposition'] for f in fields))
