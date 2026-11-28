# Classes the tokens of the P15 texts of batch 1D, by construct, from line ranges
# and within-line splits. Run: python3 classify_tokens.py  (writes tokens.json here)
import csv, json, os, sys
from collections import defaultdict

TOK = '~/cp-roles/classifier-1D-A/results/algol-60/tokens'
OUT = os.path.dirname(os.path.abspath(__file__))

# rule labels
R_BLOCK = 'rule 10: the block that holds the query and its definitions takes the class of the program it introduces'
R_HW = 'harness README 2.7(5): declarations of variables that hold only harness words'
R_HREAD = 'harness README 2.7(1): statements that read the instance line and message words'
R_HLOOP = 'harness README 2.7(2): the message loop'
R_CONST = 'harness README 2.7: reading the constants is the stage information, P; rule 15 (encoding)'
R_ENC = 'systems file, Values, and rule 15: the sequence/atom encoding and its operations are P'
R_CNT = 'harness README 2.7(4): counters that only count, their declarations and increments'
R_ADAPT = 'rule 13: output adapter (prints answers or state the program already holds); harness README 2.7(3)'
R_TRANS = 'rule 3: mode-faithful transcription of the case, in the direction the query uses'
R_HEAD = 'rule 2: guard testing only its case\'s own head or stated condition; rule 3 case dispatch'
R_CONT = 'rule 3 (R covers arguments the problem does not give): the success continuation found, passed through the relation so that each solution is delivered'
R_REUSE = 'rule 16: a reset that only lets store be reused'
R_JUMP = 'rule 1: the go to that leaves the computation after the first answer only stops the search (order/termination), C'
R_LABEL = 'rule 1/10: the label that is the target of the jump out, part of the control construct'
R_ADDED = 'rule 3/4: a case the problem does not give (an added failure or undefined-input case)'
R_QUERY = 'rule 1: the query as the problem states it'
R_ANSWERGUARD = 'rule 13: code that decides whether the answer is reported is not an adapter; part of the added case (R)'


def T(pat):
    return pat.split()

# ---------------------------------------------------------------- P15a1/P15a2 shared part (lines 1-111)
def merge_lines(depth_counter=True):
    """ranges and splits for the merge procedure as P15a writes it, lines 39-78"""
    rng = []
    spl = {}
    spl[39] = [(None, 'P', 'merge procedure heading', R_TRANS), (T('found'), 'R', 'formal parameter found (continuation)', R_CONT), (T(')'), 'P', 'merge procedure heading', R_TRANS)]
    spl[40] = [(None, 'P', 'merge value and type specifications', R_TRANS), (T('procedure found'), 'R', 'specification of the continuation found', R_CONT)]
    return rng, spl


def a_common():
    rng = [
        (1, 1, 'P', 'program block', R_BLOCK),
        (10, 12, 'H', 'reads of the instance line and the message', R_HREAD),
        (14, 14, 'P', 'read of the constant La', R_CONST),
        (15, 15, 'P', 'inner block', R_BLOCK),
        (17, 17, 'P', 'arrays hd, tl: the sequence encoding', R_ENC),
        (19, 22, 'P', 'cons: construction of an encoded sequence', R_ENC),
        (24, 37, 'P', 'readseq: reading a constant sequence into the encoding', R_CONST),
        (42, 43, 'P', 'merge body block and local c', R_TRANS),
        (44, 44, 'H', 'recursion depth counter (depth, peak)', R_CNT),
        (46, 46, 'P', 'merge case 1: head test a = empty', R_HEAD),
        (49, 50, 'P', 'merge case 2: head test a nonempty', R_HEAD),
        (52, 52, 'P', 'merge case 2: close', R_TRANS),
        (54, 57, 'P', 'merge case 3: head test a nonempty and guard b nonempty', R_HEAD),
        (58, 58, 'H', 'counter mg3', R_CNT),
        (59, 60, 'P', 'merge case 3: m = <h> ++ m1, the cell made', R_TRANS),
        (62, 62, 'C', 'top := top - 1: the cell given back', R_REUSE),
        (63, 64, 'P', 'merge case 3: close', R_TRANS),
        (66, 69, 'P', 'merge case 4: head test b nonempty and guard a nonempty', R_HEAD),
        (70, 70, 'H', 'counter mg4', R_CNT),
        (71, 72, 'P', 'merge case 4: m = <h> ++ m1, the cell made', R_TRANS),
        (74, 74, 'C', 'top := top - 1: the cell given back', R_REUSE),
        (75, 76, 'P', 'merge case 4: close', R_TRANS),
        (77, 77, 'H', 'recursion depth counter', R_CNT),
        (78, 78, 'P', 'end of merge', R_TRANS),
        (80, 95, 'H', 'num: output adapter', R_ADAPT),
        (97, 111, 'H', 'printseq: output adapter', R_ADAPT),
    ]
    spl = {
        8: [(None, 'H', 'declarations n, cap, m, i, code, k (harness words)', R_HW), (T('la'), 'P', 'declaration of la (a constant)', R_CONST)],
        16: [(None, 'P', 'declarations top, a0, b0, lb, mv (encoding and query variables)', R_ENC), (T('nsol'), 'H', 'declarations of counters nsol, mg1-mg4, depth, peak', R_CNT)],
        47: [(None, 'P', 'merge case 1', R_TRANS), (T('mg1'), 'H', 'counter mg1', R_CNT), (T('m :='), 'P', 'merge case 1: m = b', R_TRANS), (T('found'), 'R', 'solution passed to the continuation found', R_CONT), (T('end'), 'P', 'merge case 1: close', R_TRANS)],
        51: [(None, 'P', 'merge case 2: guard b = empty', R_HEAD), (T('mg2'), 'H', 'counter mg2', R_CNT), (T('m :='), 'P', 'merge case 2: m = a', R_TRANS), (T('found'), 'R', 'solution passed to the continuation found', R_CONT), (T('end'), 'P', 'merge case 2: close', R_TRANS)],
        61: [(None, 'P', 'merge case 3: conjunct merge(a, b, m)', R_TRANS), (T('found'), 'R', 'continuation found passed on', R_CONT), (T(')'), 'P', 'merge case 3: conjunct merge(a, b, m)', R_TRANS)],
        73: [(None, 'P', 'merge case 4: conjunct merge(a, b, m)', R_TRANS), (T('found'), 'R', 'continuation found passed on', R_CONT), (T(')'), 'P', 'merge case 4: conjunct merge(a, b, m)', R_TRANS)],
    }
    r2, s2 = merge_lines()
    rng += r2; spl.update(s2)
    return rng, spl


def spec_P15a1():
    rng, spl = a_common()
    rng += [
        (113, 117, 'H', 'found: callback that prints the answer (output adapter)', R_ADAPT),
        (118, 118, 'C', 'go to done: leaves the recursion after the first answer', R_JUMP),
        (119, 119, 'H', 'found: end', R_ADAPT),
        (122, 124, 'P', 'reading the two constant sequences', R_CONST),
        (130, 130, 'C', 'label done', R_LABEL),
        (131, 141, 'H', 'observe block', R_ADAPT),
        (142, 142, 'P', 'inner block end', R_BLOCK),
        (143, 143, 'P', 'program end', R_BLOCK),
    ]
    spl[121] = [(None, 'P', 'top := 0: the empty cell store', R_ENC), (T('nsol'), 'H', 'counters set to 0', R_CNT), (T('0'), 'P', 'top := 0: the empty cell store', R_ENC)]
    spl[127] = [(None, 'P', 'the query merge(a, b, m)', R_QUERY), (T('found'), 'R', 'continuation found passed to the query', R_CONT), (T(')'), 'P', 'the query merge(a, b, m)', R_QUERY)]
    return rng, spl


def spec_P15a2():
    rng, spl = a_common()
    rng += [
        (113, 118, 'H', 'found: callback that prints each answer (output adapter)', R_ADAPT),
        (121, 123, 'P', 'reading the two constant sequences', R_CONST),
        (129, 139, 'H', 'observe block', R_ADAPT),
        (140, 140, 'P', 'inner block end', R_BLOCK),
        (141, 141, 'P', 'program end', R_BLOCK),
    ]
    spl[120] = [(None, 'P', 'top := 0: the empty cell store', R_ENC), (T('nsol'), 'H', 'counters set to 0', R_CNT), (T('0'), 'P', 'top := 0: the empty cell store', R_ENC)]
    spl[126] = [(None, 'P', 'the query merge(a, b, m)', R_QUERY), (T('found'), 'R', 'continuation found passed to the query', R_CONT), (T(')'), 'P', 'the query merge(a, b, m)', R_QUERY)]
    return rng, spl


def spec_P15b():
    rng = [
        (1, 1, 'P', 'program block', R_BLOCK),
        (9, 9, 'P', 'arrays hd, tl: the sequence encoding', R_ENC),
        (11, 14, 'P', 'cons: construction of an encoded sequence', R_ENC),
        (16, 29, 'P', 'readseq: reading a constant sequence into the encoding', R_CONST),
        (31, 34, 'P', 'zeros: heading and local s', R_TRANS),
        (35, 35, 'H', 'counter zeros1', R_CNT),
        (36, 38, 'P', 'zeros case 1: z = <0> ++ s if zeros(s), as a function (eager)', R_TRANS),
        (43, 44, 'P', 'merge body block and local c', R_TRANS),
        (46, 46, 'P', 'merge case 1: head test a = empty', R_HEAD),
        (49, 50, 'P', 'merge case 2: head test a nonempty', R_HEAD),
        (52, 52, 'P', 'merge case 2: close', R_TRANS),
        (54, 57, 'P', 'merge case 3: head test a nonempty and guard b nonempty', R_HEAD),
        (58, 58, 'H', 'counter mg3', R_CNT),
        (59, 60, 'P', 'merge case 3: m = <h> ++ m1, the cell made', R_TRANS),
        (62, 62, 'C', 'top := top - 1: the cell given back', R_REUSE),
        (63, 64, 'P', 'merge case 3: close', R_TRANS),
        (66, 69, 'P', 'merge case 4: head test b nonempty and guard a nonempty', R_HEAD),
        (70, 70, 'H', 'counter mg4', R_CNT),
        (71, 72, 'P', 'merge case 4: m = <h> ++ m1, the cell made', R_TRANS),
        (74, 74, 'C', 'top := top - 1: the cell given back', R_REUSE),
        (75, 77, 'P', 'merge case 4: close, end of merge', R_TRANS),
        (79, 80, 'P', 'position: heading and specifications', R_TRANS),
        (82, 82, 'R', 'position on the empty sequence: 0 for no solution (no such case in the problem)', R_ADDED),
        (84, 84, 'P', 'position case 1', R_TRANS),
        (86, 86, 'H', 'counter pos1', R_CNT),
        (87, 88, 'P', 'position case 1: i = 1', R_TRANS),
        (89, 91, 'P', 'position case 2: dispatch h differs from e, local j', R_HEAD),
        (93, 93, 'H', 'counter pos2', R_CNT),
        (94, 94, 'P', 'position case 2: conjunct position(e, t, j)', R_TRANS),
        (96, 96, 'P', 'end of position', R_TRANS),
        (98, 113, 'H', 'num: output adapter', R_ADAPT),
        (115, 117, 'R', 'found: continuation that chains the next conjunct after merge', R_CONT),
        (118, 118, 'P', 'conjunct position(e, m, i) for the m merge gives', R_TRANS),
        (119, 120, 'R', 'test of the failure value 0 of position', R_ADDED),
        (121, 122, 'H', 'counter nsol and the answer printed', R_ADAPT),
        (123, 123, 'C', 'go to done: leaves the search after the first answer', R_JUMP),
        (124, 125, 'R', 'found: close', R_CONT),
        (128, 130, 'H', 'reads of the instance line and the message', R_HREAD),
        (133, 135, 'P', 'reading the constants b and e', R_CONST),
        (138, 138, 'P', 'conjunct zeros(z)', R_QUERY),
        (142, 142, 'C', 'label done', R_LABEL),
        (143, 152, 'H', 'observe block', R_ADAPT),
        (153, 153, 'P', 'program end', R_BLOCK),
    ]
    spl = {
        8: [(None, 'H', 'declarations n, cap, m, i, code, k (harness words)', R_HW), (T('lb'), 'P', 'declarations lb, e, top, z0, b0, mv, iv', R_ENC), (T('nsol'), 'H', 'declarations of counters nsol, zeros1, mg1-mg4, pos1, pos2', R_CNT)],
        40: [(None, 'P', 'merge procedure heading', R_TRANS), (T('found'), 'R', 'formal parameter found (continuation)', R_CONT), (T(')'), 'P', 'merge procedure heading', R_TRANS)],
        41: [(None, 'P', 'merge value and type specifications', R_TRANS), (T('procedure found'), 'R', 'specification of the continuation found', R_CONT)],
        47: [(None, 'P', 'merge case 1', R_TRANS), (T('mg1'), 'H', 'counter mg1', R_CNT), (T('m :='), 'P', 'merge case 1: m = b', R_TRANS), (T('found'), 'R', 'solution passed to the continuation found', R_CONT), (T('end'), 'P', 'merge case 1: close', R_TRANS)],
        51: [(None, 'P', 'merge case 2: guard b = empty', R_HEAD), (T('mg2'), 'H', 'counter mg2', R_CNT), (T('m :='), 'P', 'merge case 2: m = a', R_TRANS), (T('found'), 'R', 'solution passed to the continuation found', R_CONT), (T('end'), 'P', 'merge case 2: close', R_TRANS)],
        61: [(None, 'P', 'merge case 3: conjunct merge(a, b, m)', R_TRANS), (T('found'), 'R', 'continuation found passed on', R_CONT), (T(')'), 'P', 'merge case 3: conjunct merge(a, b, m)', R_TRANS)],
        73: [(None, 'P', 'merge case 4: conjunct merge(a, b, m)', R_TRANS), (T('found'), 'R', 'continuation found passed on', R_CONT), (T(')'), 'P', 'merge case 4: conjunct merge(a, b, m)', R_TRANS)],
        83: [(None, 'R', 'position on the empty sequence: else of the added case', R_ADDED), (T('if'), 'P', 'position case 1: head test hd[m] = e', R_HEAD)],
        95: [(None, 'P', 'position case 2: i = j + 1', R_TRANS), (T('if'), 'R', 'propagation of the failure value 0', R_ADDED), (T('j +'), 'P', 'position case 2: i = j + 1', R_TRANS)],
        131: [(None, 'P', 'top := 0: the empty cell store', R_ENC), (T('nsol'), 'H', 'counters set to 0', R_CNT), (T('0'), 'P', 'top := 0: the empty cell store', R_ENC)],
        139: [(None, 'P', 'conjunct merge of the query', R_QUERY), (T('found'), 'R', 'continuation found: the next conjunct position', R_CONT), (T(')'), 'P', 'conjunct merge of the query', R_QUERY)],
    }
    return rng, spl


def spec_P15c():
    rng = [
        (1, 1, 'P', 'program block', R_BLOCK),
        (13, 13, 'P', 'grant body', R_TRANS),
        (15, 15, 'H', 'counter gr1', R_CNT),
        (16, 16, 'P', 'fact 1: g = p', R_TRANS),
        (17, 17, 'R', 'solution passed to the continuation found', R_CONT),
        (19, 19, 'H', 'counter gr2', R_CNT),
        (20, 20, 'P', 'fact 2: g = q', R_TRANS),
        (21, 21, 'R', 'solution passed to the continuation found', R_CONT),
        (22, 22, 'P', 'end of grant', R_TRANS),
        (24, 39, 'H', 'num: output adapter', R_ADAPT),
        (41, 45, 'H', 'found: callback that prints the answer (output adapter)', R_ADAPT),
        (46, 46, 'C', 'go to done: commits to the first solution, fact 2 never tried', R_JUMP),
        (47, 47, 'H', 'found: end', R_ADAPT),
        (50, 52, 'H', 'reads of the instance line and the message', R_HREAD),
        (53, 53, 'H', 'counters set to 0', R_CNT),
        (55, 55, 'P', 'reading the constants p and q', R_CONST),
        (61, 61, 'C', 'label done', R_LABEL),
        (62, 69, 'H', 'observe block', R_ADAPT),
        (70, 70, 'P', 'program end', R_BLOCK),
    ]
    spl = {
        8: [(None, 'H', 'declarations n, cap, m, i, code, k (harness words)', R_HW), (T('p'), 'P', 'declarations p, q, g', R_TRANS), (T('nsol'), 'H', 'declarations of counters nsol, gr1, gr2', R_CNT)],
        10: [(None, 'P', 'grant procedure heading', R_TRANS), (T('found'), 'R', 'formal parameter found (continuation)', R_CONT), (T(')'), 'P', 'grant procedure heading', R_TRANS)],
        11: [(None, 'P', 'grant value and type specifications', R_TRANS), (T('procedure found'), 'R', 'specification of the continuation found', R_CONT)],
        58: [(None, 'P', 'the query grant(A, B, g)', R_QUERY), (T('found'), 'R', 'continuation found passed to the query', R_CONT), (T(')'), 'P', 'the query grant(A, B, g)', R_QUERY)],
    }
    return rng, spl


def spec_P15d():
    rng = [
        (1, 1, 'P', 'program block', R_BLOCK),
        (9, 9, 'R', 'Boolean undefined: the flag of the added undefined-stage case', R_ADDED),
        (10, 10, 'P', 'arrays hd, tl: the sequence encoding', R_ENC),
        (12, 15, 'P', 'cons: construction of an encoded sequence', R_ENC),
        (17, 18, 'P', 'conc: heading (++ by the cases of conc)', R_ENC),
        (20, 20, 'P', 'conc case 1: head test a = empty', R_HEAD),
        (22, 24, 'P', 'conc case 2: dispatch, local c', R_HEAD),
        (25, 25, 'H', 'counter conc2', R_CNT),
        (26, 28, 'P', 'conc case 2: c by conc(a, b), <h> ++ c', R_ENC),
        (30, 45, 'H', 'num: output adapter', R_ADAPT),
        (47, 61, 'H', 'printseq: output adapter', R_ADAPT),
        (63, 65, 'H', 'printholder: output adapter', R_ADAPT),
        (68, 69, 'H', 'reads of the instance line', R_HREAD),
        (71, 71, 'P', 'holder := none, queue := empty: the named quantities\' initial values', R_TRANS),
        (73, 74, 'H', 'message loop', R_HLOOP),
        (76, 76, 'H', 'reads of the message words', R_HREAD),
        (78, 78, 'P', 'reading the stage constants r and p', R_CONST),
        (79, 79, 'R', 'undefined := false: the added case\'s flag reset', R_ADDED),
        (80, 81, 'P', 'dispatch on the stage: p requests', R_HEAD),
        (83, 83, 'P', 'request case: holder = none', R_HEAD),
        (85, 85, 'P', 'request case: otherwise', R_HEAD),
        (87, 89, 'P', 'dispatch on the stage: p releases', R_HEAD),
        (92, 92, 'P', 'release case: queue = empty', R_HEAD),
        (94, 94, 'P', 'release case: otherwise', R_HEAD),
        (96, 96, 'P', 'release: close', R_TRANS),
        (100, 101, 'R', 'the answer printed only when the stage is defined', R_ANSWERGUARD),
        (102, 102, 'H', 'the answer printed', R_ADAPT),
        (103, 103, 'R', 'close of the answer guard', R_ANSWERGUARD),
        (106, 119, 'H', 'observe block', R_ADAPT),
        (120, 120, 'H', 'message loop end', R_HLOOP),
        (121, 121, 'P', 'program end', R_BLOCK),
    ]
    spl = {
        8: [(None, 'H', 'declarations n, cap, m, i, code, k (harness words)', R_HW), (T('r'), 'P', 'declarations r, p, holder, queue, top', R_TRANS), (T('conc1'), 'H', 'declarations of counters conc1, conc2, req1, req2, rel1, rel2', R_CNT)],
        21: [(None, 'P', 'conc case 1', R_ENC), (T('conc1'), 'H', 'counter conc1', R_CNT), (T('conc :='), 'P', 'conc case 1: a ++ b = b', R_ENC)],
        70: [(None, 'P', 'top := 0: the empty cell store', R_ENC), (T('conc1'), 'H', 'counters set to 0', R_CNT), (T('0'), 'P', 'top := 0: the empty cell store', R_ENC)],
        84: [(None, 'P', 'request case 1', R_TRANS), (T('req1'), 'H', 'counter req1', R_CNT), (T('holder :='), 'P', 'request case 1: holder becomes p', R_TRANS)],
        86: [(None, 'P', 'request case 2', R_TRANS), (T('req2'), 'H', 'counter req2', R_CNT), (T('queue :='), 'P', 'request case 2: queue becomes queue ++ <p>', R_TRANS)],
        91: [(None, 'P', 'release: guard where holder = p', R_HEAD), (T('undefined'), 'R', 'added case: release by one who is not the holder', R_ADDED)],
        93: [(None, 'P', 'release case 1', R_TRANS), (T('rel1'), 'H', 'counter rel1', R_CNT), (T('holder :='), 'P', 'release case 1: holder becomes none', R_TRANS)],
        95: [(None, 'P', 'release case 2', R_TRANS), (T('rel2'), 'H', 'counter rel2', R_CNT), (T('holder :='), 'P', 'release case 2: holder becomes h, queue becomes t', R_TRANS)],
        97: [(None, 'P', 'dispatch on the stage: else', R_HEAD), (T('undefined'), 'R', 'added case: a stage that is neither a request nor a release', R_ADDED)],
    }
    return rng, spl


SPECS = {'P15a1': spec_P15a1, 'P15a2': spec_P15a2, 'P15b': spec_P15b, 'P15b2': spec_P15b, 'P15c': spec_P15c, 'P15d': spec_P15d}
SEPS = {';', ','}


def classify(path, prob):
    rows = list(csv.DictReader(open(path), delimiter='\t'))
    byline = defaultdict(list)
    for r in rows:
        byline[int(r['line'])].append((int(r['index']), r['token']))
    rng, spl = SPECS[prob]()
    cls = {}
    for (a, b, c, con, rule) in rng:
        for l in range(a, b + 1):
            if l in spl:
                raise SystemExit('%s: line %d in both range and split' % (path, l))
            for (i, t) in byline.get(l, []):
                if i in cls:
                    raise SystemExit('%s: token %d twice' % (path, i))
                cls[i] = (c, con, rule)
    for l, segs in spl.items():
        toks = byline[l]
        if not toks:
            raise SystemExit('%s: split line %d has no tokens' % (path, l))
        starts = []
        pos = 0
        for (pat, c, con, rule) in segs:
            if pat is None:
                starts.append(0)
                continue
            found = None
            for k in range(pos + 1, len(toks) - len(pat) + 1):
                if [t for (_, t) in toks[k:k + len(pat)]] == pat:
                    found = k
                    break
            if found is None:
                raise SystemExit('%s: line %d pattern %r not found in %r' % (path, l, pat, [t for _, t in toks]))
            starts.append(found)
            pos = found
        for si, (pat, c, con, rule) in enumerate(segs):
            end = starts[si + 1] if si + 1 < len(starts) else len(toks)
            for (i, t) in toks[starts[si]:end]:
                if i in cls:
                    raise SystemExit('%s: token %d twice' % (path, i))
                cls[i] = (c, con, rule)
    n = len(rows)
    missing = [i for i in range(n) if i not in cls]
    if missing:
        raise SystemExit('%s: uncovered tokens %r lines %r' % (path, missing[:20], sorted({int(rows[i]['line']) for i in missing})))
    # rule 20: a separator at the end of a construct takes the class of the construct that follows
    toks = [r['token'] for r in rows]
    for i in range(n - 1):
        if toks[i] in SEPS and cls[i] != cls[i + 1]:
            c, con, rule = cls[i + 1]
            cls[i] = (c, con, rule if 'rule 20' in rule else rule + '; separator: rule 20')
    # spans
    spans = []
    for i in range(n):
        c, con, rule = cls[i]
        if spans and spans[-1]['class'] == c and spans[-1]['construct'] == con and spans[-1]['rule'] == rule:
            spans[-1]['to'] = i
        else:
            spans.append({'from': i, 'to': i, 'class': c, 'construct': con, 'rule': rule})
    return spans, n


def main():
    out = {}
    totals = {}
    for cfg, ext in (('report', 'alg'), ('x1', 'a60')):
        for prob in SPECS:
            key = '%s/%s.%s' % (cfg, prob, ext)
            spans, n = classify('%s/%s.tokens.tsv' % (TOK, key), prob)
            # coverage check
            cov = []
            for s in spans:
                cov.extend(range(s['from'], s['to'] + 1))
            assert cov == list(range(n)), key
            out[key] = spans
            t = defaultdict(int)
            for s in spans:
                t[s['class']] += s['to'] - s['from'] + 1
            totals[key] = dict(t, total=n)
    json.dump(out, open(os.path.join(OUT, 'tokens.json'), 'w'), indent=1, ensure_ascii=False)
    for k, v in totals.items():
        print(k, v)


if __name__ == '__main__':
    main()
