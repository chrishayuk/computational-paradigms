from pathlib import Path
import csv, re
ROOT = Path('.')
manifest = ROOT / 'variants/wave-1b/substitutions/algol-60/manifest.tsv'
seen = set()
for row in csv.DictReader(manifest.open(), delimiter='\t'):
    if row['configuration'] != 'report':
        continue
    p = ROOT / row['program']
    layout = re.search(r'comment CONSTANTS\s+(.*?);', p.read_text()).group(1)
    if layout in seen:
        continue
    seen.add(layout)
    print(p.stem + ': ' + layout)
