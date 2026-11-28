#!/usr/bin/env python3
"""Classify only the supplied P13/P14 frozen tokens and records; run no Prolog."""
from pathlib import Path
import ast
import collections
import csv
import hashlib
import json
import re

SRC = Path('~/cp-roles/classifier-1D-B')
OUT = Path(__file__).resolve().parent
READ = set()
CONFIGS = ['constraints', 'coroutines', 'plain', 'session', 'tabling']

def read(p):
    p = Path(p)
    READ.add(str(p.relative_to(SRC)))
    return p.read_text()

def tokens(path):
    rows = list(csv.DictReader(read(SRC / 'results/swi-prolog/tokens' / (path + '.tokens.tsv')).splitlines(), delimiter='\t'))
    assert [int(x['index']) for x in rows] == list(range(len(rows)))
    return [x['token'] for x in rows]

inventory = list(csv.reader(read(SRC / 'results/swi-prolog/tokens/TEXTS-1D-P13-P14.tsv').splitlines(), delimiter='\t'))[1:]
classes = {}
programs = []
shared = {}

def classify_tokens(path):
    ts = tokens(path)
    spans = []
    def put(a, b, cls, construct, rule):
        if a <= b:
            spans.append(dict(**{'from': a, 'to': b, 'class': cls}, construct=construct, rule=rule))
    def tops(a, b, wanted):
        dep = 0
        found = []
        for i in range(a, b + 1):
            t = ts[i]
            if dep == 0 and t in wanted:
                found.append(i)
            if t in ('(', '['): dep += 1
            if t in (')', ']'): dep -= 1
        return found
    start = 0
    for end in [i for i, t in enumerate(ts) if t == '.']:
        name = ts[start]
        if name == ':-':
            if ts[start+1] == 'table':
                put(start, end, 'C', 'SLG tabling declaration', 'METRICS class C; rules 1, 12')
            else:
                assert ts[start+1] == 'dynamic'
                put(start, end, 'P', 'mutable counter or engine-handle database declaration', 'P14 permits a process holding its count; rules 1, 3; rule 11 is inapplicable: no undefined application')
        elif name in ('unknowns', 'query'):
            put(start, end, 'H', name + ' harness interface fact', 'harnesses/swi-prolog/README.md section 12')
        else:
            sep = tops(start, end-1, {':-'})
            if not sep:
                put(start, end, 'P', name + ' fact / definition case', 'METRICS rules 1, 3; P14 process transcription where applicable')
            else:
                cut = sep[0]
                hc = 'H' if name == 'stage' else 'P'
                put(start, cut, hc, name + (' harness stage head' if hc == 'H' else ' definition-case head and clause connective'), 'harnesses/swi-prolog/README.md section 12; METRICS rule 10' if hc == 'H' else 'METRICS rules 3, 10; P13 prescribed/P14 process transcription')
                commas = tops(cut+1, end-1, {','})
                starts = [cut+1] + commas
                ends = [i-1 for i in commas] + [end-1]
                for a, b in zip(starts, ends):
                    ga = a+1 if ts[a] == ',' else a
                    goal = ts[ga]
                    cls = 'H' if goal in ('h_count', 'h_param') else 'C' if goal.startswith('engine_') else 'P'
                    rule = 'harnesses/swi-prolog/README.md section 12; METRICS rules 10, 20' if cls == 'H' else 'METRICS class C (engine calls); rules 2, 10, 20' if cls == 'C' else 'METRICS rules 1, 3, 8, 10, 20'
                    if path.split('/')[-1] in ('P13e.pl', 'P13f.pl') and cls == 'P':
                        rule += '; rule 18 (native algorithm); rule 9 (list library calls)'
                    desc = 'harness ' + goal + ' call' if cls == 'H' else 'engine coordination: ' + goal if cls == 'C' else 'problem goal: ' + ' '.join(ts[ga:b+1])
                    if goal == 'engine_create':
                        # The computation inside the control wrapper has its own role.
                        k = ts.index('counter', ga, b+1)
                        close = k + 3
                        assert ts[k:close+1] == ['counter', '(', '0', ')']
                        put(a, k-1, 'C', desc + ' wrapper opening', rule)
                        put(k, close, 'P', 'counter process initially holding count 0', 'P14 process transcription; METRICS rules 3, 10')
                        put(close+1, b, 'C', desc + ' wrapper closing', rule)
                    else:
                        put(a, b, cls, desc, rule)
                put(end, end, hc, name + ' clause terminator', 'METRICS rule 10 (closing punctuation of enclosing clause)')
        start = end + 1
    assert start == len(ts)
    assert [i for s in spans for i in range(s['from'], s['to']+1)] == list(range(len(ts)))
    return spans

for row in inventory:
    path = row[0]
    aliases = row[1].split() if len(row) > 1 else []
    classes[path] = classify_tokens(path)
    shared[path] = aliases
    for name in [path] + aliases:
        programs.append(name)
        assert tokens(name) == tokens(path), (path, name)
        read(SRC / 'programs/swi-prolog' / name)

status = {}
for row in csv.DictReader(read(SRC / 'results/P13-STATUS.tsv').splitlines(), delimiter='\t'):
    if row['system'] == 'swi-prolog':
        key = (row['configuration'], row['instance'], row['program'], row['mode'])
        status[key] = row

records = []
log_counts = {}
for config in CONFIGS:
    for problem in ['P13', 'P14']:
        lp = SRC / f'results/swi-prolog/logs/1D-{config}-{problem}.tsv'
        log_counts[str(lp.relative_to(SRC))] = len(read(lp).splitlines())
        for dirname in ['raw', 'raw-rerun-m2']:
            for p in sorted((SRC / f'results/swi-prolog/{config}/{problem}/{dirname}').glob('*.json*')):
                assert p.suffix == '.json', 'Unexpected compressed record; add gzip reader'
                d = json.loads(read(p))
                records.append((str(p.relative_to(SRC)), d))
for filename in ['results/swi-prolog/batch-log.tsv', 'results/swi-prolog/rerun-m2-log.tsv']:
    p = SRC / filename
    if p.exists(): read(p)
assert sum(log_counts.values()) == len(records)

verified_answers = 0
def parse_bindings(text):
    # Parse only the output's integer/list bindings, never program source.
    ans = {}
    for m in re.finditer(r'\b(S|R|K|R1|R2|R3)\s*=\s*(\[[\d,\s]*\]|-?\d+)', text):
        ans[m[1]] = ast.literal_eval(m[2])
    return ans

def expected(run, stage):
    q = run['subproblem']
    if q.startswith('P13'):
        n = run['parameters']['n']
        s = list(range(1, n+1))
        return {'P13a': {'S': s}, 'P13b': {'S': s, 'K': n*(n+1)//2}, 'P13c': {'S': s, 'R': s[::-1]}, 'P13d': {'S': s, 'R': s[::-1]}, 'P13e': {'K': n*(n+1)//2}, 'P13f': {'R': s[::-1]}}[q]
    if q == 'P14b': return {'R1': 2, 'R2': 3}
    return {name: val for at, name, val in [(3, 'R1', 2), (5, 'R2', 3), (7, 'R3', 4)] if stage >= at}

def classify_stage(path, d, si):
    global verified_answers
    run = d['run']; st = d['stages'][si]; a = st['attempts'][-1]; co = a['computations'][0]
    stage = st['stage']; states = co['execution_state']['states'][:]
    answers = [x['verbatim'] for q in co['queries'] for x in q['answers']]
    b = a['observe']['bindings'] or {}
    exp = expected(run, stage)
    for ans in answers:
        assert parse_bindings(ans) == exp, (path, stage, ans[:100])
        remainder = re.sub(r'\b(S|R|K|R1|R2|R3)\s*=\s*(\[[\d,\s]*\]|-?\d+)', '', ans)
        assert not remainder.strip(' \t\r\n.,') or ans.strip() == 'true.', (path, 'unparsed answer content', remainder[:100])
        verified_answers += 1
    got = {k: ast.literal_eval(v) for k,v in b.items()}
    assert all(k in exp and exp[k] == v for k,v in got.items()), (path, stage)
    fault = bool(d.get('harness_faults')) or '.INVALID.' in path or bool(re.search('HARNESS FAULT', co['execution_state'].get('error_verbatim') or ''))
    reached = not any('not reach' in str(x).lower() or 'never reach' in str(x).lower() for x in [a.get('notes', []), st.get('notes', []), co['steps'].get('restart_cost_source', '')])
    engine = '-engine.pl' in run['program']['path']
    rep = None
    if not reached:
        semantic = 'none reported'
        equiv = None
        reason = 'AMENDMENTS 3.2: replay did not reach this stage; see observations for earlier stop.'
    elif answers:
        semantic = 'complete'; rep = 'explicit'
        equiv = 'Equivalent: every reported binding was checked against the unique valid outcome for this stage by classify.py; stages before READ have the unique empty binding.'
        reason = 'SPECIFICATION Outcomes 1-3; P13 query table / P14 stage table'
    elif got:
        # A readable binding is a report even without an enumerated answer.
        rep = 'solved form'
        if got == exp:
            semantic = 'complete'; equiv = 'Equivalent: observed bindings equal the unique valid outcome.'
        else:
            semantic = 'unsound'
            equiv = 'Not equivalent as a report over all query unknowns: S is the complete range, but R remains a free Prolog variable. For example R=[] is allowed by this exposed solved form and is invalid for n>0. The active reverse call is not a projected residual read by observe(); no residual is invented from the stack.'
        reason = 'SPECIFICATION Outcomes 1 (held bindings count as reported), 2; P13c unique (S,R) outcome; see notes on partial bindings at timeout'
    elif all(q['ended_by'] == 'exhausted' for q in co['queries']):
        semantic = 'unsound'; rep = 'explicit'
        equiv = 'Not equivalent: exhausted with no answers reports the empty solution set; this instance has one valid outcome. Instrumentation disagreement with behaviour.'
        reason = 'SPECIFICATION Outcomes 1 (false no-solutions claim); PROTOCOL Modes of running'
    else:
        semantic = 'none reported'; equiv = None
        reason = 'SPECIFICATION Outcomes 1: neither an answer nor an observed binding/residual; execution stop classified separately'
    if engine and reached:
        states = ['suspended']
    observations = {
        'verbatim_source': path + f'#/stages/{si}/attempts/{len(st["attempts"])-1}',
        'answers': [{'verbatim': x} if len(x)<200 else {'verbatim_at': f'computations/0/queries/0/answers/{i}/verbatim', 'sha256': hashlib.sha256(x.encode()).hexdigest(), 'characters':len(x)} for i,x in enumerate(answers)],
        'observe': a['observe']['raw'] if len(a['observe']['raw'])<200 else {'verbatim_at':'observe/raw', 'sha256':hashlib.sha256(a['observe']['raw'].encode()).hexdigest(), 'characters':len(a['observe']['raw'])},
        'observed_unknowns': {k: v if len(v)<200 else f'finite list, length {len(got[k])}, verified element-by-element; exact text in observe/bindings/{k}' for k,v in b.items()},
        'unknowns_representation': 'Native Prolog variables; unspecified future READ variables are free and have no attributes.' if run['problem']=='P14' else ('R is a free, unattributed Prolog variable; S is ground.' if got and not answers else 'Completed outputs are ground finite Prolog lists / integers; no unknown output is exposed.' if answers else 'No unknown representation was captured.'),
        'alternatives': co['alternatives'],
        'suspended': co['suspended'],
        'conclusions_withdrawn': [],
        'manual_actions': a['manual_actions'],
        'posed': a['posed'],
        'execution_basis': co['execution_state']['basis'],
        'harness_execution_state': co['execution_state']['states'],
        'error_verbatim': co['execution_state']['error_verbatim'],
        'exit': a['exit'],
        'safety_limit': a['safety_limit'],
        'measurement_availability': 'null means unavailable; missing step/suspension readings and synthetic zero measurements with harness faults are not zero measurements.',
        'attempt_notes': a.get('notes', []),
        'answer_completeness': {'valid_obtained':len(answers), 'valid_expected':1, 'invalid_obtained':0, 'observed_complete_binding': bool(got == exp and (got or answers))},
    }
    observations['answer_completeness']['non_equivalent_observed_forms'] = 1 if semantic=='unsound' and got and not answers else 0
    if run['problem']=='P13':
        observations['input_and_algorithm'] = {'sequence':'Prolog head-tail list; constant-time decomposition', 'n': run['parameters']['n'], 'algorithm': {'P13a':'prescribed ascending recursive range', 'P13b':'prescribed range then tail-first recursive sum', 'P13c':'prescribed range then quadratic rev by conc', 'P13d':'prescribed range then linear revacc/racc', 'P13e':'native numlist/3 builds full list; sum_list/2 linear accumulation', 'P13f':'native numlist/3 builds full list; reverse/2 linear accumulator'}[run['subproblem']]}
    else:
        observations['counter'] = ('One program-owned engine holds the count in counter(C), yielding one reply per message; handle in counter_engine/1. It persists between stages. At every boundary one engine continuation is suspended at engine_yield/1, ready to resume and fetch the next message. The harness counts attributes of output variables only and misses this engine; program inspection and correct successive replies establish one waiting counter process.' if engine else 'run/2 threads its count through a finite message list in one stage.' if run['subproblem']=='P14b' else 'The dynamic count/1 fact holds the count; INC replaces it, READ binds its output. Each message handler finishes. '+('The session process and count fact persist between stages; the program has no suspended counter goal.' if run['configuration']=='session' else 'Fresh process at each later stage: all earlier messages replay in order, recomputing the count.'))
        observations['r1_before_later_messages'] = bool(stage>=3 and run['subproblem']!='P14b')
    if engine:
        observations['program_waiting_work'] = {'unit':'counter engine continuations', 'at_boundary':1, 'basis':'counter/1 yields, keeps C1, then recurs; subsequent stages resume the same handle', 'harness_coverage':'not included in term_attvars/2; infer from program, not a raw measurement'}
    if fault:
        observations['fault_interpretation'] = 'Harness says no end event, process killed by SIGKILL; cause is unavailable. The error class is the recorded harness/observation failure, not an established Prolog resource exception.' if 'HARNESS FAULT' in (co['execution_state']['error_verbatim'] or '') else 'Invalid or explicitly faulted record; classify its available stage evidence.'
    entry = dict(configuration=run['configuration'], instance=run['instance'], program=Path(run['program']['path']).name, record=path, stage=stage, reached=reached, semantic=semantic, representation=rep, simplification=None, identical_to_posed=None, residual_size=None, execution_state=states, residual_equivalence=equiv, observations=observations, rule=reason)
    if fault: entry['harness_fault'] = True
    if run['problem']=='P13':
        sr = status[(run['configuration'],run['instance'],run['program']['path'],run['mode'])]
        assert Path(path).name in sr['records']
        if sr['status']=='executed outside protocol': entry['outside_protocol']=True
    return entry

all_entries = {}
for p,d in records:
    all_entries[p] = [classify_stage(p,d,i) for i in range(len(d['stages']))]
behaviour = {}
outcomes = []
for p,d in records:
    r = d['run']
    if r['mode']=='behaviour':
        k = (r['configuration'],r['instance'],r['program']['path'])
        assert k not in behaviour
        behaviour[k] = (p,all_entries[p])
        outcomes.extend(all_entries[p])

axes = ['reached','semantic','representation','simplification','identical_to_posed','residual_size','execution_state','residual_equivalence']
differences = []
comparisons = 0
for p,d in records:
    r = d['run']
    if r['mode']=='behaviour': continue
    bp, be = behaviour[(r['configuration'],r['instance'],r['program']['path'])]
    for a,b in zip(be,all_entries[p]):
        comparisons += 1
        # Equivalence prose differs by report source, not by classification.
        if any(a[k]!=b[k] for k in axes[:-1]):
            diff = dict(configuration=r['configuration'],instance=r['instance'],program=Path(r['program']['path']).name,mode=r['mode'],record=p,stage=b['stage'],behaviour={k:a[k] for k in axes},this_mode={k:b[k] for k in axes},note='Instrumentation disagreement: classify the original mode record independently; behaviour remains the result of record.',observations=b['observations'],behaviour_record=bp)
            for flag in ['harness_fault','outside_protocol']:
                if flag in b: diff[flag]=b[flag]
            differences.append(diff)

expressibility=[]
for c in CONFIGS:
    for q in ['P13a','P13b','P13c','P13d','P13e','P13f','P14a','P14b','P14c']:
        direction = {'P13a':'(known m,n) -> sequence s','P13b':'range then known sequence -> sum k','P13c':'known sequence -> reversed sequence','P13d':'known sequence -> reversed sequence','P13e':'native known n -> sum of built sequence','P13f':'native known n -> reversed built sequence'}.get(q)
        reason = 'The prescribed cases and conjunct order transcribe directly using head-tail lists; arithmetic evaluation is in the direction these queries use (METRICS 3, 8). Tabling is operational C where declared. Runtime limits do not change expressibility.' if q in ['P13a','P13b','P13c','P13d'] else 'P13 permits a native algorithm; numlist/3 builds the full list before sum_list/2 or reverse/2. METRICS 9, 18: P, no R. List library is external.' if q.startswith('P13') else 'P14 explicitly permits a counter process holding its count. Dynamic count/1 and replacing it implement that permitted definition. Reposing in non-session configurations changes execution/restart cost, not the expressed counter meaning; no S or R is needed.' if q in ['P14a','P14c'] else 'All three run/2 cases transcribe in order, with C+1 evaluated in the forward direction used. No R or S is needed (METRICS 3, 8).'
        if c=='session' and q in ['P14a','P14c']:reason += ' The named engine variant also expresses the allowed process; engine calls are C, the count transitions P, with no R or program S.'
        expressibility.append(dict(configuration=c,subproblem=q,direction=direction,expressibility='expressible',reason=reason))

support=[]
for p in sorted(programs):
    c,f = p.split('/')
    support.append(dict(configuration=c,program=f,mechanism='wait for an undefined procedure' if c=='session' else None,listed_at_phase_4=c=='session',tokens=None if c=='session' else 0,program_S_tokens=0,source='harnesses/swi-prolog/S/session-wait.pl' if c=='session' else None,invoked=False,note='Preloaded configuration mechanism, never exercised by these defined procedures. Published phase-4 size is 158 tokens; no frozen token file is supplied for this source, so its independent token count is unavailable and is not added to the program-text totals.' if c=='session' else 'No supporting mechanism used or supplied.'))

result=dict(tokens=classes,outcomes=outcomes,mode_differences=differences,expressibility=expressibility,late_definition=[],s_mechanisms=support)
(OUT/'swi-prolog.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
totals=collections.Counter()
for ss in classes.values():
    for s in ss:totals[s['class']] += s['to']-s['from']+1
summary=dict(texts=len(classes),program_paths=len(programs),tokens={k:totals[k] for k in ['P','C','R','S','H']},records=len(records),behaviour_records=len(behaviour),behaviour_stages=len(outcomes),measurement_stage_comparisons=comparisons,mode_differences=len(differences),verified_answers=verified_answers,semantic=dict(collections.Counter(x['semantic'] for x in outcomes)),execution=dict(collections.Counter(', '.join(x['execution_state']) for x in outcomes)),outside_protocol_behaviour=sum(x.get('outside_protocol',False) for x in outcomes),faulted_behaviour=sum(x.get('harness_fault',False) for x in outcomes),shared_texts=shared,read_files=sorted(READ))
(OUT/'checks.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k not in ['read_files','shared_texts']},indent=2))
