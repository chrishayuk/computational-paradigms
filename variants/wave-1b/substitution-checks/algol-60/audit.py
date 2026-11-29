"""Independent, text-only audit. Does not execute or modify repository code.

Expected values below were transcribed from set/p01.md ... set/p16.md and
encoded using committed CONSTANTS comments, not the verifier's generator.
"""
from pathlib import Path
from collections import Counter
import csv
import json
import re

WORK = Path('variants/wave-1b/substitution-checks/algol-60')
ROOT = Path('.')
SUB = ROOT / 'variants/wave-1b/substitutions/algol-60'
READS = set()

def read(p):
    READS.add(str(p))
    return p.read_text()

def constants(p):
    result = []
    for line in read(p).splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r'(\d+):\s*((?:[+-]?\d+\s*)+)', line)
        if not match:
            raise ValueError(f'{p}: malformed constants line {line!r}')
        result.append((int(match[1]), list(map(int, match[2].split()))))
    return result

def seq(s):
    return [len(s), *s]

def two_lengths(a, b):
    return [len(a), len(b), *a, *b]

def stages(*values):
    return [(i, v if isinstance(v, list) else [v]) for i, v in enumerate(values, 1)]

PICK = [3, 1, 2, 3]
# student Brown, Smith; maths C101, C301; takes B/C101, S/C101, S/C301.
CLOSED = [2, 1, 2, 2, 101, 301, 3, 1, 101, 2, 101, 2, 301]

def expected(row, n, params):
    v, sub = row['variant'], row['subproblem']
    number = int(v.rsplit('-', 1)[1].replace('V', ''))
    z = number - 1
    if sub == 'P01a': return [(3, [[-13], [41]][z])]
    if sub == 'P01b':
        a, b = [([5], [7, 8]), ([4, -1, 9], [])][z]
        return stages(seq(a), seq(b))
    if sub == 'P01c': return stages(seq([[3, 4], [-2]][z]))
    if sub.startswith('P02'):
        a, b, c = [(12, 5, 2), (20, 7, 10), (0, 1, 1)][z]
        if sub == 'P02c': return stages([a, b, c])
        order = params.get('order', ['R1', 'R2', 'R3'])
        return [(i, [a] if relation == 'R1' else [b, c])
                for i, relation in enumerate(order, 1) if relation != 'R2']
    if sub.startswith('P03'):
        data = {
            'P03a': [([], [7, -2]), ([4, 4, 9], [])],
            'P03b': [[5, 6, 7], []],
            'P03c': [([2], [1, 2, 3]), ([8, 9], [8, 9])],
            'P03d': [([2, 3], [1, 2, 3]), ([1], [1, 2, 3])],
            'P03e': [[6, -1, 6, 0], []],
            'P03f': [[9], [2, 7, 7, 5, 1]],
        }[sub][z]
        return stages(two_lengths(*data) if sub in ('P03a', 'P03c', 'P03d') else seq(data))
    if sub in ('P04a', 'P04b'):
        if v == 'P04b-2': return None
        return stages({'P04a': [6, -4], 'P04b': [0]}[sub][z])
    if sub in ('P04c', 'P04e'):
        data = {'P04c': [[1]*5, [1, 0, 1]], 'P04e': [[1]*7, [1, 1, 1, 0]]}[sub][z]
        return stages(seq(data))
    if sub == 'P05a': return stages(PICK, [0, 2][z], [3, 1][z])
    if sub == 'P05b': return stages([2, 3][z], PICK)
    if sub == 'P05c': return stages(PICK, [2, 0][z], [3, 1][z])
    if sub in ('P06a', 'P06b', 'P06c'):
        a, b = {'P06a': [(-3, -3), (0, 5)], 'P06b': [(4, 4), (-1, 7)],
                'P06c': [(8, 3), (-2, -2)]}[sub][z]
        return stages(a, b)
    if sub == 'P06d':
        a, b = [([5, 3, 5, 8, 1], [1, 5]), ([2, 4], [4, 2, 9])][z]
        return stages(two_lengths(a, b))
    if sub in ('P06e1', 'P06e2'):
        q = {'P06e1': [2, 101], 'P06e2': [1, 301]}[sub][z]
        return stages([q, *CLOSED])
    if sub.startswith('P07'):
        data = {'P07a': [[-4, 6, 10], [20, 20, -5]], 'P07b': [[3, -9], [10, 3]],
                'P07c': [[-6], [0]], 'P07d': [[-3, 12], [0, 0]],
                'P07e': [[5, -35], [0, 4]], 'P07f': [[-3, 4], [7, 7]],
                'P07g': [[0], [50]]}[sub][z]
        return stages(data)
    if sub == 'P08a': return [(6, seq([[-8], [3, 4]][z]))]
    if sub == 'P08c': return [(2, seq([[7, -3, 7], [5]][z])), (3, [0, 0])]
    if sub == 'P09a': return stages(seq([[4, -4], [0, 0, 9, 1]][z]))
    if sub == 'P09b': return stages([[5, 5, -2], [0, -1, 8]][z])
    if sub == 'P09c': return stages([-1, 4][z])
    if sub in ('P09d', 'P09d1', 'P09d2'): return stages([-5, 10][z])
    if sub == 'P09e': return stages([[3, 3], [1, 2]][z])
    if sub == 'P10a': return stages(*[[-4, 12, 0], [3, -9, 25]][z])
    if sub == 'P10b': return stages(*[[3, -4, 12, 0], [-1, 3, -9, 25]][z])
    if sub == 'P10c': return stages(*[[6, 3, 1, -2], [-5, 2, 20, 4]][z])
    if sub == 'P10d': return stages(PICK, [5, 2][z])
    if sub in ('P11a', 'P11b'):
        return stages([*PICK, {'P11a': [3, 4], 'P11b': [1, 3]}[sub][z]])
    if sub == 'P11c': return stages(PICK, [3, 2][z])
    if sub == 'P11d': return [(1, PICK), (3, [[2], [3]][z])]
    if sub.startswith('P12'):
        h = n // 2
        facts = {'P12a': [[[], [2] + [1]*(n-1)], [[1]*h + [2]*h, [2, 2]]],
                 'P12b': [[[1, 2]], [[2]*(n+1)]],
                 'P12c': [[[2]*(n-1) + [1]], [[2]*(n-1)]],
                 'P12d': [[[1]*(n-1) + [2]], [[1]*(n-1)]]}[sub][z]
        return stages([len(facts), *[x for fact in facts for x in seq(fact)]])
    if sub.startswith('P13'): return None
    if sub.startswith('P14'):
        messages = [[2, 1, 1, 1, 2, 2, 1], [1, 2, 2, 1, 1, 1, 2]][z]
        if sub == 'P14b': return stages(seq(messages[:5]))
        return stages(*messages[:5 if sub == 'P14a' else 7])
    if sub in ('P15a1', 'P15a2'):
        a, b = [([5], [6, 7, 8]), ([7, 3], [])][z]
        return stages(seq(a) + seq(b))
    if sub in ('P15b', 'P15b2'):
        element = [-6, 0][z]
        return stages([1, element, element])
    if sub == 'P15c': return None if z == 0 else stages([1, 1])
    if sub == 'P15d': return stages([1, 1], [2, 1], [1, 2]) if z == 0 else None
    if sub == 'P16d': return [(2, [[0], [4]][z]), (3, [n-1 if z == 0 else 3])]
    if sub.startswith('P16'): return None
    raise ValueError(f'unhandled {row}')

def normalized_program(p):
    return read(p).replace('\u0332', '')

def comment(p):
    text = normalized_program(p)
    return re.search(r'comment CONSTANTS\s+(.*?);', text).group(1)

def main():
    rows = list(csv.DictReader(read(SUB / 'manifest.tsv').splitlines(), delimiter='\t'))
    stage_data = json.loads(read(ROOT / 'harnesses/stages.json'))
    instances = {}
    for problem in stage_data['problems']:
        for sub in problem['subproblems']:
            for inst in sub['instances']:
                instances[inst['id']] = sub, inst['parameters']
    # Read all variant descriptions, never the set's checker or compiled file.
    for i in range(1, 17):
        read(WORK / f'set/p{i:02}.md')
    failures = []
    layouts = {}
    sources = {}
    results = []
    for manifest_line, row in enumerate(rows, 2):
        sub, params = instances[row['instance']]
        assert sub['id'] == row['subproblem']
        assert row['problem'] == row['subproblem'][:3]
        n = params.get('n', 0)
        exp = expected(row, n, params)
        p = ROOT / row['program']
        source = normalized_program(p)
        sources[row['program']] = source
        layout = comment(p)
        layouts.setdefault(p.stem, set()).add(layout)
        original_path = p.with_suffix('.constants')
        original = constants(original_path) if original_path.exists() else []
        valid_stages = {s['stage'] for s in sub['stages']}
        assert all(k in valid_stages for k, _ in original)
        if row['status'] == 'substituted':
            assert exp is not None, row
            actual = constants(SUB / row['substituted'])
            errors = []
            if [k for k, _ in actual] != [k for k, _ in original]:
                errors.append('stage tags, entry count or entry order differs from original')
            if [k for k, _ in exp] != [k for k, _ in original]:
                errors.append('original layout does not match independently encoded variant')
            if actual != exp:
                errors.append(f'expected {exp!r}; got {actual!r}')
            if errors:
                verdict, note = 'wrong', '; '.join(errors)
                failures.append((manifest_line, row['variant'], row['configuration'], row['instance'], note))
            else:
                verdict = 'correct'
                note = 'All stage values match the variant; original tags, entries and order retained; unchanged constants retained.'
                if row['problem'] in ('P12', 'P16'):
                    note += f' Evaluated for n={n}.'
        else:
            assert row['status'] == 'cannot substitute' and exp is None, row
            verdict, note = check_cannot(row, source, original_path, original, n)
        results.append({k: row[k] for k in ('variant', 'configuration', 'instance', 'program', 'status')} |
                       {'verdict': verdict, 'note': note})
    assert all(len(v) == 1 for v in layouts.values()), 'configuration layout disagreement'
    # Check the reason-bearing executable fragments separately in every configuration.
    counts = Counter((r['status'], r['verdict']) for r in results)
    print('Rows:', len(results), 'Unique programs:', len(sources), 'Unique layouts:', len(layouts))
    print('Counts:', sorted(counts.items()))
    print('Substituted mismatches:', failures)
    with (WORK / 'check.tsv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['variant', 'configuration', 'instance', 'program', 'status', 'verdict', 'note'], delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(results)
    (WORK / 'audit.reads.txt').write_text('\n'.join(sorted(READS)) + '\n')
    return results, counts

def check_cannot(row, source, original_path, original, n):
    """Static checks of committed code; no interpretation or execution of ALGOL."""
    sub, v = row['subproblem'], row['variant']
    if sub == 'P04b':
        assert 'k, the integer of the alternative x = k' in source
        assert 'integer x, c' in source
        return 'unclear', ('The local CONSTANTS comment calls k an integer, but programs/algol-60/README.md also says atoms use integer codes and assigns A code 1. Whether code 1 represents A here or only integer 1 is not specified unambiguously; the impossibility claim is not established.')
    if sub.startswith('P13'):
        lo = -7 if v == 'P13-V1' else -n
        hi = lo + n - 1
        if sub in ('P13e', 'P13f'):
            assert not original_path.exists() and 'CONSTANTS none.' in source
            assert 's[i] := i' in source
            return 'correct', f'No constants file; the code builds 1..n. Variant requires {lo}..{hi} for n={n}.'
        assert original == [(1, [1])]
        assert 's0 := range(lo, n)' in source
        assert 'k, the first place of range(k, n, s)' in source
        return 'correct', f'Only the lower endpoint is in the file; the upper endpoint is harness n={n}, whereas the variant requires {hi} (start {lo}).'
    if sub in ('P15c', 'P15d'):
        assert 'A being 1 and B being 2' in source
        # Both store and print atom codes generically, without a 1/2 whitelist.
        if sub == 'P15c':
            assert 'g := p' in source and 'g := q' in source
        else:
            assert 'holder := p' in source and 'cons(p, 0)' in source
        return 'unclear', ('The declared mapping gives A=1 and B=2 but no C code. The program accepts, stores and prints integer atom codes without restricting them to 1/2; a fresh code such as 3 fits. The permitted documentation does not settle whether extending the mapping is allowed, so the stated inability cannot be confirmed.')
    if sub == 'P16a':
        assert original == [(2, [0])]
        assert 'j := (n + 1) ÷ 2' in source and 'pose(2, j, 0, kval)' in source
        target = n if v == 'P16a-1' else 1
        assert target != (n + 1) // 2
        return 'correct', f'The only file value fixes x_j with j={(n+1)//2}; the variant fixes x_{target}. The index is in code, not in the file.'
    if sub == 'P16b':
        assert original == [(3, [0])]
        assert 'pose(2, 1, 0, kval)' in source
        return 'correct', 'Stage 3 file holds only the value of x1; its target is fixed in code. Variant changes the target to total.'
    if sub == 'P16c':
        assert original == [(2, [0]), (3, [5])]
        assert 'pose(2, 1, 0, kval)' in source and 'pose(2, nx + 1, 0, kval)' in source
        return 'correct', ('Only x1/y1 values are in the file; targets are fixed in code. ' +
                           ('Variant requires x_n/y_n.' if v == 'P16c-1' else f'Variant stage 3 requires y_{n//2}; substituting stage 2 alone is incomplete.'))
    if sub == 'P16d2':
        assert not original_path.exists() and 'CONSTANTS none.' in source
        assert 'pose(3, nx, 1, 0)' in source
        return 'correct', 'No constants file; final equality x_n=x1 has its targets in code. Variant changes an equality target.'
    raise AssertionError(row)

if __name__ == '__main__':
    main()
