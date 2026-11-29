from pathlib import Path
from collections import Counter
import csv

WORK = Path('variants/wave-1b/substitution-checks/algol-60')
SOURCE = Path('./variants/wave-1b/substitutions/algol-60/manifest.tsv')
with SOURCE.open() as f:
    manifest = list(csv.DictReader(f, delimiter='\t'))
with (WORK / 'check.tsv').open() as f:
    reader = csv.DictReader(f, delimiter='\t')
    assert reader.fieldnames == ['variant', 'configuration', 'instance', 'program', 'status', 'verdict', 'note']
    report = list(reader)
assert len(manifest) == len(report) == 840
for source, result in zip(manifest, report):
    for key in ('variant', 'configuration', 'instance', 'program', 'status'):
        assert result[key] == source[key], (key, source, result)
    assert result['verdict'] in ('correct', 'wrong', 'unclear')
    assert result['note'] and None not in result
counts = Counter((r['status'], r['verdict']) for r in report)
assert counts == {('substituted', 'correct'): 579, ('cannot substitute', 'correct'): 252, ('cannot substitute', 'unclear'): 9}
assert {r['variant'] for r in report if r['verdict'] == 'unclear'} == {'P04b-2', 'P15c-1', 'P15d-2'}
notes = (WORK / 'check.notes.md').read_text()
assert notes.endswith('| total | 831 | 0 | 9 | 840 |\n')
print('Validated exact header, all 840 rows in manifest order, identity/status fields, verdicts, notes, unclear coverage and final counts.')
