from pathlib import Path
import csv, re, json

ROOT = Path('.')
SUB = ROOT / 'variants/wave-1b/substitutions/algol-60'
rows = list(csv.DictReader((SUB / 'manifest.tsv').open(), delimiter='\t'))
seen = set()
for row in rows:
    if row['configuration'] != 'report' or row['program'] in seen:
        continue
    seen.add(row['program'])
    p = ROOT / row['program']
    c = p.with_suffix('.constants')
    print(p.name, repr(c.read_text() if c.exists() else 'NO FILE'))
print('\nCANNOT REASONS:')
seen = set()
for row in rows:
    key = row['variant'], row['subproblem'], row['note']
    if row['status'] == 'cannot substitute' and key not in seen:
        seen.add(key)
        print(*key, sep=' | ')
