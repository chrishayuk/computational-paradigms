"""Checks every stage of every P16 behaviour record (and the cost/storage
records, as sets) against the valid outcomes of problems/16-shared-information.md.
Reads the records only; runs no program."""
import json, glob, os, re, sys
ROOT='~/cp-roles/classifier-1D-A/'
REL_CORE=re.compile(r"\('(succ|=|\+)', \(([^()]*)\)\)")
REL_EXT=re.compile(r"(succ|=|\+)\(([^()]*)\)")
def rels(line):
    body=line.split(' = ',1)[1]
    out=set()
    pat=REL_CORE if body.startswith('{') and "('" in body[:20] else REL_EXT
    for name,args in pat.findall(body):
        out.add((name,tuple(a.strip().strip("'") for a in args.split(','))))
    return out
def parse_answer(v):
    d={}
    for part in v.split(', '):
        k,val=part.split(' = ')
        d[k]=int(val)
    return d
def chain(p,n):  # succ(p_i,p_{i+1}) i=1..n-1
    return {('succ',(f'{p}_{i}',f'{p}_{i+1}')) for i in range(1,n)}
def stage_info(at):
    raw=at['observe']['raw'].split('\n')
    susp=set(); failed=''
    for l in raw:
        if '.suspended[' in l: susp|=rels(l)
        if 'not to hold' in l: failed=l.split(' = ',1)[1]
    b=at['observe']['bindings']
    bound={k:int(v) for k,v in b.items() if re.fullmatch(r'-?\d+',str(v))}
    comps={c['id']:c for c in at['computations']}
    ans=[a['verbatim'] for c in at['computations'] for qq in c['queries'] for a in qq['answers']]
    return susp,failed,bound,ans,comps
def expect(sub,n,k):
    m=n//4
    if sub=='P16a':
        j=(n+1)//2
        if k==1: return dict(susp=chain('x',n),vals={})
        return dict(susp=set(),vals={f'x_{i}':i-j for i in range(1,n+1)})
    if sub=='P16b':
        base=chain('x',n+1)
        plus={('+',('x_1',f'x_{m+1}','t1')),('+',('t1',f'x_{2*m+1}','t2')),('+',('t2',f'x_{3*m+1}','t3')),('+',('t3',f'x_{4*m+1}','total'))}
        if k==1: return dict(susp=base,vals={})
        if k==2: return dict(susp=base|plus,vals={})
        v={f'x_{i}':i-1 for i in range(1,n+2)}; v['total']=10*m
        return dict(susp=set(),vals=v,extra_ok={'t1','t2','t3'})
    X=chain('x',n); Y=chain('y',n)
    xs={f'x_{i}':i-1 for i in range(1,n+1)}
    if sub=='P16c':
        if k==1: return dict(susp=X|Y,vals={})
        if k==2: return dict(susp=Y,vals=xs)
        v=dict(xs); v.update({f'y_{i}':i+4 for i in range(1,n+1)}); return dict(susp=set(),vals=v)
    if sub=='P16d':
        if k==1: return dict(susp=X|Y,vals={})
        if k==2: return dict(susp=Y,vals=xs)
        return dict(susp=Y,vals=xs,failed=True)   # held state; answer: none
    if sub=='P16d2':
        if k==1: return dict(susp=X|Y,vals={})
        return dict(susp=X|Y|{('=',(f'x_{n}','x_1'))},vals={})
results=[]
for cfg in ['core','extended','stdlib-concurrency']:
    for p in sorted(glob.glob(ROOT+f'results/python/{cfg}/P16/raw/*.json')):
        r=json.load(open(p)); run=r['run']
        sub=run['subproblem']; n=run['parameters']['n']; mode=run['mode']
        for st in r['stages']:
            for at in st['attempts']:
                k=st['stage']; e=expect(sub,n,k)
                susp,failed,bound,ans,comps=stage_info(at)
                probs=[]
                if susp!=e['susp']: probs.append('susp mismatch %d vs %d'%(len(susp),len(e['susp'])))
                vb={kk:v for kk,v in bound.items() if kk not in e.get('extra_ok',set())}
                if vb!=e['vals']: probs.append('bindings mismatch %d vs %d'%(len(vb),len(e['vals'])))
                if e.get('failed'):
                    if not failed or failed=='[]': probs.append('failure not recorded')
                    if ans: probs.append('answer given at contradiction')
                    if 'no solution' not in at['stdout']: probs.append('no "no solution" print')
                else:
                    if failed!='[]': probs.append('failed nonempty '+failed[:60])
                    # answer must equal the values
                    if e['vals']:
                        if len(ans)!=1: probs.append('answers %d'%len(ans))
                        else:
                            a=parse_answer(ans[0])
                            a={kk:v for kk,v in a.items()}
                            if a!=e['vals']: probs.append('answer mismatch')
                    else:
                        if ans: probs.append('unexpected answer')
                results.append((cfg,os.path.basename(p),k,mode,probs,failed[:40]))
bad=[x for x in results if x[4]]
for x in results:
    if x[4] or '-v' in sys.argv: print(x)
print('checked',len(results),'stage-attempts; with problems:',len(bad))
