"""Run SS fixture and evidence diagnostics without rewriting any ledgers."""
import argparse
from fractions import Fraction
from collections import Counter
import json
import logging
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path[:0] = [str(REPO/'optimized'),str(REPO/'tests')]

from ss_accuracy import diagnostics as diag, ss_v9 as v
from ss_accuracy.api import run_accuracy_request, _plain
from test_ss_accuracy09 import link_case, literal, pathval
import accuracy15


def numeric(value):
    """Decode the wire fraction representation for exact numeric comparison."""
    if isinstance(value,dict):
        if set(value)=={'numerator','denominator'}:
            return Fraction(value['numerator'],value['denominator'])
        return {k:numeric(v) for k,v in value.items()}
    if isinstance(value,list):
        return [numeric(v) for v in value]
    return value


def check_links():
    steps = []
    expected = {}
    for chapter in v.CHAPTERS:
        for formula,group in v.GROUPS.items():
            if chapter not in group['chapters']:
                continue
            for op in group['operations']:
                sid = f'{chapter}:{formula}:{op}'
                args,path,value = link_case(formula,op)
                expected[sid] = (path,_plain(value))
                steps.append(dict(id=sid,chapter=chapter,formula_id=formula,
                                  operation=op,arguments=literal(args)))
    wire = run_accuracy_request(dict(mode='source_accuracy',profile=v.PROFILE,
                                    operation='engine_execute',arguments=dict(steps=steps)))
    json.dumps(wire,allow_nan=False)
    counts = Counter(mismatches=0,classification_conflicts=0)
    for row in wire['result']['steps']:
        sid = row['id']
        path,value = expected.pop(sid)
        actual = pathval(row['result'],path)
        if numeric(actual) != numeric(value):
            diag.event('fixture.mismatch',logging.ERROR,step_id=sid,path=path,
                       expected=value,actual=actual)
            counts['mismatches'] += 1
        markers = list(diag.limit_paths(row['result'],v.LIMITS))
        counts['links'] += 1
        counts['top_level_limits'] += int(row['execution_status']=='SOURCE_LIMIT_OR_UNKNOWN')
        counts['links_with_source_markers'] += any(m['kind']=='source_limit' for m in markers)
        for m in markers:
            if m['kind']=='candidate':
                counts['candidate_fields'] += 1
            if m['kind'] in ('classification','candidate') and v.contains_limit(m['marker'],m['path'].rsplit('.',1)[-1]):
                diag.event('dependency.classification_conflict',logging.WARNING,
                           step_id=sid,**m)
                counts['classification_conflicts'] += 1
    if expected or counts['mismatches']:
        raise AssertionError('Missing or mismatched chapter fixtures')
    return dict(counts)


def check_evidence():
    verses = accuracy15.ledger()
    if verses != accuracy15.read('WHISH_VERSES_15.csv'):
        raise ValueError('Whish ledger differs from source replay')
    chapters = accuracy15.chapters(verses)
    for ch in chapters:
        group = [r for r in verses if r['chapter']==ch['chapter']]
        missing = [r['verse_id'] for r in group if r['whish_evidence']=='UNALIGNED']
        diag.event('evidence.chapter',logging.WARNING if ch['certified']!='YES' else logging.INFO,
                   chapter=int(ch['chapter']),unaligned=missing,
                   excerpts=ch['excerpt_comparisons'],authenticated=ch['directly_authenticated'],
                   observations=int(ch['independent_events']),missing_comparison=ch['missing_comparison'],
                   certified=ch['certified'])
    return dict(Counter(r['whish_evidence'] for r in verses),
                authenticated=sum(ch['directly_authenticated'] for ch in chapters),
                certified_chapters=sum(ch['certified']=='YES' for ch in chapters))


def check_midnight():
    calendar = accuracy15.calendar()
    opposition = accuracy15.opposition()
    for row in calendar:
        diag.event('calendar.boundary',**row)
    for row in opposition:
        diag.event('calendar.opposition',**row)
    earlier = calendar[2]
    literal = calendar[3]
    if (any(row['delta_days'] for row in calendar)
        or opposition[0]['kali_day']!=literal['engine_day']
        or any(row['kali_day']!=earlier['engine_day'] or row['tithis_elapsed']!=13
               for row in (opposition[2],opposition[4]))):
        raise AssertionError('1860 midnight reconciliation failed')
    return dict(washington=earlier['engine_day'],literal_14_tithis=literal['engine_day'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log',type=Path,help='New JSONL file')
    args = parser.parse_args()
    errors = []
    with diag.json_log(args.log):
        for name,fn in [('engine',check_links),('evidence',check_evidence),('1860',check_midnight)]:
            try:
                with diag.trace('audit',stage=name) as info:
                    info['summary'] = fn()
                    print(name,info['summary'])
            except Exception as exc:
                errors.append(name)
                print(name,type(exc).__name__,file=sys.stderr)
    return int(bool(errors))


if __name__=='__main__':
    sys.exit(main())
