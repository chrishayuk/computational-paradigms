"""Classes the tokens of the P16 texts of batch 1D (python), construct by
construct, by METRICS.md's rules. Reads the token files only; runs no
program. Writes tokens.json (the spans) and prints totals."""
import csv, json, sys
from collections import Counter

TOK = '~/cp-roles/classifier-1D-A/results/python/tokens/'
TEXTS = ['core/P16a.py', 'core/P16b.py', 'core/P16c.py', 'core/P16d.py', 'core/P16d2.py',
         'extended/P16a.py', 'extended/P16b.py', 'extended/P16c.py', 'extended/P16d.py',
         'extended/P16d2.py', 'stdlib-concurrency/P16b.py']

LAYOUT = {'<INDENT>', '<DEDENT>', '<NEWLINE>'}


def read(text):
    rows = list(csv.reader(open(TOK + text + '.tokens.tsv'), delimiter='\t',
                           quoting=csv.QUOTE_NONE))[1:]
    return [(int(r[0]), int(r[1]), r[2]) for r in rows]


def statements(toks):
    """Logical statements: tokens up to a NEWLINE. DEDENTs go with the
    statement that follows them (rule 20); INDENTs with the block header
    before them (rule 10)."""
    out, cur = [], []
    for t in toks:
        if t[2] == '<INDENT>' and not [c for c in cur if c[2] not in LAYOUT] and out:
            out[-1].append(t)            # opens the block of the header before it
            continue
        cur.append(t)
        if t[2] == '<NEWLINE>':
            out.append(cur)
            cur = []
    if cur:                               # DEDENTs at the end of the file
        out[-1].extend(cur)
    return out


def words(st):
    return [t[2] for t in st if t[2] not in LAYOUT]


# --- classes -----------------------------------------------------------
H13 = ('H', 'harness call', 'rule 13; harnesses/python/README.md section 7')
HOUT = ('H', 'output adapter: renders answers already computed', 'rule 13 (output adapter)')
HLOOP = ('H', 'stage loop header / stage dispatch', 'harness README section 7, items 1-2')
HPAR = ('H', 'read of s.params / s.constants / s.replay', 'harness README section 7, item 3')

EVAL_P = 'rule 19 (evaluator: computing a place, or testing a fully known relation, is P)'
EVAL_R = 'rule 19 (evaluator: tests of which places are known, and the verdict to wait, are R)'


def evaluator_stmt(fn, w):
    if w[0] == 'def':
        return ('P', 'evaluator %s: definition header' % fn, 'rule 3 / rule 19')
    if w[0] == 'if':
        return ('R', 'evaluator %s: test of which places are known' % fn, EVAL_R)
    if w == ['return', 'None']:
        return ('R', 'evaluator %s: verdict that the relation must wait' % fn, EVAL_R)
    if w[0] == 'return':
        return ('P', 'evaluator %s: a place computed from the others, or the relation tested' % fn, EVAL_P)
    raise ValueError((fn, w))


def split(st, segs):
    """segs: list of (predicate-free) (count or None, class-triple); None = rest."""
    out, i = [], 0
    for n, cls in segs:
        k = len(st) - i if n is None else n
        out += [cls] * k
        i += k
    assert i == len(st), (i, len(st), [t[2] for t in st])
    return out


def lead(st):
    """number of leading layout tokens (DEDENTs)."""
    i = 0
    while st[i][2] in LAYOUT:
        i += 1
    return i


def post_line(st, cfg, where):
    """post(<relation>) / q.wait(Relation(...)): the call that hands the
    relation to the holding mechanism is C (when it is examined: a freeze
    or post call); the relation itself is the stage's information, P; any
    s.constants read inside is H (with the comma before it, rule 20)."""
    t = [x[2] for x in st]
    L = lead(st)
    if t[L] == 'post':
        head = L + 2                     # post (
        call = ('C', 'post(): hands the relation to the holding mechanism (when it is examined)',
                'rules 1, 19; S-mechanisms.md (a freeze call is C)')
    else:
        assert t[L:L + 4] == ['q', '.', 'wait', '('], t
        head = L + 4
        call = ('C', 'q.wait(): freeze call of the suspension queue',
                'S-mechanisms.md ("a freeze call is C"); rule 19')
    # closing ')' of the call is the token before NEWLINE
    assert t[-1] == '<NEWLINE>' and t[-2] == ')'
    rel = ('P', 'the relation of the stage (%s)' % where, 'stage information; rule 1')
    cls = [call] * head + [rel] * (len(t) - 2 - head) + [call, call]
    # s.constants[...] inside: H, and the comma before it
    for j in range(len(t)):
        if t[j] == 'st' and t[j + 1] == '.' and t[j + 2] == 'constants':
            for k in range(j - 1, j + 6):
                cls[k] = HPAR
    return cls


def for_arrival(st, label):
    t = [x[2] for x in st]
    L = lead(st)
    j = t.index('st')
    # st . params [ "order" ] [ 0 ]  -> 8 tokens
    assert t[j:j + 8] == ['st', '.', 'params', '[', '"order"', ']', '[', '0'], t
    P = ('P', 'loop over the relations of %s in the arrival order the problem fixes' % label,
         'rule 6 (an enumeration the problem states); rule 10')
    return [P] * j + [HPAR] * 8 + [P] * (len(t) - j - 8)


def classify(text):
    cfg = text.split('/')[0]
    toks = read(text)
    sts = statements(toks)
    classes = []
    fn = None          # current top-level def/class
    method = None      # method inside class Relation
    depth = 0
    in_loop = False
    for st in sts:
        t = [x[2] for x in st]
        w = words(st)
        # track depth from leading DEDENTs, to know when a top-level def ends
        L = lead(st)
        depth -= sum(1 for x in t[:L] if x == '<DEDENT>')
        if depth == 0:
            fn = None
            method = None
        if w[0] in ('def', 'class') and depth == 0:
            fn = w[1]
        if fn == 'Relation' and w[0] == 'def':
            method = w[1]
        depth += sum(1 for x in t if x == '<INDENT>')
        depth -= sum(1 for x in t[L:] if x == '<DEDENT>')

        c = None
        # ---------------- module level
        if fn is None and in_loop:
            c = [None] * len(t)          # classed by classify_loop
        elif fn is None:
            if w[0] == 'while':
                in_loop = True
                c = [HLOOP] * len(t)
            elif w[0] == 'from' and w[1] == 'S':
                c = [('S', 'import of the listed S mechanism (suspension queue)',
                      'rule 12; S-mechanisms.md')] * len(t)
            elif w[0] == 'import' and w[1] == 'threading':
                c = [('C', 'import of threading (external mechanism) for the lock',
                      'METRICS class C (thread calls); rule 12')] * len(t)
            elif w[0] in ('VALUE', 'X_FIRST', 'Y_FIRST', 'X_LAST'):
                c = [('P', 'constants block entry: the information of a stage',
                      'harness README 3.1 (block entries are the stages\' information, classed by the rules)')] * len(t)
            elif w[0] == 'cp':
                c = [H13] * len(t)
            elif w[0] in ('known', 'held', 'watching', 'news', 'numbered') and w[1] == '=':
                c = [('S', 'store of the program-supplied propagator (%s)' % w[0],
                      'rule 19 (general over relations: S); rule 12')] * len(t)
            elif w[0] == 'failed' and w[1] == '=':
                c = [('S', ('record of relations found not to hold, written by the program-supplied Relation wrapper'
                            if cfg == 'extended' else 'store of the propagator: relations found not to hold'),
                      'rule 19 (general over relations: S)')] * len(t)
            elif w[0] == 'EVALUATOR':
                c = [('R', 'table binding the problem\'s relation names to their evaluators',
                      'rule 19 (written for the problem\'s own relations: R)')] * len(t)
            elif w[0] == 'sizes' and w[1] == '=':
                c = [('P', 'the problem\'s sizes n and m = n/4, kept for the contributors',
                      'rule 1 (vocabulary: m = n/4)')] * len(t)
            elif w[0] == 'store' and w[1] == '=':
                c = [('C', 'the lock guarding the shared store', 'METRICS class C (thread calls)')] * len(t)
            elif w[0] == 'q' and w[2] == 'Queue':
                c = [('C', 'creates the suspension queue (the scheduler of the goals)',
                      'METRICS class C; S-mechanisms.md (code around a mechanism)')] * len(t)
            elif w[0] == 'unknowns' and w[1] == '=' and w[2] == '{':
                c = [('R', 'table of the unknowns by name (name -> Var)',
                      'rule 3 (a definition the problem does not give)')] * len(t)
            else:
                raise ValueError((text, 'module', t))
        # ---------------- evaluators
        elif fn in ('succ', 'equal', 'plus'):
            c = [evaluator_stmt(fn, w)] * len(t)
        # ---------------- the program-supplied propagator (core, stdlib)
        elif fn in ('place', 'examine', 'propagate', 'post'):
            if w[0] == 'with':
                c = [('C', 'with store: the lock held while a relation is posted and propagated',
                      'METRICS class C (synchronisation); rule 10')] * len(t)
            else:
                c = [('S', 'program-supplied propagator: %s()' % fn,
                      'rule 19 (general over relations, reusable: S); rule 12')] * len(t)
        # ---------------- class Relation (extended)
        elif fn == 'Relation':
            if method == '__repr__':
                c = [('H', 'Relation.__repr__: renders a relation for observe() and the printed report',
                      'rule 13 (output adapter)')] * len(t)
            else:
                c = [('S', 'program-supplied goal wrapper Relation (%s)' % (method or 'class header'),
                      'rule 19 (general over relations, reused across problems: S); rule 12')] * len(t)
        # ---------------- the problem's unknowns, orders, contributors
        elif fn in ('x', 'y', 'unknown'):
            c = [('P', 'the problem\'s unknowns (%s)' % fn, 'rule 1 (vocabulary); rule 15')] * len(t)
        elif fn == 'arrival':
            c = [('P', 'the arrival orders the problem fixes', 'rule 6 (stated enumeration)')] * len(t)
        elif fn in ('C1', 'C2', 'C3', 'C4'):
            c = [('P', 'contributor %s: a separate computation, as the problem states' % fn,
                  'rule 1 (stage 1 information); harness README section 7 (not H)')] * len(t)
        elif fn == 'contribute':
            if w[0] in ('post',) or w[:3] == ['q', '.', 'wait']:
                c = post_line(st, cfg, 'succ(x_i, x_(i+1)), contributor c')
            elif w[:3] == ['q', '.', 'run']:
                c = [('C', 'q.run(): runs the ready goals (explicit scheduling)', 'METRICS class C')] * len(t)
            elif w[0] == 'report':
                c = [HOUT] * len(t)
            else:
                c = [('P', 'contributor c\'s segment, i = (c-1)m+1 .. cm', 'rule 1; rule 6')] * len(t)
        # ---------------- report
        elif fn == 'report':
            if w[0] == 'def':
                c = [HOUT] * len(t)
            elif w[0] in ('unknowns', 'names'):
                c = [('P', 'the query: the unknowns whose values are asked', 'METRICS class P (the query)')] * len(t)
            elif w[0] == 'if' and w[1] == 'failed':
                c = [('P', 'the conjunction has no solution when a relation fails: decides what is reported',
                      'rule 1; rule 13 (deciding which result is reported is not an adapter)')] * len(t)
            elif w[0] == 'with':
                c = [('C', 'with store: the lock held while the bindings are read',
                      'METRICS class C (synchronisation)')] * len(t)
            else:
                c = [HOUT] * len(t)
        else:
            raise ValueError((text, fn, t))

        classes.append(c)

    # second pass: statements inside the stage loop are module-level with depth>0;
    # they fell into the module branch only if they matched; redo them here.
    return sts, classes


def classify_loop(sts, classes, text):
    """Statements after the while header."""
    t0 = None
    for i, st in enumerate(sts):
        if words(st)[0] == 'while':
            t0 = i
    for i in range(t0 + 1, len(sts)):
        st = sts[i]
        t = [x[2] for x in st]
        w = words(st)
        if w[0] in ('if', 'elif') and w[1] == 'st':
            c = [HLOOP] * len(t)
        elif w[0] == 'if' and w[1] == 'not' and w[2] == 'st':
            c = [HPAR] * len(t)
        elif w[0] == 'n' and w[2:5] == ['st', '.', 'params']:
            c = [HPAR] * len(t)
        elif w[0] in ('unknowns', 'names'):
            c = [('P', 'the query: the unknowns whose values are asked', 'METRICS class P (the query)')] * len(t)
        elif w[0] == 'for':
            lbl = 'the y chain' if 'y' in w[w.index('for') + 1:] else 'the chain'
            c = for_arrival(st, 'stage 1')
        elif w[0] == 'post' or w[:3] == ['q', '.', 'wait']:
            c = post_line(st, None, 'stage information')
        elif w[:3] == ['q', '.', 'run']:
            c = [('C', 'q.run(): runs the ready goals (explicit scheduling)', 'METRICS class C')] * len(t)
        elif w[0] == 'report':
            c = [HOUT] * len(t)
        elif w[:4] == ['sizes', '[', '"n"', ']']:
            c = [HPAR] * len(t)
        elif w[:4] == ['sizes', '[', '"m"', ']']:
            L = lead(st)
            P = ('P', 'm = n/4, as the problem defines it', 'rule 1')
            c = [P] * (L + 5) + [HPAR] * 6 + [P] * (len(t) - L - 11)
            assert t[L + 5:L + 11] == ['st', '.', 'params', '[', '"n"', ']'], t
        elif w[0] == 'm' and w[1] == '=':
            c = [('P', 'm = n/4, as the problem defines it', 'rule 1')] * len(t)
        else:
            raise ValueError((text, 'loop', t))
        classes[i] = c


def spans(sts, classes):
    flat = []
    for st, c in zip(sts, classes):
        assert len(st) == len(c)
        for tok, cl in zip(st, c):
            flat.append((tok[0], cl))
    flat.sort()
    assert [f[0] for f in flat] == list(range(len(flat))), 'coverage'
    out = []
    for idx, cl in flat:
        if out and out[-1]['to'] == idx - 1 and (out[-1]['class'], out[-1]['construct'], out[-1]['rule']) == cl:
            out[-1]['to'] = idx
        else:
            out.append({'from': idx, 'to': idx, 'class': cl[0], 'construct': cl[1], 'rule': cl[2]})
    return out, len(flat)


if __name__ == '__main__':
    res = {}
    for text in TEXTS:
        sts, classes = classify(text)
        classify_loop(sts, classes, text)
        sp, n = spans(sts, classes)
        res[text] = sp
        cnt = Counter()
        for s in sp:
            cnt[s['class']] += s['to'] - s['from'] + 1
        print(text, n, dict(sorted(cnt.items())))
        if '-v' in sys.argv:
            for s, c in zip(sts, classes):
                print('   ', ''.join(sorted(set(x[0] for x in c))), ' '.join(x[2] for x in s))
    json.dump(res, open('~/cp-roles/classes-1D-A/python-P16/tokens.json', 'w'), indent=0)
