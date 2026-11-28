"""Independent classifier B: reads only explicitly permitted public inputs.

Uses the frozen token rows, never tokenizes program text or executes ALGOL.
All paths written by this script are within this directory.
"""
from pathlib import Path
import csv
import collections
import gzip
import hashlib
import itertools
import json
import re

ROOT = Path('~/cp-roles/classifier-1D-B')
OUT = Path(__file__).resolve().parent
READS = set()

def read(path):
    path = ROOT / path
    READS.add(str(path.relative_to(ROOT)))
    return path.read_text()

def frozen(name):
    rows = list(csv.DictReader(read('results/algol-60/tokens/' + name + '.tokens.tsv').splitlines(), delimiter='\t'))
    assert [int(r['index']) for r in rows] == list(range(len(rows)))
    return rows

def token_classes(name):
    rows = frozen(name)
    t = [r['token'] for r in rows]
    annotations = [None] * len(rows)
    def put(a, b, cls, construct, rule):
        for i in range(a, b + 1):
            annotations[i] = (cls, construct, rule)
    def lines(a, b, cls, construct, rule):
        ids = [i for i,r in enumerate(rows) if a <= int(r['line']) <= b]
        assert ids, (name, a, b)
        put(ids[0], ids[-1], cls, construct, rule)
    p = name.split('/')[1].split('.')[0]
    # Each source-line region is identified in the frozen rows, whose token
    # indices, spellings and line numbers are the sole lexical authority.
    lines(1, int(rows[-1]['line']), 'P', 'program block enclosing the problem computation', '1, 10')
    lines(8, 8, 'P', 'declaration of the problem values and sequence encoding', '3, 15; systems/algol-60 Values')
    if p.startswith('P13'):
        lines(10, 12, 'H', 'fixed instance-line and pose-message input adapter', '13; harness README 2.7(1)')
        if p in ['P13a','P13b']:
            lines(14,14,'P','stage information: first value of range','3; harness README 2.7')
            lines(15,15,'P','size of the array encoding of the range','15')
            lines(17,17,'P','declaration of encoded sequence values and cell cursor','15')
            lines(18,18,'P','parallel head and tail arrays','15')
            lines(20,23,'P','cons: construct one cell of the sequence encoding','15')
            lines(25,36,'P','range: forward transcription of its two ordered cases','2, 3, 8, 10, 15')
            if p == 'P13a':
                num,printer,init,query,output,last=(38,53),(55,69),71,(74,74),(76,82),84
            else:
                lines(38,49,'P','sum: forward transcription, recursive sum then head addition','2, 3, 8, 10, 15')
                num,printer,init,query,output,last=(51,66),(68,82),84,(87,88),(90,99),101
        elif p in ['P13c','P13d']:
            lines(14,14,'P','stage information: first value of range','3; harness README 2.7')
            lines(15,16,'P','length and capacity of the sequence cell encoding','15')
            lines(18,18,'P','declaration of encoded sequences and cell cursor','15')
            lines(19,19,'P','parallel head and tail arrays','15')
            lines(21,24,'P','cons: construct one cell of the sequence encoding','15')
            lines(26,37,'P','range: forward transcription of its two ordered cases','2, 3, 8, 10, 15')
            if p == 'P13c':
                lines(39,50,'P','conc: forward transcription of its two ordered cases','2, 3, 10, 15')
                lines(52,63,'P','rev: reverse the tail, then concatenate the singleton head','2, 3, 10, 15')
                num,printer,init,query,output,last=(65,80),(82,96),98,(101,102),(104,114),116
            else:
                lines(39,48,'P','racc: transcription of the accumulator cases prescribed by P13','2, 3, 10, 15')
                lines(50,56,'P','revacc: prescribed call of racc with the empty sequence','3, 10, 15; 4 (definition move, no added tokens)')
                num,printer,init,query,output,last=(58,73),(75,89),91,(94,95),(97,106),108
        else:
            lines(13,13,'P','capacity of the native array representation','15, 18')
            lines(15,15,'P','native result declaration','18')
            lines(16,16,'P','native sequence array declaration','15, 18')
            if p == 'P13e':
                num,printer,init,query,output,last=(18,33),None,35,(38,44),(46,53),55
                lines(38,39,'P','native build: hold the array of 1 through n','10, 15, 18')
                lines(42,44,'P','native sum: initialize total and add the held array elements','8, 10, 18')
            else:
                num,printer,init,query,output,last=(18,33),(35,49),51,(54,59),(61,67),69
                lines(54,55,'P','native build: hold the array of 1 through n','10, 15, 18')
                lines(58,59,'P','native reverse: copy s[n+1-i] to r[i]','10, 15, 18')
        lines(*num,'H','num: decimal output adapter for an already computed integer','13')
        if printer:
            lines(*printer,'H','sequence output adapter walking already computed cells or vector','13')
        if p in ['P13e','P13f']:
            lines(init,init,'H','initialize native-operation observation counters','13; harness README 2.7(4)')
        else:
            lines(init,init,'P','initialize sequence allocation cursor','15')
            lines(*query,'P','query: execute the prescribed relations in presentation order','3, 8, 15')
        lines(*output,'H','stage answer and observation output adapter','13; harness README 2.7(3)')
    elif p == 'P14a':
        lines(9,9,'P','failed: remember that no run case accepts an invalid message','2, 3')
        lines(10,10,'P','array encoding of READ results','15')
        lines(12,27,'H','num: decimal output adapter for an already computed integer','13')
        lines(29,52,'P','receive: counter process, INC and READ head cases and persistent failure','2, 3, 8, 10, 15; P14 process transcription')
        lines(55,56,'H','fixed instance-line input adapter','13; harness README 2.7(1)')
        lines(57,58,'P','initialize the counter process count, results and failure state','3, 15; P14 process transcription')
        lines(60,61,'H','fixed incremental pose-message loop header and block entry','10, 13; harness README 2.7(2)')
        lines(63,63,'H','fixed pose-message input adapter','13; harness README 2.7(1)')
        lines(65,65,'P','stage information: next counter message','3; harness README 2.7')
        lines(66,66,'P','query: deliver the next message to the counter process','3; P14 process transcription')
        lines(69,96,'H','stage answer and observation output adapter','13; harness README 2.7(3)')
        lines(97,97,'H','close fixed incremental pose-message loop body','10, 13; harness README 2.7(2)')
    elif p == 'P14b':
        lines(10,12,'H','fixed instance-line and pose-message input adapter','13; harness README 2.7(1)')
        lines(14,14,'P','stage information: message-sequence length','3, 15')
        lines(16,16,'P','declaration of encoded sequence and READ-result count','15')
        lines(17,17,'P','truth value of run','3')
        lines(18,18,'P','parallel head and tail arrays and READ results','15')
        lines(20,23,'P','cons: construct one cell of the sequence encoding','15')
        lines(25,38,'P','readseq: read and encode the posed sequence in its given order','3, 15')
        lines(40,63,'P','run: ordered empty, INC and READ cases; READ binds before recursion','2, 3, 8, 10, 15')
        lines(65,80,'H','num: decimal output adapter for an already computed integer','13')
        lines(82,82,'P','initialize cell cursor and READ-result count','15')
        lines(83,83,'P','stage information: read and encode the message sequence','3, 15')
        lines(86,86,'P','query: run the sequence with initial count zero','3')
        lines(89,118,'H','stage answer and observation output adapter','13; harness README 2.7(3)')
    else:
        raise AssertionError(p)

    # Split mixed declarations by declared variable, retaining frozen commas.
    counters={'range1','range2','sum1','sum2','rev1','rev2','conc1','conc2','revacc1','racc1','racc2','run1','run2','run3','built','added','moved'}
    harness_vars={'cap','m','code','k'}
    if p not in ['P13e','P13f']:
        harness_vars.add('i')
    if p.startswith('P14'):
        harness_vars.add('n')
    decl_lines={8}
    decl_lines.add(17 if p in ['P13a','P13b'] else 18 if p in ['P13c','P13d'] else 15 if p in ['P13e','P13f'] else 16 if p=='P14b' else 8)
    for ln in sorted(decl_lines):
        ids=[i for i,r in enumerate(rows) if int(r['line'])==ln]
        assert t[ids[0]].lower()=='integer'
        groups=[]
        start=ids[0]
        for i in ids:
            if t[i]==',':
                groups.append((start,i-1));start=i
        groups.append((start,ids[-1]-1)) # separator handled below
        for a,b in groups:
            v=next(t[i] for i in range(a,b+1) if t[i] not in [',','integer'])
            if v in counters:
                put(a,b,'H','declaration of observation counter '+v,'10, 13, 20; harness README 2.7(4)')
            elif ln==8 and v in harness_vars:
                put(a,b,'H','declaration of fixed harness input variable '+v,'10, 13, 20; harness README 2.7(5)')
            else:
                put(a,b,'P','declaration of problem value or encoding component '+v,'3, 10, 15, 20')

    # Instrumentation assignments and extra targets of shared initialization.
    # P targets and the shared zero remain part of the encoding initialization.
    for i,v in enumerate(t):
        if v not in counters or i+1==len(t) or t[i+1]!=':=':
            continue
        j=i+2
        if j+1<len(t) and t[j+1]==':=':
            put(i,i+1,'H','initialize observation counter '+v+' (target in shared assignment)','10, 13; harness README 2.7(4)')
        elif t[j]=='0' and p not in ['P13e','P13f']:
            put(i,i+1,'H','initialize observation counter '+v+' (target in shared assignment)','10, 13; harness README 2.7(4)')
        else:
            while j<len(t) and t[j] not in [';','end','else']:
                j+=1
            put(i,j-1,'H','observation counter '+v+': count operations only','13; harness README 2.7(4)')
    # Rule 20: a separator belongs to the following construct. No source
    # tokenizer or program execution is involved in this index operation.
    for i in range(len(t)-2,-1,-1):
        if t[i] in [';',',']:
            annotations[i]=annotations[i+1]
    spans=[]
    for _,group in itertools.groupby(enumerate(annotations),key=lambda z:z[1]):
        group=list(group);a=group[0][0];b=group[-1][0]
        cls,desc,rule=group[0][1]
        spans.append({'from':a,'to':b,'class':cls,'construct':desc,'rule':rule})
    assert sum(x['to']-x['from']+1 for x in spans)==len(rows)
    return spans

def token_output():
    texts=list(csv.DictReader(read('results/algol-60/tokens/TEXTS-1D-P13-P14.tsv').splitlines(),delimiter='\t'))
    tokens={}
    for x in texts:
        name=x['text']
        tokens[name]=token_classes(name)
        source=read('programs/algol-60/'+name)
        for other in x['also the text of'].split():
            assert read('programs/algol-60/'+other)==source,(name,other)
            a=[r['token'] for r in frozen(name)]
            b=[r['token'] for r in frozen(other)]
            assert a==b,(name,other)
    return tokens

def load_record(path):
    READS.add(str(path.relative_to(ROOT)))
    if path.suffix == '.gz':
        with gzip.open(path, 'rt') as f:
            return json.load(f)
    return json.loads(path.read_text())

def stage_constants(run):
    path=run['constants'].get('input_path')
    if path is None:
        return {}
    source=read(path)
    assert hashlib.sha256(source.encode()).hexdigest()==run['constants']['input_sha256']
    result=collections.defaultdict(list)
    for line in source.splitlines():
        if not line.strip():continue
        k,values=line.split(':',1)
        result[int(k)].extend(map(int,values.split()))
    return dict(result)

def expected(run, constants, stage):
    sub=run['subproblem']
    assert run['constants']['variant'] is None, 'Only the primary instances occur in this batch'
    if sub in ['P13a','P13b','P13c','P13d']:
        assert constants=={1:[1]}, 'Compare primaries against the problem constants'
    elif sub in ['P13e','P13f']:
        assert not constants
    elif sub=='P14a':
        assert constants=={1:[1],2:[1],3:[2],4:[1],5:[2]}
    elif sub=='P14c':
        assert constants=={1:[1],2:[1],3:[2],4:[1],5:[2],6:[1],7:[2]}
    elif sub=='P14b':
        assert constants=={1:[5,1,1,2,1,2]}
    if sub.startswith('P13'):
        n=run['parameters']['n']
        lo=constants.get(1,[1])[0]
        s=list(range(lo,n+1))
        if sub=='P13a':return {'s':s}
        if sub=='P13b':return {'k':sum(s),'s':s}
        if sub in ['P13c','P13d']:return {'s':s,'r':s[::-1]}
        if sub=='P13e':return {'k':n*(n+1)//2}
        if sub=='P13f':return {'r':list(range(n,0,-1))}
    count=0
    values={}
    msgs=[]
    if sub=='P14b':
        length,*msgs=constants[1]
        assert len(msgs)==length
    else:
        for k in range(1,stage+1):
            assert len(constants[k])==1
            msgs.extend(constants[k])
    for msg in msgs:
        if msg==1:count+=1
        elif msg==2:values['r'+str(len(values)+1)]=count
        else:raise AssertionError('Unexpected primary message')
    return values

def parse_answer(text):
    if text.strip()=='no unknowns':return {}
    found={}
    expression=r'([a-z][a-z0-9]*)\s*=\s*(\([^)]*\)|[+-]?\d+)'
    cursor=0
    for m in re.finditer(expression,text):
        assert not text[cursor:m.start()].strip(' \n\r\t,'),repr(text[cursor:m.start()])
        key,value=m.groups()
        assert key not in found
        if value.startswith('('):
            contents=value[1:-1].strip()
            # A trailing comma is the printer's permitted line-break syntax.
            found[key]=[int(x.strip()) for x in contents.split(',') if x.strip()]
        else:found[key]=int(value)
        cursor=m.end()
    assert found and not text[cursor:].strip(' \n\r\t,'),repr(text[-100:])
    return found

def value_summary(value):
    if not isinstance(value,list):return value
    if not value:return {'length':0,'values':[]}
    if len(value)>1 and all(value[i+1]-value[i]==value[1]-value[0] for i in range(len(value)-1)):
        return {'length':len(value),'first':value[0],'last':value[-1],'step':value[1]-value[0]}
    return {'length':len(value),'values':value}

def classify_stage(path, record, s, a, constants, outside):
    run=record['run'];co=a['computations'][0]
    assert len(a['computations'])==1
    answers=[v['verbatim'] for q in co['queries'] for v in q['answers']]
    want=expected(run,constants,s['stage'])
    # No replay stops or compilation-before-pose faults occur in this batch.
    # These checks keep that a conclusion from the records, not a default
    # reinterpretation of the fields of an unreached stage.
    replay_notes=' '.join(a.get('notes',[])).lower()
    reached=not ('replay' in replay_notes and ('did not reach' in replay_notes or 'stopped during replay' in replay_notes))
    state=list(co['execution_state']['states'])
    residual=None
    if not reached:
        semantic='none reported';representation=None
    elif answers:
        parsed=[parse_answer(text) for text in answers]
        if all(value==want for value in parsed):semantic='complete'
        else:semantic='unsound'
        representation='explicit'
    else:
        parsed=[];semantic='none reported';representation=None
    assert not answers or semantic=='complete',(path,answers[0][:100])
    stream=run['subproblem'] in ['P14a','P14c']
    if stream and reached and answers:
        # Independent judgement of the input continuation, not a new tag
        # inferred by the harness. P14 explicitly permits a counter process.
        assert state==['finished']
        state=['suspended']
    obs={
        'valid_outcomes':{k:value_summary(v) for k,v in want.items()},
        'answer_completeness':{'valid_answers':len(answers),'expected_answers':1,'invalid_answers':0},
        'answer_check':('Every reported scalar and every sequence element was compared with the valid tuple by classify.py; the unique tuple matches exactly.' if answers else 'No complete tagged answer and no observe binding were reported. Empty output is not a report of no solutions.'),
        'answers_verbatim':[
            {'text':text if len(text)<=160 else None,
             'record_location':f"stages[{s['stage']-1}].attempts[{a['attempt']-1}].computations[0].queries[0].answers[{i}].verbatim",
             'characters':len(text),'sha256_utf8':hashlib.sha256(text.encode()).hexdigest()}
            for i,text in enumerate(answers)],
        'unknowns':('All unknowns introduced so far have explicit values. Future READ results have no free logical-variable representation; they receive an array slot on arrival.' if stream else 'The answer is ground; no symbolic unknowns remain.' if answers else 'No unknown values can be read at the stop: the ALGOL process has ended and observe.raw is empty.'),
        'alternatives':{'description':'No search or alternative-holding structure is present in this deterministic program.','raw':co['alternatives']},
        'suspended_work':{
            'description':'One retained counter-process continuation awaiting the next input message; this is an input wait, not a logical constraint queue.' if stream and answers else 'No retained waiting computation after the query.' if answers else 'No retained process after the stop; unavailable internal state was not reconstructed.',
            'derived_count':1 if stream and answers else 0 if answers else None,
            'raw':co['suspended']},
        'conclusions_withdrawn':[],
        'manual_actions':record['manual_actions']+a.get('manual_actions',[]),
        'posed':a['posed'],
        'observe_raw':a['observe']['raw'],
        'bindings':a['observe']['bindings'],
        'metrics':{'steps':co['steps'],'problem_operations':co['problem_operations'],
                   'store':a['store'],'cpu_time_s':a['cpu_time_s'],'max_rss_kb':a['max_rss_kb'],
                   'wall_time_s':a['wall_time_s']},
        'measurement_reading':'A null or absent measurement is unavailable, never zero (AMENDMENTS 3.1); derived continuation counts are labelled separately from raw measurements.'
    }
    if stream:
        obs['counter_state']=int(re.search(r'count\s+([+-]?\d+)',a['observe']['raw']).group(1))
        obs['coordination']='Messages arrive one at a time, and the stage answers before its next input read. Count and previous READ results remain in program variables.'
        if run['configuration']=='x1sim':
            obs['process_continuity']='One live simulator process receives the stages; after the last stage the harness closes input. The classification is at the boundary before that close.'
        else:
            obs['process_continuity']='The program is incremental. The harness recreates prefixes in fresh deterministic interpreter processes to enforce per-stage budgets (A2); this is not genuine OS-process continuity. Prior messages are recomputed, byte-checked, and not charged as restart cost.'
        obs['harness_execution_disagreement']='The mechanical harness says finished because no [suspended] tag was emitted. The source message loop and observe text show one input-wait continuation with retained count. SPECIFICATION Outcomes 3 and P14 Observations support suspended at the logical stage boundary.'
    elif run['subproblem']=='P14b':
        obs['coordination']='The whole finite sequence is consumed by recursive run; no message wait remains. Count is passed as an argument. r1=2 and r2=3 are both reported in the one stage.'
    else:
        sub=run['subproblem']
        obs['encoding']='Prescribed tasks use parallel hd/tl arrays and an integer cell index (0 is empty); tail access is one subscript, constant time.' if sub in ['P13a','P13b','P13c','P13d'] else 'Native task holds the built sequence in array s until reporting.'
        if sub=='P13e':obs['native_algorithm']='Build s[i]=i, then initialize total=0 and sum s in a second loop; n elements held until the answer.'
        if sub=='P13f':obs['native_algorithm']='Build s[i]=i, then copy r[i]=s[n+1-i] in a second loop; 2n elements held until the answer.'
        if answers:
            n=run['parameters']['n'];lo=constants.get(1,[1])[0];length=max(0,n-lo+1)
            obs['held_after_answer']=({
                'P13a':f'{length} allocated sequence cells, retained until block exit.',
                'P13b':f'{length} allocated sequence cells, retained until block exit.',
                'P13c':f'{2*length+length*(length-1)//2} allocated cells, including intermediate concatenation lists; no reclamation before block exit.',
                'P13d':f'{2*length} allocated cells for s and r, retained until block exit.',
                'P13e':f'{n} elements in s, retained until block exit.',
                'P13f':f'{2*n} elements in s and r, retained until block exit.'
            }[sub])
    if not answers:
        obs['stop']=co['execution_state']['error_verbatim'] or co['execution_state']['basis']
        obs['reached_basis']='Stage 1 was posed and its input read before the failing query, size computation, allocation or output operation. Nested-block allocation after the stage read is part of this reached stage, not a failure before posing.'
        if a['stdout']:
            obs['incomplete_output']={'characters':len(a['stdout']),'sha256_utf8':hashlib.sha256(a['stdout'].encode()).hexdigest(),'prefix':a['stdout'][:100],'suffix':a['stdout'][-160:],
                                      'reading':'An unterminated [answer] fragment is not a complete tuple or a residual held for later stages; it is retained here as an output observation.'}
    return {
        'configuration':run['configuration'],'instance':run['instance'],
        'program':Path(run['program']['path']).name,'record':str(path.relative_to(ROOT)),
        'stage':s['stage'],'attempt':a['attempt'],'reached':reached,
        'semantic':semantic,'representation':representation,
        'simplification':None,'identical_to_posed':None,'residual_size':None,
        'execution_state':state,'residual_equivalence':residual,
        'observations':obs,
        'raw_harness_execution_state':co['execution_state'],
        'harness_fault':'.INVALID.' in path.name or bool(record['harness_faults']),
        'outside_protocol':outside,
        'rule':'SPECIFICATION Outcomes 1-3 and Observations; AMENDMENTS 3.1-3.2; '+('P14 process transcription and open-stream observations; harness A2/A15.' if stream else 'P13 valid outcomes and Budget.' if run['problem']=='P13' else 'P14b valid outcomes.')
    }

def records_output():
    status={}
    for r in csv.DictReader(read('results/P13-STATUS.tsv').splitlines(),delimiter='\t'):
        if r['system']=='algol-60':
            status[(r['configuration'],r['instance'],Path(r['program']).name,r['mode'])]=r
    records=[]
    log_jobs=collections.Counter()
    for config in ['report','x1','x1sim']:
        for prob in ['P13','P14']:
            log=f'results/algol-60/logs/1D-{config}-{prob}.tsv'
            for line in read(log).splitlines():
                words=line.split('\t')
                assert len(words)==7
                _,c,inst,prog,mode,exit_,wall=words
                assert c==config and inst.startswith(prob)
                log_jobs[(c,inst,prog,mode)]+=1
            for dirname in ['raw','raw-rerun-m2']:
                directory=ROOT/f'results/algol-60/{config}/{prob}/{dirname}'
                for path in sorted(directory.glob('*.json*')):
                    d=load_record(path);run=d['run']
                    assert run['configuration']==config and run['problem']==prob
                    assert hashlib.sha256(read(run['program']['path']).encode()).hexdigest()==run['program']['sha256']
                    const=stage_constants(run)
                    key=(config,run['instance'],Path(run['program']['path']).name,run['mode'])
                    sr=status.get(key)
                    if prob=='P13':
                        assert sr and path.name in sr['records'].split(),key
                    outside=bool(sr and sr['status']=='executed outside protocol')
                    entries=[classify_stage(path,d,s,a,const,outside) for s in d['stages'] for a in s['attempts']]
                    records.append((path,d,entries))
    assert len(records)==sum(log_jobs.values())
    for key,num in log_jobs.items():
        assert num==sum(1 for _,d,_ in records if (d['run']['configuration'],d['run']['instance'],Path(d['run']['program']['path']).name,d['run']['mode'])==key)
    behaviour={}
    outcomes=[]
    for path,d,entries in records:
        run=d['run']
        if run['mode']=='behaviour':
            outcomes.extend(entries)
            behaviour[(run['configuration'],run['instance'],Path(run['program']['path']).name)]=(path,d,entries)
    differences=[]
    comparisons=0
    axes=['reached','semantic','representation','simplification','identical_to_posed','residual_size','execution_state','residual_equivalence']
    for path,d,entries in records:
        run=d['run']
        if run['mode']=='behaviour':continue
        bp,bd,be=behaviour[(run['configuration'],run['instance'],Path(run['program']['path']).name)]
        assert len(be)==len(entries)
        for b,e in zip(be,entries):
            assert (b['stage'],b['attempt'])==(e['stage'],e['attempt'])
            comparisons+=1
            b['observations'].setdefault('mode_measurements',{})[run['mode']]={
                'record':str(path.relative_to(ROOT)),
                'steps':e['observations']['metrics']['steps'],
                'store':e['observations']['metrics']['store'],
                'problem_operations':e['observations']['metrics']['problem_operations'],
                'cpu_time_s':e['observations']['metrics']['cpu_time_s'],
                'max_rss_kb':e['observations']['metrics']['max_rss_kb'],
                'harness_fault':e['harness_fault'],'outside_protocol':e['outside_protocol']}
            # Raw answers/observations must also agree, apart from metrics.
            ba=bd['stages'][b['stage']-1]['attempts'][b['attempt']-1]
            ea=d['stages'][e['stage']-1]['attempts'][e['attempt']-1]
            ba_answers=[v['verbatim'] for q in ba['computations'][0]['queries'] for v in q['answers']]
            ea_answers=[v['verbatim'] for q in ea['computations'][0]['queries'] for v in q['answers']]
            raw_equal=(ba_answers==ea_answers and ba['observe']['raw']==ea['observe']['raw'] and ba['observe']['bindings']==ea['observe']['bindings'])
            if any(b[k]!=e[k] for k in axes) or not raw_equal:
                differences.append({'configuration':run['configuration'],'instance':run['instance'],
                    'program':e['program'],'mode':run['mode'],'record':str(path.relative_to(ROOT)),
                    'stage':e['stage'],'behaviour':{k:b[k] for k in axes},'this_mode':{k:e[k] for k in axes},
                    'harness_fault':e['harness_fault'],'outside_protocol':e['outside_protocol'],
                    'note':'Mode classifications, complete answers and observe blocks compared with '+str(bp.relative_to(ROOT))})
    return outcomes,differences,records,comparisons

def expressibility_output(tokens):
    result=[]
    directions={
      'P13a':('range(m,n,?s)','range is a forward function with one branch per ordered case; arrays implement constant-time tails.'),
      'P13b':('range(m,n,?s); sum(s,?k)','range is followed by recursive sum of the tail and then head addition, matching the prescribed cases and conjunct order.'),
      'P13c':('range(m,n,?s); rev(s,?r); conc(q,[h],?r)','Forward rev first reverses the tail and then calls forward conc; both retain the stated cases. The cell encoding has constant-time tail access.'),
      'P13d':('range(m,n,?s); revacc(s,?r); racc(t,c,?r)','The problem itself prescribes the accumulator and racc arguments; they are P, not extra arguments under rule 5. Wrapper revacc calls racc(s,empty).'),
      'P13e':('native build and sum','P13 permits native algorithms (rule 18): a first loop builds and retains s, a second sums it. No closed form replaces construction.'),
      'P13f':('native build and reverse','P13 permits native algorithms (rule 18): a first loop builds and retains s, a second forms r from s in reverse index order.'),
      'P14a':('messages and initial count -> READ results','P14 explicitly permits a counter process as a transcription. receive dispatches on INC/READ, updates the integer count and saves each READ value; a fixed harness message loop delivers stages.'),
      'P14b':('message sequence and initial count -> READ results','Recursive Boolean run has ordered empty/INC/READ branches, binds each READ before the recursive call, and consumes the finite input sequence.'),
      'P14c':('open message stream and initial count -> READ results','The same counter process as P14a retains count and previous READ values and waits for additional messages without requiring stream closure.')}
    for config in ['report','x1','x1sim']:
        for sub,(direction,reason) in directions.items():
            ext='alg' if config=='report' else 'a60'
            program=f'{sub}.{ext}'
            canonical=('report/' if config=='report' else 'x1/')+(('P14a' if sub=='P14c' else sub)+'.'+ext)
            rr=[{'from':s['from'],'to':s['to']} for s in tokens[canonical] if s['class']=='R']
            result.append({'configuration':config,'subproblem':sub,'direction':direction,'expressibility':'expressible',
                'program':program,'reason':reason+' Rules 2, 3, 8, 10 and 15 apply where relevant; there are no R or S tokens. Execution limits and integer-capacity errors remain outcomes, not silent domain restrictions.',
                'r_token_ranges':rr,'supporting_mechanisms':[],
                'definition_moves':([{'count':1,'description':'revacc wrapper is declared after racc, moving vocabulary case 1 past cases 2-3; no query conjunct or within-relation case is reordered. Rule 4 adds no tokens.'}] if sub=='P13d' else []),
                'limitation':('The rv array holds at most 1000 READ results. This does not bound the mathematical range of an unknown; all supplied stages fit. No unseen variant was read or assessed.' if sub in ['P14a','P14c'] else None)})
    return result

def main():
    tokens=token_output()
    outcomes,differences,records,comparisons=records_output()
    output={'tokens':tokens,'outcomes':outcomes,'mode_differences':differences,
            'expressibility':expressibility_output(tokens),'late_definition':[],'s_mechanisms':[]}
    (OUT/'algol-60.json').write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n')
    totals=collections.Counter({c:0 for c in 'PCRSH'})
    by_text={}
    for name,spans in tokens.items():
        counts=collections.Counter({c:0 for c in 'PCRSH'})
        covered=[]
        for span in spans:
            counts[span['class']]+=span['to']-span['from']+1
            covered.extend(range(span['from'],span['to']+1))
        assert covered==list(range(len(frozen(name))))
        totals.update(counts);by_text[name]=dict(counts)
    stats={'distinct_texts':len(tokens),'tokens':dict(totals),'tokens_by_text':by_text,
           'records':len(records),'records_by_mode':dict(collections.Counter(d['run']['mode'] for _,d,_ in records)),
           'behaviour_stage_entries':len(outcomes),
           'semantic':dict(collections.Counter(e['semantic'] for e in outcomes)),
           'execution':dict(collections.Counter(v for e in outcomes for v in e['execution_state'])),
           'outside_protocol_behaviour_entries':sum(e['outside_protocol'] for e in outcomes),
           'harness_fault_behaviour_entries':sum(e['harness_fault'] for e in outcomes),
           'mode_stage_comparisons':comparisons,'mode_differences':len(differences),
           'read_paths_by_script':sorted(READS)}
    (OUT/'validation.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(json.dumps({k:v for k,v in stats.items() if k not in ['tokens_by_text','read_paths_by_script']},indent=2))

if __name__=='__main__':main()
