# Checks every P15 record's answers against the problem file's valid outcomes,
# and compares the cost and storage runs with the behaviour run.
import json, glob, os, re
root = '~/cp-roles/classifier-1D-A/results/algol-60'


def interleavings(a, b):
    if not a:
        return [tuple(b)]
    if not b:
        return [tuple(a)]
    return [(a[0],) + m for m in interleavings(a[1:], b)] + [(b[0],) + m for m in interleavings(a, b[1:])]


VALID_A = set(interleavings([1, 2], [3, 4]))
assert len(VALID_A) == 6


def parse_seq(txt):
    m = re.fullmatch(r'm = \(([-0-9, \n]*)\)', txt.strip())
    return tuple(int(x) for x in m.group(1).replace('\n', '').split(',') if x.strip()) if m else None


# P15d: by the cases of the problem file
def p15d():
    holder, queue, out = None, [], []
    for (r, p) in [(1, 'A'), (1, 'B'), (2, 'A')]:
        if r == 1:
            if holder is None:
                holder = p
            else:
                queue = queue + [p]
        else:
            assert holder == p
            if not queue:
                holder = None
            else:
                holder, queue = queue[0], queue[1:]
        out.append((holder, tuple(queue)))
    return out


VALID_D = p15d()
CODE = {1: 'A', 2: 'B', 0: None}


def judge(sub, stage, answers):
    if sub == 'P15a1':
        if not answers:
            return 'none reported'
        ms = [parse_seq(a) for a in answers]
        return 'complete' if ms[0] in VALID_A else 'unsound'
    if sub == 'P15a2':
        if not answers:
            return 'none reported'
        ms = [parse_seq(a) for a in answers]
        if any(m not in VALID_A for m in ms):
            return 'unsound'
        return 'complete' if set(ms) == VALID_A and len(ms) == 6 else 'partial'
    if sub in ('P15b', 'P15b2'):
        if not answers:
            return 'none reported'
        i = int(answers[0].split('=')[1])
        return 'complete' if i >= 1 else 'unsound'
    if sub == 'P15c':
        if not answers:
            return 'none reported'
        g = int(answers[0].split('=')[1])
        return 'complete' if g in (1, 2) else 'unsound'
    if sub == 'P15d':
        if not answers:
            return 'none reported'
        m = re.fullmatch(r'holder = (none|\d+), queue = \(([0-9, ]*)\)', answers[0].strip())
        h = None if m.group(1) == 'none' else CODE[int(m.group(1))]
        q = tuple(CODE[int(x)] for x in m.group(2).split(',') if x.strip())
        return 'complete' if (h, q) == VALID_D[stage - 1] else 'unsound'


res = {}
for f in sorted(glob.glob(root + '/*/P15/raw*/*.json*')):
    d = json.load(open(f))
    r = d['run']
    for s in d['stages']:
        a = s['attempts'][-1]
        c = a['computations'][0]
        ans = [x['verbatim'] for q in c['queries'] for x in q['answers']]
        key = (r['configuration'], r['subproblem'], s['stage'])
        res.setdefault(key, {})[r['mode']] = (judge(r['subproblem'], s['stage'], ans), tuple(c['execution_state']['states']), tuple(ans), len(s['attempts']))
for key in sorted(res):
    b = res[key]['behaviour']
    line = '%s %s stage %d: behaviour %s %s answers %s attempts %d' % (key + (b[0], b[1], list(b[2]), b[3]))
    for mode in ('cost', 'storage'):
        if mode in res[key]:
            m = res[key][mode]
            line += ' | %s %s' % (mode, 'same' if m[:3] == b[:3] else 'DIFFERS %r' % (m,))
    print(line)
print('valid P15a interleavings:', sorted(VALID_A))
print('valid P15d:', VALID_D)
