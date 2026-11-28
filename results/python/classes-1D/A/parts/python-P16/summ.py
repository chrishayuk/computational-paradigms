import json, sys, glob, os, re
ROOT='~/cp-roles/classifier-1D-A/'
def load(p):
    return json.load(open(p))
def summ(p):
    r=load(p)
    out=[]
    for st in r['stages']:
        for at in st['attempts']:
            for c in at['computations']:
                q=c['queries']
                ans=[a for qq in q for a in qq['answers']]
                a0=ans[0] if ans else None
                if isinstance(a0,dict): a0=a0.get('text',a0)
                out.append(dict(stage=st['stage'],att=at['attempt'],posed=at['posed']['how'],comp=c['id'],
                    states=c['execution_state']['states'],det=c['execution_state']['determined'],
                    err=(c['execution_state']['error_verbatim'] or '')[:200],
                    nans=len(ans),ans=(str(a0)[:150]+'...'+str(a0)[-80:]) if a0 else None, anslen=len(str(a0)) if a0 else 0,
                    ended=[qq['ended_by'] for qq in q],
                    susp=c['suspended']['at_boundary'], alt=c['alternatives']['at_boundary'],
                    steps=c['steps']['stage'], restated=c['steps']['restated'], bex=c['steps']['budget_exhausted'],
                    ops=c.get('problem_operations')))
            raw=at['observe']['raw']
            lines=raw.split('\n')
            out.append(dict(stage=st['stage'],observe=[(l[:160]+' ...['+str(len(l))+']...'+l[-100:]) if len(l)>300 else l for l in lines],
               stdout=at['stdout'][:300], stderr=at['stderr'][:300], notes=at['notes'], safety=at['safety_limit']['hit'],
               store=at['store']['quantities']))
    return dict(faults=r['harness_faults'],notes=r['notes'],complete=r['run']['complete'],stages=out)
if __name__=='__main__':
    for p in sys.argv[1:]:
        print('#####',p)
        s=summ(p)
        print('faults',s['faults'],'notes',s['notes'],'complete',s['complete'])
        for x in s['stages']:
            print(json.dumps(x,default=str))
