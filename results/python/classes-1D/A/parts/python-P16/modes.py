import json, glob, os, re
ROOT='~/cp-roles/classifier-1D-A/'
def key(r):
    out=[]
    for st in r['stages']:
        for at in st['attempts']:
            for c in at['computations']:
                ans=[a['verbatim'] for qq in c['queries'] for a in qq['answers']]
                out.append((st['stage'],at['attempt'],at['posed']['how'],c['id'],tuple(c['execution_state']['states']),tuple(ans),c['suspended']['at_boundary'],c['alternatives']['at_boundary'],c['steps']['budget_exhausted']))
            out.append((st['stage'],'observe',at['observe']['raw'],at['stdout'],at['safety_limit']['hit']))
    return out
for cfg in ['core','extended','stdlib-concurrency']:
    files=sorted(glob.glob(ROOT+f'results/python/{cfg}/P16/raw/*.json'))
    groups={}
    for p in files:
        b=os.path.basename(p); inst,mode=re.match(r'(.*)\.(behaviour|cost|storage)\.',b).groups()
        groups.setdefault(inst,{})[mode]=p
    for inst,g in groups.items():
        kb=key(json.load(open(g['behaviour'])))
        for m in ('cost','storage'):
            r=json.load(open(g[m]))
            km=key(r)
            diff=[ (a,b) for a,b in zip(kb,km) if a!=b]
            if len(kb)!=len(km) or diff or r['harness_faults']:
                print(cfg,inst,m,'DIFF',len(kb),len(km),r['harness_faults'])
                for a,b in diff: print('   B',str(a)[:300]); print('   M',str(b)[:300])
print('done')
