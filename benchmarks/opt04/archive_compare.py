"""Content-level audit of every recovered implementation ZIP, without executing it."""
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[2]
EXT = {'.py', '.c', '.h', '.cpp', '.hpp', '.java', '.rs', '.js', '.ts', '.kt', '.sh', '.asm', '.go', '.cs', '.f90'}
PATTERNS = {
    'motion': r'graha|planet|motion|retrograd|sighra|manda|native|phase',
    'eclipse': r'eclipse|parallax|projection|shadow',
    'time_calendar': r'calendar|chronology|epoch|time|lagna|rising|panchang',
    'stellar': r'star|stellar|nakshatra|asterism',
    'rules': r'rule|procedure|corpus|chapter|sutra',
    'validation': r'test|audit|benchmark|validat|regression',
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('recovered', type=Path)
    p.add_argument('--output', type=Path, default=ROOT/'benchmarks/opt04/archive_comparison.json')
    args = p.parse_args()
    inventory = json.loads((args.recovered/'archive_inventory.json').read_text())
    all_rows = []
    union = set()
    sources = {str(f.relative_to(ROOT)): hashlib.sha256(f.read_bytes()).hexdigest()
               for f in (ROOT/'optimized/ss_recovered').rglob('*')
               if f.is_file() and '__pycache__' not in str(f) and f.name not in ('api.py',)}
    for row in inventory:
        path = args.recovered/row['path']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == row['sha256']
        entries = {}
        categories = Counter()
        signatures, syntax_errors = 0, 0
        constants = []
        with zipfile.ZipFile(path) as z:
            assert z.testzip() is None
            for info in z.infolist():
                n = info.filename
                if info.is_dir() or Path(n).suffix.lower() not in EXT or '__MACOSX' in n: continue
                raw = z.read(info)
                entries[n] = hashlib.sha256(raw).hexdigest()
                for category, pattern in PATTERNS.items():
                    if re.search(pattern, Path(n).name, re.I): categories[category] += 1
                if Path(n).suffix == '.py':
                    try:
                        tree = ast.parse(raw)
                    except (SyntaxError, ValueError):
                        syntax_errors += 1
                        continue
                    signatures += sum(isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) for x in ast.walk(tree))
                    for x in tree.body:
                        if isinstance(x, ast.Assign) and any(isinstance(t,ast.Name) and t.id in ('D','E','EPOCH','J','JYA','CREATION','R','KALI_JD_TT_CONVENTION') for t in x.targets):
                            if re.search(r'native|surya|graha|phase|time|siddhanta', Path(n).name, re.I):
                                constants.append({'file':n,'assignment':ast.unparse(x)[:500]})
                if Path(n).name == 'ss_profile.json':
                    pass
            # Compare numeric profile witnesses too, independently from code files.
            for n in z.namelist():
                if n.endswith('/ss_profile.json') or n == 'ss_profile.json':
                    try:
                        profile = json.loads(z.read(n))
                        constants.append({'file':n, 'sine_values':[v['value'] for v in profile['tables']['sine']],
                                          'epoch':profile.get('epoch'), 'profile_id':profile.get('id')})
                    except (KeyError, ValueError, TypeError): pass
        h = set(entries.values()); union |= h
        hits = sorted(k for k,v in sources.items() if v in h)
        all_rows.append({'archive':row['name'],'path':row['path'],'sha256':row['sha256'],
                         'source_entries':len(entries),'unique_source_hashes':len(h),
                         'python_definitions':signatures,'python_parse_errors':syntax_errors,
                         'archived_test_entries':row['test_count'],'roles':dict(categories),
                         'matching_adopted_code':hits,'native_constants':constants,
                         '_hashes':h})
    latest = {r['archive']:r['_hashes'] for r in all_rows}
    for r in all_rows:
        h = r.pop('_hashes')
        r['shared_unique_code_with_r94'] = len(h & latest['UNVE_CORE_R94.zip'])
        r['shared_unique_code_with_icre_closure'] = len(h & latest['ICRE_SS_NATIVE_CHAPTER_CLOSURE_20261026.zip'])
        r['shared_unique_code_with_icre_consolidated'] = len(h & latest['ICRE_CORE_CONSOLIDATED_AUDIT_20261031.zip'])
    args.output.write_text(json.dumps({'method':'verified archive hashes/CRC; static source content, AST, constants and exact code overlap; no execution of every archived revision',
        'archive_count':len(all_rows),'source_entries':sum(r['source_entries'] for r in all_rows),
        'unique_content_hashes':len(union),'adopted_file_hashes':sources,'archives':all_rows}, indent=2)+'\n')
    print(f"{len(all_rows)} archives, {len(union)} unique source hashes")

if __name__ == '__main__': main()
