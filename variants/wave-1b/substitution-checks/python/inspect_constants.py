import ast
import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path('.')
OUT = Path('variants/wave-1b/substitution-checks/python')
SUB = ROOT / 'variants/wave-1b/substitutions/python'

def read_block(path):
    text = path.read_text()
    if 'CONSTANTS BEGIN' not in text:
        return [], None
    lines = text.splitlines()
    begin = next(i for i, s in enumerate(lines) if 'CONSTANTS BEGIN' in s)
    end = next(i for i, s in enumerate(lines) if 'CONSTANTS END' in s)
    block = '\n'.join(lines[begin + 1:end])
    tags = [(i, int(m[1])) for i, s in enumerate(lines[begin + 1:end], 1)
            if (m := re.fullmatch(r'\s*#\s*stage\s+(\d+)\s*', s))]
    entries = []
    for node in ast.parse(block).body:
        assert isinstance(node, ast.Assign) and len(node.targets) == 1
        assert isinstance(node.targets[0], ast.Name)
        stage = [k for line, k in tags if line < node.lineno][-1]
        entries.append((stage, node.targets[0].id, ast.literal_eval(node.value)))
    return entries, block

def rows():
    with (SUB / 'manifest.tsv').open() as f:
        return list(csv.DictReader(f, delimiter='\t'))

if __name__ == '__main__':
    manifest = rows()
    print('COUNTS', Counter(r['status'] for r in manifest))
    for p in sorted({r['program'] for r in manifest if r['configuration'] == 'core'}):
        print(p, read_block(ROOT / p)[0])
    print('STAGES JSON')
    stages = json.loads((ROOT / 'harnesses/stages.json').read_text())
    print(type(stages).__name__, list(stages) if isinstance(stages, dict) else len(stages))
    print(str(stages)[:1800])
