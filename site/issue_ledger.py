"""Build the issue history from the project register and existing audit rows."""
import json
import re
from collections import Counter, defaultdict
from html import escape as esc

LABELS = ('Fixed', 'Verified', 'Partial', 'Open', 'Archived')


def records(rows):
    yield from rows('ISSUE_HISTORY.csv')
    formulas = {r['formula_id']: r for r in rows('MASTER_FORMULA_LEDGER.csv')}
    markers = defaultdict(list)
    for r in rows('FIELD_REVIEW_18.csv'):
        markers[r['step']].append(r)
    for r in rows('LINK_REVIEW_18.csv'):
        chapter, group, method = r['step'].split(':')
        fields = markers[r['step']]
        formula = formulas[group]
        outstanding = int(r['remaining_markers'])
        calculation = int(r['calculation_open_markers'])
        if not outstanding:
            result = 'Complete within the declared source limits. Independent certification is separate.'
            status = 'Verified'
        elif not calculation:
            result = 'Calculation reviewed. Independent observations are still needed.'
            status = 'Partial'
        else:
            result = f'{calculation} calculation flags remain among {outstanding} open field entries.'
            status = 'Open'
        reasons = dict.fromkeys(f['reason'] for f in fields)
        dispositions = Counter(f['disposition18'] for f in fields)
        yield dict(id='OP-'+r['step'].replace(':','-').replace('.','-'),
                   title=f'Chapter {chapter} · {formula["name"]} · {method.replace("_", " ")}',
                   area='Operation review', status=status, source=group,
                   verses=formula['verse_ids'], root=' '.join(reasons),
                   action='Reviewed each flagged field. ' + ' · '.join(
                       f'{n} {s.lower().replace("_", " ")}' for s,n in dispositions.items()),
                   result=result, evidence='research/ss-accuracy/FIELD_REVIEW_18.csv')
    for r in rows('SOURCE_ISSUE_LEDGER.csv'):
        yield dict(id='SRC-'+r['id'].zfill(2), status='Archived', area='Original source flags',
                   title=r['verse_id']+' · '+r['kind'].replace('_',' '), source='Original collation',
                   verses=r['verse_id'], root=r['description'],
                   action='Collation outcome · '+r['verse_collation_status'].lower().replace('_',' '),
                   result=r['resolution']+'. Historical status only. See the verse for subsequent review.',
                   evidence='research/ss-accuracy/SOURCE_ISSUE_LEDGER.csv')
    for r in rows('VERSE_ADJUDICATION_11.csv'):
        yield dict(id='READ-'+r['verse_id'][3:].replace('.','-'), status='Partial',
                   area='Editorial decisions', title=r['verse_id']+' · '+r['topic'],
                   source='Accuracy 11 · '+r['site_count']+' reading site(s)', verses=r['verse_id'],
                   root=r['prior_decision'].lower().replace('_',' ')+'. '+r['reason'],
                   action=r['selected_contexts'], result='Working reading selected. Critical authentication remains open.',
                   evidence='research/ss-accuracy/VERSE_ADJUDICATION_11.csv')


def build_issues(root, out, rows, link, blob, metric, verse_links, report_block):
    items = list(records(rows))
    counts = Counter(x['status'] for x in items)
    ids = set()
    for x in items:
        if (not re.fullmatch(r'[A-Za-z0-9_-]+', x['id']) or x['id'] in ids
                or x['status'] not in LABELS or not (root/x['evidence']).is_file()
                or not all(x.get(k) for k in ('area','title','source','root','action','result'))):
            raise ValueError(f'Bad issue entry {x["id"]}')
        ids.add(x['id'])
    data = out/'data'
    (data/'issues.json').write_text(json.dumps(items, ensure_ascii=False, indent=2)+'\n',encoding='utf-8')
    solar = (root/'benchmarks/ss-solar-clock/interpretations.json').read_bytes()
    (data/'solar-interpretations.json').write_bytes(solar)
    comparison = json.loads(solar)
    headings = ['Table','First quarter','Daily error (°)','Mean year (s)','2026 interval (h)']
    def result_row(row):
        values = ['Raṅganātha' if row['witness']=='RANGANATHA_RECURRENCE' else 'GRETIL',
                  'Subtract' if row['first_quarter_sign']==-1 else 'Add',
                  f'{row["longitude_mae_deg"]:.6f}', f'{row["mean_year_excess_s"]:+.3f}',
                  f'{row["last_equinox_interval_excess_h"]:+.3f}']
        return '<tr>'+''.join(f'<td data-label="{label}">{v}</td>' for label,v in zip(headings,values))+'</tr>'
    def card(x):
        key = 'issue-'+x['id']
        source = esc(x['source'])
        if x.get('verses'):
            source += ' · '+verse_links(x['verses'])
        details = ''.join(f'<dt>{label}</dt><dd>{esc(x[k])}</dd>' for label,k in
                          [('Root cause or limit','root'),('Action','action'),('Result','result')])
        return f'''<details class="issue-card" id="{key}" data-record data-status="{x['status']}" data-area="{esc(x['area'])}">
        <summary><span class="issue-state">{x['status']}</span><span><small>{esc(x['area'])} · {x['id']}</small>{esc(x['title'])}</span></summary>
        <dl class="record-fields"><dt>Source</dt><dd>{source}</dd>{details}
        <dt>Evidence</dt><dd>{link(blob+x['evidence'],x['evidence'].split('/')[-1])} · {link('#'+key,'Link to entry')}</dd></dl></details>'''
    def options(values):
        return ''.join(f'<option>{esc(v)}</option>' for v in values)
    return f'''<div class="atlas-metrics">{''.join(metric(counts[k],k) for k in LABELS)}</div>
    <p>Fixed means a defect was corrected. Verified means a specific check passed. Partial and open entries describe remaining work. Archived entries preserve earlier source flags. Counts include overlapping studies and individual reviews.</p>
    <div class="section-actions"><a class="action secondary" href="data/issues.json" download>Download ledger</a>
    <a class="action secondary" href="data/solar-interpretations.json" download>Solar comparison data</a></div>
    <details class="report" id="solar-comparison"><summary>Solar comparison · 1400–2026 CE</summary>
    <div class="report-body"><p>{comparison['days']:,} dates · {comparison['crossings']:,} seasonal crossings · Swiss {esc(comparison['swiss'])}</p>
    <p>Daily error is mean absolute longitude error. The last two columns show SS minus Swiss for the mean year and the March–September interval. Positive means longer.</p>
    <div class="table-wrap"><table><thead><tr>{''.join(f'<th>{h}</th>' for h in headings)}</tr></thead>
    <tbody>{''.join(result_row(x) for x in comparison['readings'])}</tbody></table></div>
    <p>Neither direction reconciles both intervals. Changing the initial apsidal angle alone cannot match the two equinoxes and two solstices together in any year tested.</p>
    {link(blob+'benchmarks/ss-solar-clock/interpretations.py','Reproduce the comparison')}</div></details>
    {report_block(root/'research/ss-accuracy/SOLAR_SEASONS.md','Solar evidence and method')}
    <div class="filter-bar"><div><label for="issue-query">Search issues</label>
    <input type="search" id="issue-query" data-filter-for="issue-records" placeholder="ID, verse, source or result"></div>
    <div><label for="issue-status">Status</label><select id="issue-status"><option value="">All statuses</option>{options(LABELS)}</select></div>
    <div><label for="issue-area">Topic</label><select id="issue-area"><option value="">All topics</option>{options(sorted(set(x['area'] for x in items)))}</select></div>
    <button class="action secondary" id="issue-reset" type="button">Clear</button>
    <span class="result-count" role="status" data-count-for="issue-records">{len(items)} records</span></div>
    <div id="issue-records">{''.join(map(card,items))}</div>'''
