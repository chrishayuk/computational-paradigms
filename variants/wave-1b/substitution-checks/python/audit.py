"""Independent literal-only audit. Never imports or executes a study program."""
import ast
import csv
import json
import re
from collections import Counter
from inspect_constants import ROOT, OUT, SUB, read_block, rows

# Transcribed independently from set/p01.md ... set/p16.md, not from the
# verifier's substituted blocks or block-generation tools. Tuple sequences,
# lowercase string atoms, and ("read", "rK") follow the committed programs.
EXPECTED = {}

def pair(prefix, names, first, second):
    for suffix, values in [(1, first), (2, second)]:
        assert len(names) == len(values)
        EXPECTED[f'{prefix}-{suffix}'] = dict(zip(names, values))

pair('P01a', ['Z_VALUE'], [-13], [41])
pair('P01b', ['PREFIX', 'S_VALUE'], [(5,), (7, 8)], [(4, -1, 9), ()])
pair('P01c', ['PREFIX'], [(3, 4)], [(-2,)])
for v, values in [(1, (12, 5, 2)), (2, (20, 7, 10)), (3, (0, 1, 1))]:
    EXPECTED[f'P02-V{v}'] = dict(zip(['R1_SUM', 'R3_ADDEND', 'R3_SUM'], values))
pair('P03a', ['FIRST', 'SECOND'], [(), (7, -2)], [(4, 4, 9), ()])
pair('P03b', ['WHOLE'], [(5, 6, 7)], [()])
pair('P03c', ['FIRST', 'WHOLE'], [(2,), (1, 2, 3)], [(8, 9), (8, 9)])
pair('P03d', ['SECOND', 'WHOLE'], [(2, 3), (1, 2, 3)], [(1,), (1, 2, 3)])
pair('P03e', ['FORWARDS'], [(6, -1, 6, 0)], [()])
pair('P03f', ['BACKWARDS'], [(9,)], [(2, 7, 7, 5, 1)])
pair('P04a', ['X_VALUE'], [6], [-4])
pair('P04b', ['X_VALUE'], [0], ['a'])
pair('P04c', ['SEQUENCE'], [('a',) * 5], [('a', 0, 'a')])
pair('P04e', ['SEQUENCE'], [('a',) * 7], [('a', 'a', 'a', 0)])
pair('P05a', ['GREATER_THAN', 'DIFFERENT_FROM'], [0, 3], [2, 1])
pair('P05b', ['GREATER_THAN'], [2], [3])
pair('P05c', [(2, 'EQUAL_TO'), (3, 'EQUAL_TO')], [2, 3], [0, 1])
pair('P06a', ['NOT_EQUAL_TO', 'EQUAL_TO'], [-3, -3], [0, 5])
pair('P06b', ['EQUAL_TO', 'NOT_EQUAL_TO'], [4, 4], [-1, 7])
pair('P06c', ['NOT_EQUAL_TO', 'EQUAL_TO'], [8, 3], [-2, -2])
pair('P06d', ['FIRST', 'SECOND'], [(5, 3, 5, 8, 1), (1, 5)], [(2, 4), (4, 2, 9)])
pair('P06e1', ['QUERY_STUDENT'], ['smith'], ['c101'])
pair('P06e2', ['QUERY_STUDENT'], ['brown'], ['c301'])
pair('P07a', ['SUM_XYZ', 'SUM_YZ', 'Z_VALUE'], [-4, 6, 10], [20, 20, -5])
pair('P07b', ['SUM', 'DIFFERENCE'], [3, -9], [10, 3])
pair('P07c', ['SUM'], [-6], [0])
pair('P07d', ['U_VALUE', 'V_VALUE'], [-3, 12], [0, 0])
pair('P07e', ['U_VALUE', 'V_VALUE'], [5, -35], [0, 4])
pair('P07f', ['FIRST_SUM', 'SECOND_SUM'], [-3, 4], [7, 7])
pair('P07g', ['SQUARE'], [0], [50])
pair('P08a', ['PREFIX'], [(-8,)], [(3, 4)])
pair('P08c', ['FORWARDS'], [(7, -3, 7)], [(5,)])
pair('P09a', ['REV_INPUT'], [(4, -4)], [(0, 0, 9, 1)])
pair('P09b', ['A_FIRST', 'A_SECOND', 'B_VALUE'], [5, 5, -2], [0, -1, 8])
pair('P09c', ['GEN_FROM'], [-1], [4])
pair('P09d', ['GENU_FROM'], [-5], [10])
pair('P09e', ['X_ADDEND', 'Y_SUBTRAHEND'], [3, 3], [1, 2])
pair('P10a', ['B_FIRST', 'B_ADDEND', 'B_THIRD'], [-4, 12, 0], [3, -9, 25])
pair('P10b', ['D_FACTOR', 'B_FIRST', 'B_ADDEND', 'B_THIRD'], [3, -4, 12, 0], [-1, 3, -9, 25])
pair('P10c', ['B_FIRST', 'D_FACTOR', 'B_ADDEND', 'B_THIRD'], [6, 3, 1, -2], [-5, 2, 20, 4])
pair('P10d', ['GREATER_THAN'], [5], [2])
pair('P11a', ['AT_LEAST'], [3], [4])
pair('P11b', ['AT_LEAST'], [1], [3])
pair('P11c', ['DIFFERENT_FROM'], [3], [2])
pair('P11d', ['DIFFERENT_FROM'], [2], [3])

def accept_facts(variant, n):
    # n comes from this manifest instance's stages.json parameters.
    l, r = ('l',), ('r',)
    return {
        'P12a-1': ((), r + l * (n - 1)),
        'P12a-2': (l * (n // 2) + r * (n // 2), r * 2),
        'P12b-1': (l + r,),
        'P12b-2': (r * (n + 1),),
        'P12c-1': (r * (n - 1) + l,),
        'P12c-2': (r * (n - 1),),
        'P12d-1': (l * (n - 1) + r,),
        'P12d-2': (l * (n - 1),),
    }[variant]

MESSAGES = {
    'P14-V1': (('read', 'r1'), 'inc', 'inc', 'inc', ('read', 'r2'), ('read', 'r3'), 'inc'),
    'P14-V2': ('inc', ('read', 'r1'), ('read', 'r2'), 'inc', 'inc', 'inc', ('read', 'r3')),
}
pair('P15a', ['FIRST', 'SECOND'], [(5,), (6, 7, 8)], [(7, 3), ()])
pair('P15b', ['OTHER', 'SOUGHT'], [(-6,), -6], [(0,), 0])
pair('P15c', ['FIRST', 'SECOND'], ['b', 'c'], ['a', 'a'])
EXPECTED['P16d-2'] = {'X_FIRST': 4, 'X_LAST': 3}

def expected_overlay(row):
    variant, sp = row['variant'], row['subproblem']
    if variant.startswith('P12'):
        return {'ACCEPT_FACTS': {n: accept_facts(variant, n) for n in (8, 12, 16)}}
    if variant.startswith('P14'):
        messages = MESSAGES[variant]
        if sp == 'P14b':
            return {'MESSAGES': messages[:5]}
        length = {'P14a': 5, 'P14c': 7}[sp]
        return {(i + 1, 'MESSAGE'): messages[i] for i in range(length)}
    return EXPECTED[variant]

def typed(value):
    """Preserve numeric type, tuple/list distinction and dictionary key order."""
    if isinstance(value, dict):
        return ('dict', tuple((typed(k), typed(v)) for k, v in value.items()))
    if isinstance(value, (tuple, list)):
        return (type(value).__name__, tuple(typed(v) for v in value))
    if isinstance(value, (set, frozenset)):
        return (type(value).__name__, frozenset(typed(v) for v in value))
    return (type(value).__name__, value)

def skeleton(block):
    """Keep every byte except each assignment's RHS literal expression."""
    tree = ast.parse(block)
    encoded = block.encode()
    lines = encoded.splitlines(keepends=True)
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line))
    spans = [(starts[n.value.lineno - 1] + n.value.col_offset,
              starts[n.value.end_lineno - 1] + n.value.end_col_offset)
             for n in tree.body]
    for start, end in reversed(spans):
        encoded = encoded[:start] + b'<VALUE>' + encoded[end:]
    return encoded

def substitution_check(row, instance):
    original, oldblock = read_block(ROOT / row['program'])
    actual, newblock = read_block(SUB / row['substituted'])
    errors = []
    oldlines = (ROOT / row['program']).read_text().splitlines()
    newlines = (SUB / row['substituted']).read_text().splitlines()
    oldmarks = [line for line in oldlines if 'CONSTANTS BEGIN' in line or 'CONSTANTS END' in line]
    newmarks = [line for line in newlines if 'CONSTANTS BEGIN' in line or 'CONSTANTS END' in line]
    if oldmarks != newmarks or len(oldmarks) != 2:
        errors.append('block delimiters differ or are not unique')
    if [(k, name) for k, name, _ in original] != [(k, name) for k, name, _ in actual]:
        errors.append('constant entries, stages or order differ from committed block')
    if skeleton(oldblock) != skeleton(newblock):
        errors.append('non-value block text differs')
    overlay = expected_overlay(row)
    used = set()
    expected = []
    for stage, name, old in original:
        key = (stage, name) if (stage, name) in overlay else name
        value = overlay[key] if key in overlay else old
        if key in overlay:
            used.add(key)
        expected.append((stage, name, value))
    assert used == set(overlay), (row, 'unmapped expected constants', set(overlay) - used)
    for (stage, name, value), entry in zip(expected, actual):
        if typed(entry[2]) != typed(value):
            errors.append(f'stage {stage} {name}: expected {value!r}, found {entry[2]!r}')
    if row['problem'] == 'P12':
        n = instance['parameters']['n']
        assert typed(expected[0][2][n]) == typed(accept_facts(row['variant'], n))
    stages = {s['stage'] for s in instance['stages']}
    assert all(k in stages for k, _, _ in actual)
    if errors:
        return 'wrong', '; '.join(errors)
    details = '; '.join(f's{stage} {name}={value!r}' for stage, name, value in expected
                        if (stage, name) in overlay or name in overlay)
    if row['problem'] == 'P12':
        n = instance['parameters']['n']
        details = f's1 ACCEPT_FACTS[{n}]={accept_facts(row["variant"], n)!r}; checked all n keys too'
    return 'correct', details + '; entries/stage tags/order and unvaried values retained'

def refusal_check(row, instance):
    variant = row['variant']
    sp = row['subproblem']
    source = (ROOT / row['program']).read_text()
    entries, _ = read_block(ROOT / row['program'])
    names = [(k, name) for k, name, _ in entries]
    # These assertions support the manual reading of the actual consumers;
    # no procedure in the program is called or evaluated.
    if variant.startswith('P13'):
        assert names == [(1, 'START')]
        assert 'st.constants["START"], st.params["n"]' in source
        n = instance['parameters']['n']
        end = n - 8 if variant == 'P13-V1' else -1
        return 'correct', f'only START is exposed; inclusive end is fixed to n={n} in code, but variant needs {end}; per-instance START cannot repair end'
    if variant.startswith('P15d'):
        assert names == [(1, 'REQUESTER'), (2, 'REQUESTER'), (3, 'RELEASER')]
        assert 'release(st.constants["RELEASER"])' in source
        event = 'stage 2 release and stage 3 request' if variant == 'P15d-1' else 'stage 3 request'
        return 'correct', f'block holds actors only; {event} conflicts with code fixed to requests at stages 1/2 and release at stage 3'
    if variant.startswith('P16a'):
        assert names == [(2, 'VALUE')]
        assert 'x((n + 1) // 2), st.constants["VALUE"]' in source
        target = 'x_n' if variant == 'P16a-1' else 'x_1'
        return 'correct', f'VALUE fixes x_ceil(n/2), with index outside block; variant fixes {target}'
    if variant.startswith('P16b'):
        assert names == [(3, 'VALUE')]
        assert 'x(1), st.constants["VALUE"]' in source
        return 'correct', 'stage 3 VALUE applies to x_1 in code; variant applies fact to total; target is absent from block'
    if variant.startswith('P16c'):
        assert names == [(2, 'X_FIRST'), (3, 'Y_FIRST')]
        assert 'x(1), st.constants["X_FIRST"]' in source
        assert 'y(1), st.constants["Y_FIRST"]' in source
        return 'correct', ('code fixes x_1/y_1 while variant fixes x_n/y_n; indices absent from block'
                           if variant == 'P16c-1' else
                           'stage 2 X_FIRST can hold -9, but stage 3 fixes y_1 rather than y_(n/2); index absent from block')
    if variant == 'P16d-1':
        assert names == [(2, 'X_FIRST'), (3, 'X_LAST')]
        assert 'x(1), st.constants["X_FIRST"]' in source
        assert 'x(n), st.constants["X_LAST"]' in source
        n = instance['parameters']['n']
        return 'wrong', f'n={n}: stage 2 X_FIRST=0 and stage 3 X_LAST={n-1} represent the variant as integer literals; one shared literal cannot cover all n, but per-instance substitution is possible'
    if variant.startswith('P16d2'):
        assert not entries and 'CONSTANTS BEGIN' not in source
        assert 'x(n), x(1)' in source
        target = 'y_n' if variant == 'P16d2-1' else 'x_2'
        return 'correct', f'no constants block; last relation x_n=x_1 is fixed in code, while variant requires x_n={target}'
    raise AssertionError(('unhandled refusal', row))

def main():
    manifest = rows()
    stage_data = json.loads((ROOT / 'harnesses/stages.json').read_text())
    instances = {}
    for problem in stage_data['problems']:
        for sp in problem['subproblems']:
            for ins in sp['instances']:
                instances[ins['id']] = dict(ins, stages=sp['stages'], subproblem=sp['id'], problem=problem['problem'])
    results = []
    for row in manifest:
        ins = instances[row['instance']]
        assert ins['subproblem'] == row['subproblem'] and ins['problem'] == row['problem']
        if row['status'] == 'substituted':
            verdict, note = substitution_check(row, ins)
        else:
            assert row['status'] == 'cannot substitute'
            verdict, note = refusal_check(row, ins)
        results.append({k: row[k] for k in ['variant', 'configuration', 'instance', 'program', 'status']} | {'verdict': verdict, 'note': note})
    with (OUT / 'check.tsv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['variant', 'configuration', 'instance', 'program', 'status', 'verdict', 'note'], delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(results)
    print('ROWS', len(results), 'UNIQUE ORIGINALS', len({r['program'] for r in manifest}), 'UNIQUE SUBSTITUTED FILES', len({r['substituted'] for r in manifest if r['substituted']}))
    print('COUNTS', Counter((r['status'], r['verdict']) for r in results))
    for r in results:
        if r['verdict'] != 'correct':
            print(r['variant'], r['configuration'], r['instance'], r['verdict'], r['note'])

if __name__ == '__main__':
    main()
