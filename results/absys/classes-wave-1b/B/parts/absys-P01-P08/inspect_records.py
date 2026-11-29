import csv
import gzip
import json
from pathlib import Path

ROOT = Path('.')
OUT = Path(__file__).resolve().parent
with (ROOT / 'results/VARIANT-STATUS.tsv').open() as f:
    reader = csv.DictReader(f, delimiter='\t')
    absys_rows = [row for row in reader if row['system'] == 'absys']
rows = [row for row in absys_rows if row['variant'][:3] in {f'P{i:02}' for i in range(1,9)}]
(OUT / 'status.json').write_text(json.dumps(rows, indent=2))
manifest = list(csv.DictReader((ROOT / 'variants/wave-1b/substitutions/absys/manifest.tsv').open(), delimiter='\t'))
compact = []
for row in rows:
    if row['record'] not in ('valid', 'harness fault'):
        continue
    path = ROOT / 'results' / row['records']
    with (gzip.open(path, 'rt') if path.suffix == '.gz' else path.open()) as f:
        d = json.load(f)
    matches = [m for m in manifest if all(m[k] == row[k] for k in ('variant', 'configuration', 'instance', 'program'))]
    assert len(matches) == 1, (row, matches)
    item = dict(row, manifest=matches[0], run=d['run'], faults=d.get('harness_faults'), notes=d.get('notes'), stages=[])
    for st in d['stages']:
        attempts=[]
        for a in st['attempts']:
            attempts.append({k: a.get(k) for k in ('attempt', 'posed', 'print', 'exit', 'safety_limit', 'notes')})
            attempts[-1]['computations']=[{'id':c['id'], 'execution_state':c['execution_state']} for c in a['computations']]
            attempts[-1]['stdout_length']=len(a['stdout'])
            attempts[-1]['stdout_head']=a['stdout'][:18000]
            attempts[-1]['stdout_tail']=a['stdout'][-18000:]
            attempts[-1]['stderr']=a['stderr'][:6000]
        item['stages'].append(dict(stage=st['stage'], attempts=attempts))
    compact.append(item)
with gzip.open(OUT / 'compact.json.gz', 'wt') as f:
    json.dump(compact, f, ensure_ascii=False)
print('records', len(compact), 'stages', sum(len(x['stages']) for x in compact))
