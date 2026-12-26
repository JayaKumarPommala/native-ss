"""Regenerate the 26-link audit and transcription coverage without editing earlier ledgers."""
import json
from collections import Counter
from diagnose import ROOT, link_case, literal, run_accuracy_request
from ss_accuracy import resolution
from accuracy05_text_audit import read, write


def links():
    details=[]
    summary=[]
    with (ROOT/'DIAGNOSTICS_15.jsonl').open(encoding='utf-8') as f:
        prior=[json.loads(line) for line in f]
    for row in prior:
        if row['event']!='step.done':
            continue
        flags=[(x['path'],x['marker']) for x in row['markers'] if x['kind']=='source_limit']
        if not flags:
            continue
        op=row['operation']
        args,path,_=link_case(row['formula_id'],op)
        step=dict(id=row['step_id'],chapter=row['chapter'],formula_id=row['formula_id'],
                  operation=op,arguments=literal(args))
        result=run_accuracy_request(dict(mode='source_accuracy',profile=resolution.PROFILE,
            operation='review',arguments={'step':step}))['result']
        issues=result['issues']
        if sorted(flags)!=sorted((x['path'],x['marker']) for x in issues):
            raise ValueError(f'Changed source limits for {step["id"]}')
        kinds=Counter(x['category'] for x in issues)
        if 'UNREVIEWED' in kinds:
            raise ValueError(f'Unrecognized source limit for {step["id"]}')
        summary.append(dict(step=step['id'],tested_field='.'.join(path),markers=len(issues),
                            categories=' '.join(sorted(kinds)),supplement=result['supplement'] is not None))
        for issue in issues:
            details.append(dict(step=step['id'],**issue))
    if len(summary)!=26:
        raise ValueError('expected 26 original flagged links')
    return summary,details


if __name__=='__main__':
    summary,details=links()
    write('LINK_REVIEW_16.csv',summary)
    write('FIELD_REVIEW_16.csv',details)
    print(len(summary),Counter(d['category'] for d in details))
