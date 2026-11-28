# Classes the tokens of the 19 distinct texts of batch 1D, P13-P14 (python), by construct.
# Reads the frozen token files only (results/python/tokens/...); does not re-tokenize.
# Each physical line's code (its non-layout tokens joined by spaces) is looked up in SPEC,
# with the enclosing def/class path as context; INDENT and DEDENT take the class of the
# compound statement they open or close (rule 10); NEWLINE takes the class of its statement.
import csv, json, sys, collections

T = '~/cp-roles/classifier-1D-A/results/python/tokens/'
TEXTS = ['core/P13a', 'core/P13b', 'core/P13c', 'core/P13d', 'core/P13e', 'core/P13f',
         'core/P14a', 'core/P14b', 'core/P14c',
         'extended/P13a', 'extended/P13b', 'extended/P13c', 'extended/P13d',
         'extended/P14a', 'extended/P14b', 'extended/P14c',
         'stdlib-concurrency/P14a', 'stdlib-concurrency/P14b', 'stdlib-concurrency/P14c']
LAYOUT = {'<INDENT>', '<DEDENT>', '<NEWLINE>'}

# ---- constructs: key -> (class, construct, rule)
K = {
 # H
 'H_loop': ('H', 'stage loop header (cp.stage())', 'harness README 7.1'),
 'H_k': ('H', 'test dispatching on the stage number', 'harness README 7.2'),
 'H_replay': ('H', 'test on s.replay that only suppresses answering during a replay', 'harness README 7.3'),
 'H_read': ('H', 'reading s.constants[...] / s.params[...]', 'harness README 7.3; rule 20 for a separator before it'),
 'H_reg': ('H', 'registration call (cp.bindings / cp.held / cp.pending / cp.suspended / cp.relations)', 'harness README 7.4'),
 'H_answer': ('H', 'cp.answer with its format string', 'harness README 7.4, 7.5'),
 'H_adapter': ('H', 'output adapter: renders an answer or a term already computed (show / Shown / __repr__ / report)', 'METRICS rule 13; harness README 7.5'),
 'H_collect': ('H', 'dict that only collects the answers for cp.bindings', 'METRICS rule 13 (collects for the harness answers already computed)'),
 'H_regonly': ('H', 'structure or update whose only effect is what observe() reads (registration list / stack passed only to be registered)', 'METRICS rule 13'),
 # P
 'P_const': ('P', 'stage information: constants-block entry', 'harness README 7 (block entries classed by the rules); stage information is P'),
 'P_def': ('P', 'transcription of a defined relation: function header', 'METRICS rule 3 (mode-faithful transcription)'),
 'P_guard': ('P', 'case dispatch / head test of the problem\'s own case', 'METRICS rules 2, 3'),
 'P_case': ('P', 'case body of the problem\'s definition', 'METRICS rule 3'),
 'P_decomp': ('P', 'construction / decomposition of encoded values (<h> ++ t as (h, t), <> as ())', 'METRICS rule 15'),
 'P_arith': ('P', 'arithmetic relation evaluated in the direction the query uses', 'METRICS rule 8'),
 'P_query': ('P', 'the query / posing of the stage\'s information', 'METRICS table (P: the information of each stage; the query)'),
 'P_native': ('P', 'native algorithm of P13e/P13f (built-ins range, list, sum, slice [::-1])', 'METRICS rule 18; rule 9 (built-ins listed)'),
 'P_rel': ('P', 'transcription of a relation as a generator of its cases (head unification, body goals)', 'METRICS rules 2, 3, 15'),
 'P_var': ('P', 'fresh unknown of a case head or of the query (S Var construction)', 'METRICS rule 15'),
 'P_nil': ('P', 'encoding of <> as ()', 'METRICS rule 15'),
 'P_state': ('P', 'the counter\'s count, 0 at first (run(m, 0)), held by the process', 'problems/14 Vocabulary (process holding its count is P)'),
 'P_bind': ('P', 'the unknowns r and their values (r = c)', 'METRICS rules 15, 19 (computing / testing the relation is P)'),
 'P_fail': ('P', 'record that the relation does not hold (r = c fails), from which "no solution" is reported', 'METRICS rule 1 (changes the reported values on inputs where run fails)'),
 'P_proc': ('P', 'the counter as a process over its messages (recursion of run over the stream)', 'problems/14 Vocabulary; METRICS rule 3'),
 'P_msgs': ('P', 'the messages taken in their order (run\'s recursion over the sequence)', 'problems/14 Vocabulary; METRICS rule 3'),
 'P_stream': ('P', 'stream encoding of the messages (m = <message> ++ t), the stage\'s information', 'METRICS rule 15; problems/14 (messages posed with run(m, 0))'),
 'P_ret': ('P', 'verdict that the case holds / does not hold', 'METRICS rule 19 (deciding the relation is P)'),
 # C
 'C_search': ('C', 'search directive: enumerate the solutions with S search', 'S-mechanisms.md ("a search or labelling directive ... is C"); METRICS rule 6'),
 'C_wait': ('C', 'freeze-like call: posting a goal on S\'s suspension queue', 'S-mechanisms.md ("a freeze call is C"); METRICS table (coroutine and freeze calls)'),
 'C_qrun': ('C', 'explicit scheduling: run the ready goals of the queue', 'METRICS table (explicit scheduling)'),
 'C_queue': ('C', 'creation of the suspension queue instance used for scheduling', 'METRICS table (C: suspension, scheduling)'),
 'C_thread': ('C', 'thread / queue call (threading, queue): synchronisation and scheduling of the counter process', 'METRICS table (engine and thread calls)'),
 # R
 'R_known': ('R', 'test of which places are known / verdict that the relation must wait', 'METRICS rule 19 (the holding, not the relation)'),
 'R_nocase': ('R', 'explicit case the problem does not give: no case of run holds', 'METRICS rule 3 (cases the problem does not give), rule 4'),
 'R_holder': ('R', 'goal wrapper written for the problem\'s own relation, holding run until its stream is bound', 'METRICS rule 19 (written for the problem\'s own relations: R)'),
 'R_end': ('R', 'pointer to the stream\'s open end (an auxiliary the problem does not give)', 'METRICS table (R: definitions the problem file does not give)'),
 # S
 'S_import_search': ('S', 'import of the listed mechanism: backtracking search (S/search.py)', 'METRICS rule 12; S-mechanisms.md'),
 'S_import_suspend': ('S', 'import of the listed mechanism: suspension queue (S/suspend.py: Var, Queue, deref)', 'METRICS rule 12; S-mechanisms.md'),
 'S_unify': ('S', 'program\'s own mechanism "unify" (a unifier over terms, with its binder and trail)', 'METRICS rules 12, 15 (a unifier is S), 19'),
 'S_resol': ('S', 'program\'s own mechanism "resolution" (children, done: SLD reduction of a goal list)', 'METRICS rules 12, 19 (general over relations)'),
}

# ---- line specs: code -> key, or list of (count|None, key); lookups may be prefixed by
# "<cfg>:", "<prob>:" and/or "<ctx>|", "#<n>" suffix for the n-th occurrence in a context.
SPEC = {
 # shared, harness
 'while ( st := cp . stage ( ) ) is not None :': 'H_loop',
 'if st . k == 1 :': 'H_k',
 'if not st . replay :': 'H_replay',
 'cp . bindings ( known )': 'H_reg',
 'cp . relations ( range = range_ )': 'H_reg',
 'cp . relations ( range = range_ , sum = sum_ )': 'H_reg',
 'cp . relations ( range = range_ , conc = conc , rev = rev )': 'H_reg',
 'cp . relations ( range = range_ , revacc = revacc , racc = racc )': 'H_reg',
 'cp . relations ( range = range_ , sum = sum_ , plus = plus )': 'H_reg',
 'cp . relations ( run = run )': 'H_reg',
 'cp . held ( "the counter\'s state" , state )': 'H_reg',
 'cp . held ( "messages for which no case of run holds" , failed )': 'H_reg',
 'cp . held ( "relations found not to hold" , failed )': 'H_reg',
 'cp . pending ( "choice points of the search" , stack )': 'H_reg',
 'cp . bindings ( reads )': 'H_reg',
 'cp . suspended ( "goals waiting for a binding" , q . held )': 'H_reg',
 'cp . suspended ( "counter processes waiting for messages" , processes )': 'H_reg',
 'cp . bindings ( { "s" : Shown ( seq ) } )': 'H_reg',
 'cp . bindings ( { "s" : Shown ( seq ) , "k" : Shown ( k ) } )': 'H_reg',
 'cp . bindings ( { "s" : Shown ( seq ) , "r" : Shown ( r ) } )': 'H_reg',
 'def show ( s ) :': 'H_adapter', 'def show ( t ) :': 'H_adapter', 'class Shown :': 'H_adapter',
 'def report ( ) :': 'H_adapter', 'def __repr__ ( self ) :': 'H_adapter',
 'report ( )': 'H_adapter',
 # constants
 'START = 1': 'P_const',
 'MESSAGE = "inc"': 'P_const',
 'MESSAGE = ( "read" , "r1" )': 'P_const', 'MESSAGE = ( "read" , "r2" )': 'P_const', 'MESSAGE = ( "read" , "r3" )': 'P_const',
 'MESSAGES = ( "inc" , "inc" , ( "read" , "r1" ) , "inc" , ( "read" , "r2" ) )': 'P_const',
 # P13 core
 'P13:known = { }': 'H_collect',
 'def range_ ( m , n ) :': 'P_def',
 'if m > n :': 'P_guard',
 'return ( )': 'P_case',
 'if m <= n :': 'P_guard',
 'return ( m , range_ ( m + 1 , n ) )': 'P_case',
 'known [ "s" ] = range_ ( st . constants [ "START" ] , st . params [ "n" ] )': 'P_query',
 'def sum_ ( s ) :': 'P_def', 'if not s :': 'P_guard', 'return 0': 'P_case', 'h , t = s': 'P_decomp',
 'j = sum_ ( t )': 'P_case', 'return h + j': 'P_arith',
 'known [ "k" ] = sum_ ( known [ "s" ] )': 'P_query',
 'def conc ( a , b ) :': 'P_def', 'if not a :': 'P_guard', 'return b': 'P_case', 'h , t = a': 'P_decomp',
 'return ( h , conc ( t , b ) )': 'P_case',
 'def rev ( a ) :': 'P_def', 'h , l = a': 'P_decomp', 'q = rev ( l )': 'P_case', 'return conc ( q , ( h , ( ) ) )': 'P_case',
 'known [ "r" ] = rev ( known [ "s" ] )': 'P_query',
 'def revacc ( a ) :': 'P_def', 'return racc ( a , ( ) )': 'P_case', 'def racc ( a , c ) :': 'P_def',
 'return c': 'P_case', 'return racc ( t , ( h , c ) )': 'P_case',
 'known [ "r" ] = revacc ( known [ "s" ] )': 'P_query',
 'xs = list ( range ( st . constants [ "START" ] , st . params [ "n" ] + 1 ) )': 'P_native',
 'known [ "k" ] = sum ( xs )': 'P_native',
 'known [ "r" ] = xs [ : : - 1 ]': 'P_native',
 # P13 extended
 'from S . search import search , undo': 'S_import_search',
 'from S . suspend import Var , Queue , deref': 'S_import_suspend',
 'binder = Queue ( )': 'S_unify',
 'trail = [ ]': 'S_unify',
 'stack = [ ]': 'H_regonly',
 'NIL = ( )': 'P_nil',
 'def unify ( x , y ) :': 'S_unify',
 'def children ( goals ) :': 'S_resol', 'def done ( goals ) :': 'S_resol',
 'def range_ ( m , n , s ) :': 'P_rel',
 'm , n = deref ( m ) , deref ( n )': 'P_decomp',
 'if m > n and unify ( s , NIL ) :': 'P_rel',
 'yield ( )': 'P_rel',
 't = Var ( "t" )': 'P_var',
 'if m <= n and unify ( s , ( m , t ) ) :': 'P_rel',
 'yield ( ( range_ , ( m + 1 , n , t ) ) , )': 'P_rel',
 'seq = Var ( "s" )': 'P_var',
 'seq , k = Var ( "s" ) , Var ( "k" )': 'P_var',
 'seq , r = Var ( "s" ) , Var ( "r" )': 'P_var',
 'query = ( ( range_ , ( st . constants [ "START" ] , st . params [ "n" ] , seq ) ) , ( ) )': 'P_query',
 'query = ( ( range_ , ( st . constants [ "START" ] , st . params [ "n" ] , seq ) ) ,': 'P_query',
 '( ( sum_ , ( seq , k ) ) , ( ) ) )': 'P_query',
 '( ( rev , ( seq , r ) ) , ( ) ) )': 'P_query',
 '( ( revacc , ( seq , r ) ) , ( ) ) )': 'P_query',
 'for _ in search ( query , children , done , trail , stack ) :': [(12, 'C_search'), (2, 'H_regonly'), (None, 'C_search')],
 'def sum_ ( s , k ) :': 'P_rel', 'if unify ( ( s , k ) , ( NIL , 0 ) ) :': 'P_rel',
 'h , t , j = Var ( "h" ) , Var ( "t" ) , Var ( "j" )': 'P_var', 'if unify ( s , ( h , t ) ) :': 'P_rel',
 'yield ( ( sum_ , ( t , j ) ) , ( plus , ( h , j , k ) ) )': 'P_rel',
 'def plus ( a , b , c ) :': 'P_arith', 'if unify ( c , deref ( a ) + deref ( b ) ) :': 'P_arith',
 'plus|yield ( )': 'P_arith',
 'def conc ( a , b , c ) :': 'P_rel', 'if unify ( ( a , b ) , ( NIL , c ) ) :': 'P_rel',
 'h , a1 , c1 = Var ( "h" ) , Var ( "a1" ) , Var ( "c1" )': 'P_var',
 'if unify ( ( a , c ) , ( ( h , a1 ) , ( h , c1 ) ) ) :': 'P_rel', 'yield ( ( conc , ( a1 , b , c1 ) ) , )': 'P_rel',
 'def rev ( a , b ) :': 'P_rel', 'if unify ( ( a , b ) , ( NIL , NIL ) ) :': 'P_rel',
 'h , l , q = Var ( "h" ) , Var ( "l" ) , Var ( "q" )': 'P_var', 'if unify ( a , ( h , l ) ) :': 'P_rel',
 'yield ( ( rev , ( l , q ) ) , ( conc , ( q , ( h , NIL ) , b ) ) )': 'P_rel',
 'def revacc ( a , b ) :': 'P_rel', 'yield ( ( racc , ( a , NIL , b ) ) , )': 'P_rel',
 'def racc ( a , c , b ) :': 'P_rel', 'if unify ( ( a , c ) , ( NIL , b ) ) :': 'P_rel',
 'h , t = Var ( "h" ) , Var ( "t" )': 'P_var', 'if unify ( a , ( h , t ) ) :': 'P_rel',
 'yield ( ( racc , ( t , ( h , c ) , b ) ) , )': 'P_rel',
 # P14 core and stdlib
 'state = { "count" : 0 }': 'P_state',
 'P14:known = { }': 'P_bind',
 'failed = [ ]': 'P_fail',
 'def run ( message ) :': 'P_def',
 'if message == "inc" :': 'P_guard',
 'state [ "count" ] = state [ "count" ] + 1': 'P_case',
 'elif isinstance ( message , tuple ) and len ( message ) == 2 and message [ 0 ] == "read" :': 'P_guard',
 'r = message [ 1 ]': 'P_decomp',
 'if r not in known :': 'R_known',
 'known [ r ] = state [ "count" ]': 'P_bind',
 'elif known [ r ] != state [ "count" ] :': 'P_bind',
 'run|failed . append ( message )#1': 'P_fail',
 'run|failed . append ( message )#2': 'R_nocase',
 'run|else :': 'R_nocase',
 'run ( st . constants [ "MESSAGE" ] )': 'P_query',
 'for message in st . constants [ "MESSAGES" ] :': 'P_msgs',
 'run ( message )': 'P_msgs',
 'import queue': 'C_thread', 'import threading': 'C_thread',
 'END = None': 'P_nil',
 'inbox = queue . Queue ( )': 'C_thread',
 'processes = [ ]': 'H_regonly',
 'def counter ( ) :': 'P_proc', 'while True :': 'P_proc',
 'message = inbox . get ( )': 'C_thread',
 'if message is END :': 'P_guard',
 'processes . clear ( )': 'H_regonly',
 'inbox . task_done ( )': 'C_thread',
 'counter|return': 'P_proc',
 'counter|run ( message )': 'P_proc',
 'stdlib-concurrency:def send ( message ) :': 'C_thread',
 'inbox . put ( message )': 'C_thread', 'inbox . join ( )': 'C_thread',
 'process = threading . Thread ( target = counter , name = "counter" , daemon = True )': 'C_thread',
 'processes . append ( process )': 'H_regonly',
 'process . start ( )': 'C_thread',
 'stdlib-concurrency:send ( st . constants [ "MESSAGE" ] )': 'C_thread',
 'send ( message )': 'C_thread',
 'send ( END )': [(2, 'C_thread'), (1, 'P_nil'), (None, 'C_thread')],
 # P14 extended
 'q = Queue ( )': 'C_queue',
 'stream = Var ( "m" )': 'P_stream',
 'end = [ stream ]': 'R_end',
 'reads = { }': 'P_bind',
 'def run ( s , c ) :': 'P_def',
 't = deref ( s )': 'P_decomp',
 'run|if isinstance ( t , Var ) :': 'R_known',
 'run|return t': 'R_known',
 'if t == NIL :': 'P_guard',
 'run|return True': 'P_ret',
 'message , rest = t': 'P_decomp',
 'message = deref ( message )': 'P_decomp',
 'q . wait ( Run ( rest , c + 1 ) )': [(4, 'C_wait'), (8, 'P_case'), (None, 'C_wait')],
 'if isinstance ( message , tuple ) and len ( message ) == 2 and message [ 0 ] == "read" :': 'P_guard',
 'if not q . bind ( message [ 1 ] , c ) :': 'P_bind',
 'run|return False#1': 'P_ret',
 'run|return False#2': 'R_nocase',
 'q . wait ( Run ( rest , c ) )': [(4, 'C_wait'), (6, 'P_case'), (None, 'C_wait')],
 'class Run :': 'R_holder',
 'Run|def __init__ ( self , s , c ) :': 'R_holder',
 'self . s , self . c = s , c': 'R_holder',
 'Run|def __call__ ( self ) :': 'R_holder',
 'outcome = run ( self . s , self . c )': 'R_holder',
 'if outcome is False :': 'R_holder',
 'failed . append ( self )': 'P_fail',
 'elif isinstance ( outcome , Var ) :': 'R_known',
 'q . wait ( self , outcome )': 'C_wait',
 'def term ( message ) :': 'P_stream',
 'term|if isinstance ( message , tuple ) and len ( message ) == 2 and message [ 0 ] == "read" :': 'P_stream',
 'if message [ 1 ] not in reads :': 'P_stream',
 'reads [ message [ 1 ] ] = Var ( message [ 1 ] )': 'P_stream',
 'return ( "read" , reads [ message [ 1 ] ] )': 'P_stream',
 'return message': 'P_stream',
 'extended:def send ( message ) :': 'P_stream',
 'rest = Var ( "m" )': 'P_stream',
 'q . bind ( end [ 0 ] , ( term ( message ) , rest ) )': 'P_stream',
 'end [ 0 ] = rest': 'R_end',
 'q . wait ( Run ( stream , 0 ) )': [(4, 'C_wait'), (6, 'P_query'), (None, 'C_wait')],
 'extended:send ( st . constants [ "MESSAGE" ] )': 'P_query',
 'q . run ( )': 'C_qrun',
 'messages = NIL': 'P_stream',
 'for message in reversed ( st . constants [ "MESSAGES" ] ) :': 'P_stream',
 'messages = ( term ( message ) , messages )': 'P_stream',
 'q . bind ( stream , messages )': 'P_query',
}
ADAPTER_CTX = {'show', 'Shown', 'report', '__repr__'}

def load(t):
    rows = list(csv.reader(open(T + t + '.py.tokens.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))[1:]
    return [(int(i), int(l), tok) for i, l, tok in rows]

def lookup(cfg, prob, ctx, code, occ):
    last = ctx.split('.')[-1] if ctx else ''
    parts = ctx.split('.') if ctx else []
    if any(x in ADAPTER_CTX for x in parts):
        return 'H_adapter'
    if parts and parts[0] == 'unify':
        return 'S_unify'
    if parts and parts[0] in ('children', 'done'):
        return 'S_resol'
    if code.startswith('cp . answer ('):
        return 'H_answer'
    cands = []
    for pre in (cfg + ':', prob + ':', ''):
        for c in ([ctx, last] if ctx else []) + [None]:
            base = (c + '|' if c else '') + code
            cands += [pre + base + '#%d' % occ, pre + base]
    for c in cands:
        if c in SPEC:
            return SPEC[c]
    if any(p in ADAPTER_CTX for p in ctx.split('.')) and ctx:
        return 'H_adapter'
    if ctx.split('.')[0] in ('unify',):
        return 'S_unify'
    if ctx.split('.')[0] in ('children', 'done'):
        return 'S_resol'
    raise KeyError('%s %s ctx=%r: %r' % (cfg, prob, ctx, code))

def classify(text):
    cfg, name = text.split('/')
    prob = name[:3]
    rows = load(text)
    bylines = collections.OrderedDict()
    for i, l, tok in rows:
        if tok not in LAYOUT:
            bylines.setdefault(l, []).append((i, tok))
    cls = {}                        # token index -> key
    stack = []                      # (key, name) of open compound statements
    occ = collections.Counter()
    linespec = {}                   # physical line -> list of keys per non-layout token
    # first pass: per physical line, the keys of its non-layout tokens (needs ctx, so done in the walk)
    logical_first_key = None; logical_head = None; at_logical_start = True
    pending_header = None           # (key, name) of the last logical line
    done_lines = set()
    for i, l, tok in rows:
        if tok == '<INDENT>':
            stack.append(pending_header); cls[i] = pending_header[0]; continue
        if tok == '<DEDENT>':
            k, _ = stack.pop(); cls[i] = k; continue
        if tok == '<NEWLINE>':
            cls[i] = nl_key
            pending_header = (logical_first_key, logical_head)
            at_logical_start = True
            continue
        if l not in done_lines:
            done_lines.add(l)
            toks = bylines[l]
            code = ' '.join(t for _, t in toks)
            ctx = '.'.join(n for _, n in stack if n)
            occ[(ctx, code)] += 1
            spec = lookup(cfg, prob, ctx, code, occ[(ctx, code)])
            segs = [(None, spec)] if isinstance(spec, str) else spec
            keys = []
            for n, k in segs:
                take = len(toks) - len(keys) if n is None else n
                keys += [k] * take
            if len(keys) != len(toks):
                raise ValueError('segment count mismatch %s line %d: %d vs %d' % (text, l, len(keys), len(toks)))
            # nested harness reads: st.constants[...] / st.params[...] (rule 10; README 7.3; rule 20)
            tt = [t for _, t in toks]
            for j in range(len(tt) - 5):
                if tt[j] == 'st' and tt[j + 1] == '.' and tt[j + 2] in ('constants', 'params') and tt[j + 3] == '[' and tt[j + 5] == ']':
                    if K[keys[j]][0] == 'H':
                        continue
                    for m in range(j, j + 6):
                        keys[m] = 'H_read'
                    if j > 0 and tt[j - 1] == ',' and j + 6 < len(tt) and tt[j + 6] in (')', ',', ']'):
                        keys[j - 1] = 'H_read'
            for (ti, _), k in zip(toks, keys):
                cls[ti] = k
            if at_logical_start:
                logical_first_key = keys[0]
                logical_head = None
                if tt[0] in ('def', 'class'):
                    logical_head = tt[1]
                nl_key = keys[0]
                at_logical_start = False
        # non-layout token already classed with its line
    assert set(cls) == {i for i, _, _ in rows}, text
    # spans: merge consecutive tokens with the same key
    spans = []
    for i, _, _ in rows:
        k = cls[i]
        if spans and spans[-1][2] == k and spans[-1][1] == i - 1:
            spans[-1][1] = i
        else:
            spans.append([i, i, k])
    out = []
    for a, b, k in spans:
        c, construct, rule = K[k]
        out.append({'from': a, 'to': b, 'class': c, 'construct': construct, 'rule': rule, '_key': k})
    return out, len(rows)

if __name__ == '__main__':
    res = {}
    for t in TEXTS:
        spans, n = classify(t)
        # coverage check: every index exactly once
        cover = [0] * n
        for s in spans:
            for i in range(s['from'], s['to'] + 1):
                cover[i] += 1
        assert all(c == 1 for c in cover), t
        res[t] = spans
    json.dump(res, open(sys.argv[1] if len(sys.argv) > 1 else 'tokens_spans.json', 'w'), ensure_ascii=False, indent=0)
    for t in TEXTS:
        tot = collections.Counter()
        for s in res[t]:
            tot[s['class']] += s['to'] - s['from'] + 1
        print(t, sum(tot.values()), dict(sorted(tot.items())))
