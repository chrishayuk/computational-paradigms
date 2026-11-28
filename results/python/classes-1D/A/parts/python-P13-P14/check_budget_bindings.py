# Checks the bindings observe() read at the budget in extended P13 runs against the valid outcomes.
import json, glob, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from summarize import load, seq
R='~/cp-roles/classifier-1D-A/results/python/extended/P13/raw/'
for p in sorted(glob.glob(R+'*.json')):
    d=load(p); run=d['run']; n=run['parameters']['n']
    for st in d['stages']:
        for at in st['attempts']:
            c=at['computations'][0]
            if 'budget' not in c['execution_state']['states']: continue
            b=at['observe'].get('bindings') or {}
            res={}
            for k,v in b.items():
                if k=='s': res[k]= 'valid s=<1..n>' if v==seq(1,n) else ('prefix' if v.startswith('⟨1,') else 'other: '+v[:40])
                elif k=='r':
                    if v==seq(n,1,-1): res[k]='valid r=<n..1>'
                    elif v=='r': res[k]='unbound'
                    else:
                        items=v.strip('⟨⟩').split(','); res[k]='bound to <%s..%s> (%d items), == <%s..1>: %s'%(items[0],items[-1],len(items),items[0],v==seq(int(items[0]),1,-1))
                elif k=='k': res[k]='unbound' if v=='k' else v[:40]
            print(os.path.basename(p), run['mode'], res)
