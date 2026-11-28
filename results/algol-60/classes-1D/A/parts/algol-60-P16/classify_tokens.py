"""Classes the tokens of the ten P16 texts by construct (METRICS.md, Classing by construct).
Each source line is matched against SPEC (exact token text); a line may be split into
segments, each one construct. Bare begin/end/else lines are structural (rule 10): begin and
else take the class of the construct they continue, end that of its begin. Separators ';'
take the class of the construct that follows (rule 20). Whole procedures that are output
adapters (H, rule 13) or the holding machinery (R, rule 19) take that class throughout."""
import sys, json
sys.path.insert(0, '~/cp-roles/classes-1D-A/algol-60-P16')
from load import *

H13 = ('H', 'output adapter', 'METRICS rule 13; harness README 2.7.3')
PROC_DEFAULT = {
    'num': ('H', 'output adapter procedure num', 'METRICS rule 13; harness README 2.7.3'),
    'uname': ('H', 'output adapter procedure uname', 'METRICS rule 13; harness README 2.7.3'),
    'place': ('H', 'output adapter procedure place', 'METRICS rule 13; harness README 2.7.3'),
    'values': ('H', 'output adapter procedure values', 'METRICS rule 13; harness README 2.7.3'),
    'relations': ('H', 'output adapter procedure relations', 'METRICS rule 13; harness README 2.7.3'),
    'binds': ('H', 'output adapter procedure binds', 'METRICS rule 13; harness README 2.7.3'),
    'occur': ('R', 'procedure occur: occurrence lists of held relations', 'METRICS rule 19 (holding, written for the problem)'),
    'decide': ('R', 'procedure decide: a held relation is no longer held', 'METRICS rule 19 (holding)'),
    'propagate': ('R', 'procedure propagate: the queue of unknowns given values, followed through the occurrence lists', 'METRICS rule 19 (holding)'),
    'pose': ('R', 'procedure pose: a relation is stored as held, listed, examined and followed', 'METRICS rule 19 (holding)'),
    'give': ('R', 'procedure give: an unknown is marked known and queued', 'METRICS rule 19 (holding)'),
    'examine': ('R', 'procedure examine: the evaluator (holding part)', 'METRICS rule 19 (evaluator split: known-place tests and wait verdict are R)'),
}
P = lambda c, r: ('P', c, r)
R = lambda c, r: ('R', c, r)
Hh = lambda c, r: ('H', c, r)
R19 = 'METRICS rule 19 (holding: tests of known places, the wait verdict, the store)'
P19 = 'METRICS rule 19 (evaluator: computing a place, or testing a fully known relation, is P)'
HW = 'harness README 2.7.1/2.7.5 (harness words)'
HC = 'harness README 2.7.4 (counters that only count)'
HD = 'harness README 2.7.2 (message loop and dispatch)'
PEN = 'systems/algol-60 Values: encodings are P; METRICS rule 15'
PST = 'METRICS class P (the information of the stage); rule 6 (the set the problem states)'

def decl(first, items):
    """first: (text, cls); items: list of (identifier text incl. bounds, cls) -> segments with leading comma"""
    segs = [first]
    for txt, c in items:
        segs.append((', ' + txt, c))
    return segs

V = {}  # declared-variable classes
V.update({k: Hh('declaration of a harness word', HW) for k in ['cap', 'm', 'i', 'code', 'k']})
V['n'] = P('declaration of n, the instance size as the program uses it', 'harness README 2.7 (Not H: instance parameters)')
V['order'] = P('declaration of the arrival order', 'harness README 2.7 (Not H: instance parameters)')
V['nu'] = P('declaration of the number of unknowns (encoding)', PEN)
V['nx'] = P('declaration of the length of one chain (encoding)', PEN)
V['q'] = P('declaration of m = n/4', 'METRICS class P (the problem\'s vocabulary)')
V['nrmax'] = R('declaration of the size of the relation store', R19)
for k in ['nr', 'nheld', 'nknown', 'no', 'qh', 'qt', 'w', 'w2', 'u', 'o', 'r']:
    V[k] = R('declaration of a variable of the holding store', R19)
for k in ['sx', 'sw', 'sd', 'fx', 'mostx', 'tx', 'sxx', 'sxy']:
    V[k] = Hh('declaration of a counter', HC)
V['kval'] = P('declaration of the stage constant k', PST)
V['j'] = P('declaration of the index of the relations posed (i, j of the problem)', PST)
V['c'] = P('declaration of the contributor index c', PST)
V['tot'] = P('declaration of the unknown total (encoding as an index)', PEN)

def vdecl(keyword, names):
    segs = [(keyword + ' ' + names[0], V[names[0]])]
    for nm in names[1:]:
        segs.append((', ' + nm, V[nm]))
    segs.append((';', None))
    return segs

SPEC = {}
def S(line, segs):
    SPEC[line] = segs
def W(line, cls):
    SPEC[line] = [(line, cls)]

# ---- preamble
S('integer n , cap , m , i , code , k , order , nu , nrmax ;', vdecl('integer', 'n cap m i code k order nu nrmax'.split()))
S('integer n , cap , m , i , code , k , nu , nrmax , q ;', vdecl('integer', 'n cap m i code k nu nrmax q'.split()))
S('integer n , cap , m , i , code , k , nx , nu , nrmax ;', vdecl('integer', 'n cap m i code k nx nu nrmax'.split()))
W('ininteger ( 0 , n ) ; ininteger ( 0 , cap ) ; ininteger ( 0 , m ) ;', Hh('reading the instance line', HW))
W('n := read ; cap := read ; m := read ;', Hh('reading the instance line', HW))
W('order := 1 ;', R('a default arrival order, a case the problem does not give', 'METRICS rule 3 (a case the problem does not give)'))
S('for i := 1 step 1 until m do begin ininteger ( 0 , code ) ; order := code end ;',
  [('for i := 1 step 1 until m do begin ininteger ( 0 , code )', Hh('the loop that reads the instance codes', HW)),
   ('; order := code', P('the arrival order taken from the instance line', 'harness README 2.7 (Not H: an order as the program uses it)')),
   ('end', Hh('the loop that reads the instance codes', HW)), (';', None)])
S('for i := 1 step 1 until m do begin code := read ; order := code end ;',
  [('for i := 1 step 1 until m do begin code := read', Hh('the loop that reads the instance codes', HW)),
   ('; order := code', P('the arrival order taken from the instance line', 'harness README 2.7 (Not H: an order as the program uses it)')),
   ('end', Hh('the loop that reads the instance codes', HW)), (';', None)])
W('for i := 1 step 1 until m do ininteger ( 0 , code ) ;', Hh('the loop that reads the instance codes', HW))
W('for i := 1 step 1 until m do code := read ;', Hh('the loop that reads the instance codes', HW))
W('nu := if n < 1 then 1 else n ;', P('the number of unknowns x1..xn (encoding size)', PEN))
W('nx := if n < 1 then 1 else n ;', P('the length of one chain (encoding size)', PEN))
W('nu := 2 × nx ;', P('the number of unknowns x1..xn, y1..yn (encoding size)', PEN))
W('q := n ÷ 4 ;', P('m = n/4, the contributors\' segment length', 'METRICS class P (the problem\'s vocabulary)'))
W('nu := 4 × q + 2 ;', P('the number of unknowns x1..x4m+1 and total (encoding size)', PEN))
W('nrmax := nu + 2 ;', R('the size of the relation store', R19))
S('integer nr , nheld , nknown , no , qh , qt , kval , j , w , w2 , sx , sw , sd , fx , mostx , u , o , r ;',
  vdecl('integer', 'nr nheld nknown no qh qt kval j w w2 sx sw sd fx mostx u o r'.split()))
S('integer nr , nheld , nknown , no , qh , qt , kval , j , c , w , w2 , tot , sx , sw , sd , tx , fx , mostx , u , o , r ;',
  vdecl('integer', 'nr nheld nknown no qh qt kval j c w w2 tot sx sw sd tx fx mostx u o r'.split()))
S('integer nr , nheld , nknown , no , qh , qt , kval , j , w , w2 , sx , sxx , sxy , sw , sd , fx , mostx , u , o , r ;',
  vdecl('integer', 'nr nheld nknown no qh qt kval j w w2 sx sxx sxy sw sd fx mostx u o r'.split()))
for kw in ('Boolean', 'boolean'):
    W(f'{kw} inconsistent ;', P('declaration of the verdict that a relation does not hold (no solution)', P19))
    W(f'{kw} array held [ 1 : nrmax ] , kn [ 1 : nu ] ;', R('declaration of the held flags and the known flags', R19))
RS = R('declaration of the relation store', R19)
arr = [('integer array rk', RS), (', ra', RS), (', rb', RS), (', rc', RS),
       (', ex', Hh('declaration of a counter (examinations per relation)', HC)),
       ('[ 1 : nrmax ]', RS),
       (', val', P('declaration of the values of the unknowns', PEN)),
       (', ohd', R('declaration of the occurrence lists', R19)), (', otl', R('declaration of the occurrence lists', R19)),
       (', qu', R('declaration of the queue', R19)), ('[ 1 : nu ]', R('declaration of the occurrence lists and queue (bound pair shared with val)', R19)),
       (', orel , onext [ 1 : 2 × nrmax ]', R('declaration of the occurrence lists', R19))]
S('integer array rk , ra , rb , rc , ex [ 1 : nrmax ] , val , ohd , otl , qu [ 1 : nu ] , orel , onext [ 1 : 2 × nrmax ] ;', arr + [(';', None)])
S('integer array rk , ra , rb , rc , ex [ 1 : nrmax ] , val , ohd , otl , qu [ 1 : nu ] , orel , onext [ 1 : 2 × nrmax ] , sp [ 1 : 5 ] ;',
  arr + [(', sp [ 1 : 5 ]', R('declaration of the places of the held sum relation', R19)), (';', None)])

# ---- give
S('val [ u ] := v ; kn [ u ] := true ; nknown := nknown + 1 ;',
  [('val [ u ] := v', P('the unknown takes the value computed for it', P19)),
   ('; kn [ u ] := true ; nknown := nknown + 1', R('the unknown is marked known', R19)), (';', None)])

# ---- examine
EVR = R('evaluator: which places are known', R19)
W('integer a , b ;', R('evaluator: the places fetched from the store', R19))
S('integer a , b , t , s , miss , unk ;',
  [('integer a , b', R('evaluator: the places fetched from the store', R19)),
   (', t', P('declaration of the index over the five places of the sum', P19)),
   (', s', P('declaration of the partial sum', P19)),
   (', miss , unk', R('declaration of which places are unknown', R19)), (';', None)])
W('a := ra [ r ] ; b := rb [ r ] ;', R('evaluator: the places fetched from the store', R19))
W('ex [ r ] := ex [ r ] + 1 ;', Hh('counter', HC))
W('if rk [ r ] = 1 then', R('evaluator: dispatch on the kind of the held relation', R19))
W('else if rk [ r ] = 2 then', R('evaluator: dispatch on the kind of the held relation', R19))
for cnt in ('sx := sx + 1 ;', 'tx := tx + 1 ;', 'fx := fx + 1 ;', 'if ex [ r ] > mostx then mostx := ex [ r ] ;',
            'if a ≤ nx then sxx := sxx + 1 else sxy := sxy + 1 ;'):
    W(cnt, Hh('counter', HC))
for ln in ('if kn [ a ] ∧ kn [ b ] then', 'else if kn [ a ] then', 'else if kn [ b ] then', 'if kn [ a ] then',
           'if unk = 0 then', 'else if unk = 1 then'):
    W(ln, EVR)
DEC = R('evaluator: the relation is decided, held no longer', R19)
CNT = Hh('counter', HC)
S('begin sd := sd + 1 ; if val [ b ] ≠ val [ a ] + 1 then inconsistent := true ; decide ( r ) end',
  [('begin', EVR), ('sd := sd + 1', CNT),
   ('; if val [ b ] ≠ val [ a ] + 1 then inconsistent := true', P('evaluator: test of a fully known succ(a, b)', P19)),
   ('; decide ( r ) end', DEC)])
S('begin sd := sd + 1 ; give ( b , val [ a ] + 1 ) ; decide ( r ) end',
  [('begin', EVR), ('sd := sd + 1', CNT), ('; give ( b , val [ a ] + 1 )', P('evaluator: b = a + 1 computed', P19)), ('; decide ( r ) end', DEC)])
S('begin sd := sd + 1 ; give ( a , val [ b ] - 1 ) ; decide ( r ) end',
  [('begin', EVR), ('sd := sd + 1', CNT), ('; give ( a , val [ b ] - 1 )', P('evaluator: a = b - 1 computed', P19)), ('; decide ( r ) end', DEC)])
S('else sw := sw + 1', [('else', R('evaluator: the verdict that the relation waits', R19)), ('sw := sw + 1', CNT)])
S('begin if val [ a ] ≠ rc [ r ] then inconsistent := true end',
  [('begin', EVR), ('if val [ a ] ≠ rc [ r ] then inconsistent := true', P('evaluator: test of a known x = k', P19)), ('end', EVR)])
S('else give ( a , rc [ r ] ) ;', [('else', EVR), ('give ( a , rc [ r ] )', P('evaluator: x = k gives x its value', P19)), (';', None)])
W('decide ( r )', DEC)
S('s := 0 ; unk := 0 ; miss := 0 ;', [('s := 0', P('evaluator: the sum begins at 0', P19)), ('; unk := 0 ; miss := 0', EVR), (';', None)])
W('for t := 1 step 1 until 5 do', P('evaluator: the sum over the five places', P19))
S('if kn [ sp [ t ] ] then s := s + val [ sp [ t ] ] else begin unk := unk + 1 ; miss := t end',
  [('if kn [ sp [ t ] ] then', EVR), ('s := s + val [ sp [ t ] ]', P('evaluator: a known place added to the sum', P19)),
   ('else begin unk := unk + 1 ; miss := t end', EVR)])
S('if kn [ a ] then begin if val [ a ] ≠ s then inconsistent := true end',
  [('if kn [ a ] then begin', EVR), ('if val [ a ] ≠ s then inconsistent := true', P('evaluator: test of a fully known total relation', P19)), ('end', EVR)])
S('else give ( a , s ) ;', [('else', EVR), ('give ( a , s )', P('evaluator: total computed from the five places', P19)), (';', None)])
S('if kn [ a ] then begin give ( sp [ miss ] , val [ a ] - s ) ; decide ( r ) end',
  [('if kn [ a ] then begin', EVR), ('give ( sp [ miss ] , val [ a ] - s )', P('evaluator: the one unknown place computed from total', P19)), ('; decide ( r ) end', DEC)])
S('begin if val [ a ] ≠ val [ b ] then inconsistent := true ; decide ( r ) end',
  [('begin', EVR), ('if val [ a ] ≠ val [ b ] then inconsistent := true', P('evaluator: test of a fully known xn = x1', P19)), ('; decide ( r ) end', DEC)])
S('begin give ( b , val [ a ] ) ; decide ( r ) end',
  [('begin', EVR), ('give ( b , val [ a ] )', P('evaluator: xn = x1 gives one place the other\'s value', P19)), ('; decide ( r ) end', DEC)])
S('begin give ( a , val [ b ] ) ; decide ( r ) end',
  [('begin', EVR), ('give ( a , val [ b ] )', P('evaluator: xn = x1 gives one place the other\'s value', P19)), ('; decide ( r ) end', DEC)])

# ---- main
INIT = R('initialising the holding store (the counters\' zeroing is in the same statement)', R19)
for ln in ('nr := nheld := nknown := no := sx := sw := sd := fx := mostx := 0 ;',
           'nr := nheld := nknown := no := sx := sw := sd := tx := fx := mostx := 0 ;',
           'nr := nheld := nknown := no := sx := sxx := sxy := sw := sd := fx := mostx := 0 ;'):
    W(ln, INIT)
W('qh := 1 ; qt := 0 ;', R('initialising the queue', R19))
W('tot := nu ;', P('the unknown total, encoded as an index', PEN))
W('inconsistent := false ;', P('initial verdict: no relation found false', P19))
W('for u := 1 step 1 until nu do', R('initialising the known flags and occurrence lists', R19))
W('begin kn [ u ] := false ; ohd [ u ] := 0 ; otl [ u ] := 0 end ;', R('initialising the known flags and occurrence lists', R19))
W('for i := 1 while true do', Hh('the message loop', HD))
W('ininteger ( 0 , code ) ; ininteger ( 0 , k ) ;', Hh('reading a message', HW))
W('code := read ; k := read ;', Hh('reading a message', HW))
for ln in ('if k = 1 then', 'else if k = 2 then', 'else if k = 3 then'):
    W(ln, Hh('dispatch on the stage number', HD))
ORD = P('stage 1: dispatch on the arrival order the problem fixes', 'METRICS rule 2 (a guard that dispatches on the case); rule 6')
W('if order = 1 then', ORD); W('else if order = 2 then', ORD)
ST1 = P('stage 1: the succ relations posed, over the indices the problem states', PST)
for ln in ('begin for j := 1 step 1 until n - 1 do pose ( 1 , j , j + 1 , 0 ) end',
           'begin for j := n - 1 step - 1 until 1 do pose ( 1 , j , j + 1 , 0 ) end',
           'for j := 1 step 2 until n - 1 do pose ( 1 , j , j + 1 , 0 ) ;',
           'for j := 2 step 2 until n - 1 do pose ( 1 , j , j + 1 , 0 )',
           'for j := 1 step 1 until n - 1 do pose ( 1 , j , j + 1 , 0 ) ;',
           'for j := 1 step 1 until n - 1 do pose ( 1 , nx + j , nx + j + 1 , 0 )',
           'for c := 1 step 1 until 4 do',
           'begin for j := ( c - 1 ) × q + 1 step 1 until c × q do pose ( 1 , j , j + 1 , 0 ) end'):
    W(ln, ST1)
RDK = P('reading the stage constant', 'harness README 2.7 (reading the constants is the stage information, P)')
W('ininteger ( 0 , kval ) ;', RDK); W('kval := read ;', RDK)
STK = P('a later stage: the relation posed', PST)
for ln in ('j := ( n + 1 ) ÷ 2 ;', 'pose ( 2 , j , 0 , kval )', 'pose ( 2 , 1 , 0 , kval )', 'pose ( 2 , nx + 1 , 0 , kval )',
           'pose ( 2 , nx , 0 , kval )', 'pose ( 3 , nx , 1 , 0 )', 'pose ( 3 , tot , 0 , 0 )',
           'for j := 1 step 1 until 5 do sp [ j ] := ( j - 1 ) × q + 1 ;'):
    W(ln, STK)

OUTSTART = {'if ¬ inconsistent then'}

def classify(text):
    toks = load(text); ctx = contexts(toks)
    n = len(toks)
    cls = [None] * n
    L = {}
    for idx, (i, l, t) in enumerate(toks):
        L.setdefault(l, []).append(idx)
    first_proc = min(i for i in range(n) if ctx[i])
    out_region = False
    inner_begin_done = False
    for l in sorted(L):
        idxs = L[l]
        s = ' '.join(toks[i][2] for i in idxs)
        cc = ctx[idxs[0]]
        if s in OUTSTART: out_region = True
        if cc in PROC_DEFAULT and cc not in ('give', 'examine'):
            for i in idxs: cls[i] = PROC_DEFAULT[cc]
            continue
        if out_region and not cc:
            if s not in ('end',):
                for i in idxs: cls[i] = Hh('output of the answer and the observe block', 'METRICS rule 13; harness README 2.7.3')
                continue
        if idxs[0] == 0:
            cls[0] = P('the program block', 'METRICS rule 10 (the program as a whole)'); continue
        if s == 'begin' and not cc and idxs[0] < first_proc and not inner_begin_done:
            cls[idxs[0]] = P('the inner block whose arrays are sized from n', 'METRICS rule 10'); inner_begin_done = True; continue
        if s in SPEC:
            segs = SPEC[s]
            pos = 0
            for txt, c in segs:
                parts = txt.split(' ')
                for k, p in enumerate(parts):
                    assert toks[idxs[pos]][2] == p, (text, l, s, txt, p, toks[idxs[pos]][2])
                    cls[idxs[pos]] = c  # None for a separator, filled below
                    pos += 1
            assert pos == len(idxs), (text, l, s)
            continue
        if s in ('begin', 'end', 'else', 'end ;') or (toks[idxs[0]][2] == 'end' and cc in ('give', 'examine')):
            continue  # structural
        if cc in ('give', 'examine'):
            for i in idxs: cls[i] = PROC_DEFAULT[cc]
            continue
        raise SystemExit(f'unclassified line {text}:{l}: {s}')
    # structural pass: begin/else take the class of the preceding classed token; end that of its begin
    stack = []
    i = 0
    while i < n:
        t = toks[i][2]
        if t == 'begin':
            if cls[i] is None:
                j = i - 1
                while cls[j] is None or toks[j][2] == ';': j -= 1
                cls[i] = cls[j]
            stack.append(i)
        elif t == 'end':
            b = stack.pop()
            if cls[i] is None: cls[i] = cls[b]
            # end-comment tokens
            j = i + 1
            while j < n and toks[j][2] not in (';', 'end', 'else') and cls[j] is None and toks[j][1] == toks[i][1]:
                cls[j] = cls[i]; j += 1
        elif t == 'else' and cls[i] is None:
            j = i - 1
            while cls[j] is None or toks[j][2] == ';': j -= 1
            cls[i] = cls[j]
        i += 1
    # separators: rule 20
    for i in range(n - 1, -1, -1):
        if toks[i][2] == ';':
            j = i + 1
            while toks[j][2] == ';': j += 1
            cls[i] = (cls[j][0], cls[j][1], cls[j][2] + '; separator: METRICS rule 20') if 'rule 20' not in cls[j][2] else cls[j]
    for i in range(n):
        assert cls[i] is not None, (text, i, toks[i])
    # spans
    spans = []
    for i in range(n):
        c, con, rule = cls[i]
        rule0 = rule.replace('; separator: METRICS rule 20', '')
        if spans and spans[-1]['class'] == c and spans[-1]['construct'] == con and spans[-1]['to'] == i - 1:
            spans[-1]['to'] = i
            if 'rule 20' in rule and 'rule 20' not in spans[-1]['rule']:
                spans[-1]['rule'] += '; separators: METRICS rule 20'
        else:
            spans.append({'from': i, 'to': i, 'class': c, 'construct': con, 'rule': rule0 + ('; separators: METRICS rule 20' if 'rule 20' in rule else '')})
    return toks, spans

if __name__ == '__main__':
    res = {}
    for t in TEXTS:
        toks, spans = classify(t)
        cov = [0] * len(toks)
        for sp in spans:
            for k in range(sp['from'], sp['to'] + 1): cov[k] += 1
        assert all(c == 1 for c in cov)
        tot = {}
        for sp in spans: tot[sp['class']] = tot.get(sp['class'], 0) + sp['to'] - sp['from'] + 1
        print(t, len(toks), len(spans), dict(sorted(tot.items())))
        res[t] = spans
    json.dump(res, open('~/cp-roles/classes-1D-A/algol-60-P16/tokens.json', 'w'), ensure_ascii=False, indent=0)
