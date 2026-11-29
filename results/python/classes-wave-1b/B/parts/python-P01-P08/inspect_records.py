from pathlib import Path
import json,gzip,re,collections
ROOT=Path('.')
rows=[l.rstrip('\n').split('\t') for l in Path('status.python.tsv').open()]
slim=[]
for r in rows:
    p=ROOT/'results'/r[10]
    with (gzip.open(p,'rt') if p.suffix=='.gz' else p.open()) as f:d=json.load(f)
    ss=[]
    for s in d['stages']:
        a=s['attempts'][-1]
        ss.append({'stage':s['stage'],'posed':a['posed'],'answers':[v['verbatim'] for c in a['computations'] for q in c['queries'] for v in q['answers']], 'states':[c['execution_state'] for c in a['computations']], 'raw':a['observe']['raw'],'bindings':a['observe']['bindings'],'notes':s.get('notes',[])+a.get('notes',[]),'stderr':a['stderr'],'stdout':a['stdout']})
    slim.append({'variant':r[2],'configuration':r[1],'subproblem':r[3],'instance':r[4],'record':'results/'+r[10],'program':r[5],'run_program':d['run']['program']['path'],'complete':d['run']['complete'],'incomplete_reason':d['run']['incomplete_reason'],'stages':ss})
Path('records.slim.json').write_text(json.dumps(slim,indent=2))
for i in range(1,9):
    out=[];group=collections.defaultdict(list)
    for d in slim:
        if d['subproblem'][:3]!=f'P{i:02}':continue
        sig=json.dumps([{k:s[k] for k in ('stage','answers','raw')}|{'states':[e['states'] for e in s['states']],'errors':[(e['error_verbatim'] or '').splitlines()[-1:] for e in s['states']]} for s in d['stages']])
        sig=re.sub(r'0x[0-9a-f]+','0xADDR',sig)
        group[sig].append(d)
    for sig,ds in group.items():
        out.append('\n### '+', '.join(d['variant']+'/'+d['configuration']+'/'+d['instance'] for d in ds))
        for s in json.loads(sig):out.append(json.dumps(s,ensure_ascii=False))
    Path(f'inspect.p{i:02}.txt').write_text('\n'.join(out)+'\n')
print('records',len(slim),'recorded stages',sum(len(d['stages']) for d in slim))
print('per problem',collections.Counter(d['subproblem'][:3] for d in slim))
print('incomplete',[(d['variant'],d['configuration'],d['instance'],d['incomplete_reason']) for d in slim if not d['complete']])
