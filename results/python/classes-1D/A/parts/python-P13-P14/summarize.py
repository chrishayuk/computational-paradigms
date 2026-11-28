import json, gzip, glob, os, re, sys
R='~/cp-roles/classifier-1D-A/'
def load(p):
    op = gzip.open if p.endswith('.gz') else open
    with op(p,'rt',encoding='utf-8') as f: return json.load(f)
def seq(a,b,step=1):
    return '⟨'+','.join(str(i) for i in range(a,b+step,step))+'⟩' if (b-a)*step>=0 else '⟨⟩'
def expected(sub, n):
    s=seq(1,n); r=seq(n,1,-1); k=n*(n+1)//2
    return {'P13a':['s = '+s], 'P13b':['s = %s, k = %d'%(s,k)], 'P13c':['s = %s, r = %s'%(s,r)],
            'P13d':['s = %s, r = %s'%(s,r)], 'P13e':['k = %d'%k], 'P13f':['r = '+r]}[sub]
def short(x,n=200):
    x=str(x); return x if len(x)<=n else x[:n]+'...(%d chars)'%len(x)
def summ(p):
    d=load(p); run=d['run']
    out={'record':os.path.relpath(p,R),'cfg':run['configuration'],'inst':run['instance'],'mode':run['mode'],
         'prog':run['program']['path'],'complete':run['complete'],'incomplete_reason':run['incomplete_reason'],
         'harness_faults':d['harness_faults'],'notes':d['notes'],'manual':d['manual_actions'],'stages':[]}
    for st in d['stages']:
        for at in st['attempts']:
            e={'stage':st['stage'],'attempt':at['attempt'],'posed':at['posed']['how']+'/'+str(at['posed'].get('reason')),
               'replayed':at['posed']['replayed'],'safety':at['safety_limit'],'exit':at['exit'],'notes':at['notes'],
               'cpu':at.get('cpu_time_s'),'rss':at.get('max_rss_kb'),'store':at['store'],
               'observe':short(at['observe']['raw'],400),'stderr':short(at['stderr'],600),'comps':[]}
            for c in at['computations']:
                ans=[a['verbatim'] for q in c['queries'] for a in q['answers']]
                ce={'id':c['id'],'states':c['execution_state']['states'],'determined':c['execution_state']['determined'],
                    'basis':short(c['execution_state']['basis'],200),
                    'err':short(c['execution_state']['error_verbatim'],300) if c['execution_state']['error_verbatim'] else None,
                    'steps':{k:c['steps'][k] for k in ('stage','restated','to_first_answer','to_end','budget_exhausted','restart_cost')},
                    'alts':{k:c['alternatives'][k] for k in ('at_boundary','at_budget','held_as','by_type')},
                    'susp':{k:c['suspended'][k] for k in ('at_boundary','items')},
                    'ops':c['problem_operations'],
                    'ended_by':[q['ended_by'] for q in c['queries']],
                    'answers':[short(a,120) for a in ans], '_full':ans}
                if run['problem']=='P13':
                    n=run['parameters']['n']; ex=expected(run['subproblem'],n)
                    ce['answers_match']=[a==ex[0] for a in ans]
                del ce['_full']
                e['comps'].append(ce)
            out['stages'].append(e)
    return out
if __name__=='__main__':
    for p in sys.argv[1:]:
        print(json.dumps(summ(p),ensure_ascii=False,indent=None))
