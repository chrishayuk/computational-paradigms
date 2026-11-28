"""Check the P16 answers of every record against the valid outcomes.
Each answer is parsed into bindings (lists of values or variables) and goals
(when/successor_known, when/sum_known, clpfd A+1#=B, Total#=a+b+...).  The
succ relations are solved by union-find with offsets (b = a + 1), the sums
checked by substitution, and the result compared with the valid outcomes of
problems/16-shared-information.md for that sub-problem, n and stage."""
import json,re,sys,os,glob,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from summ import load,R

def split_top(s):
    out=[];depth=0;cur=''
    for ch in s:
        if ch in '([': depth+=1
        if ch in ')]': depth-=1
        if ch==',' and depth==0: out.append(cur); cur=''
        else: cur+=ch
    out.append(cur); return [x.strip() for x in out]

def parse(ans):
    a=ans.strip()
    if a.endswith('.'): a=a[:-1]
    parts=split_top(a.replace('\n',' '))
    binds={}; goals=[]
    for p in parts:
        m=re.match(r'^(Xs|Ys|Total) = (.*)$',p)
        if m:
            v=m.group(2).strip()
            if v.startswith('['): binds[m.group(1)]=[x.strip() for x in v[1:-1].split(',')]
            else: binds[m.group(1)]=v
            continue
        m=re.match(r'^when\(\(.*\), successor_known\((\S+), (\S+)\)\)$',p)
        if m: goals.append(('succ',m.group(1),m.group(2))); continue
        m=re.match(r'^when\(\(.*\), sum_known\((\S+), (\S+), (\S+)\)\)$',p)
        if m: goals.append(('sum',m.group(1),m.group(2),m.group(3))); continue
        m=re.match(r'^(\S+)\+1#=(\S+)$',p)
        if m: goals.append(('succ',m.group(1),m.group(2))); continue
        m=re.match(r'^(\S+)#=(\S+)$',p)
        if m: goals.append(('sumN',m.group(1),m.group(2).split('+'))); continue
        if p=='true': continue
        goals.append(('other',p))
    return binds,goals

def isint(x):
    return re.match(r'^-?\d+$',x) is not None

class UF:
    def __init__(s): s.p={}; s.o={}  # value(x) = value(root) + o[x]
    def find(s,x):
        if x not in s.p: s.p[x]=x; s.o[x]=0
        if s.p[x]==x: return x,0
        r,off=s.find(s.p[x]); s.p[x]=r; s.o[x]+=off; return r,s.o[x]
    def union(s,a,b,d):  # b = a + d
        ra,oa=s.find(a); rb,ob=s.find(b)
        if ra==rb: return (ob-oa)==d
        # rb = ra + oa + d - ob
        s.p[rb]=ra; s.o[rb]=oa+d-ob; return True

def solve(binds,goals,names):
    """Return (consistent, value function) where each term maps to (root, offset) or int."""
    uf=UF(); ok=True
    ZERO='__zero__'
    def node(t):
        if isint(t): uf.union(ZERO,'#'+t,int(t)) ; return '#'+t
        return t
    uf.find(ZERO)
    for g in goals:
        if g[0]=='succ':
            ok&=uf.union(node(g[1]),node(g[2]),1)
    return ok,uf,node

def expected(sub,n,stage):
    """valid outcomes: dict var-> ('free_offset', i) meaning x1 + i, or int, or 'none'"""
    if sub=='P16a':
        if stage==1: return {'X':[('rel',i) for i in range(n)]}
        j=(n+1)//2; return {'X':[i+1-j for i in range(n)]}
    if sub=='P16b':
        m=n//4
        if stage in (1,2): return {'X':[('rel',i) for i in range(n+1)], 'total':(stage==2)}
        return {'X':list(range(n+1)),'Total':10*m}
    if sub in ('P16c','P16d'):
        if stage==1: return {'X':[('rel',i) for i in range(n)],'Y':[('rel',i) for i in range(n)]}
        if stage==2: return {'X':list(range(n)),'Y':[('rel',i) for i in range(n)]}
        if sub=='P16c': return {'X':list(range(n)),'Y':[i+5 for i in range(n)]}
        return 'none'
    if sub=='P16d2':
        if stage==1: return {'X':[('rel',i) for i in range(n)],'Y':[('rel',i) for i in range(n)]}
        return 'none'

def check_chain(uf,node,lst,exp):
    """lst: terms of a chain; exp: expected list. Return (ok, msg)."""
    if len(lst)!=len(exp): return False,f'length {len(lst)} != {len(exp)}'
    r0,o0=uf.find(node(lst[0]))
    for i,(t,e) in enumerate(zip(lst,exp)):
        r,o=uf.find(node(t))
        if isinstance(e,int):
            rz,oz=uf.find('__zero__')
            if r!=rz or (o-oz)!=e: return False,f'element {i+1} is not {e}'
        else:
            if r!=r0 or (o-o0)!=e[1]: return False,f'element {i+1} not x1+{e[1]}'
    if not isinstance(exp[0],int):
        rz,_=uf.find('__zero__')
        if r0==rz: return False,'chain determined although it should be free'
    return True,'ok'

def classify(rec, sub, n, stage, att):
    c=att['computations'][0]; q=c['queries'][0]; sp=c['steps']
    res={}
    if 'before stage' in (sp.get('restart_cost_source') or ''):
        return {'reached':False}
    res['reached']=True
    if q['ended_by']=='error': return {'reached':True,'error':True}
    exp=expected(sub,n,stage)
    if not q['answers']:
        return {'reached':True,'answers':0,'valid_none':exp=='none'}
    ans=q['answers'][0]['verbatim']
    binds,goals=parse(ans)
    other=[g for g in goals if g[0]=='other']
    ok,uf,node=solve(binds,goals,None)
    nsucc=sum(1 for g in goals if g[0]=='succ'); nsum=sum(1 for g in goals if g[0]=='sum'); nsumN=[len(g[2]) for g in goals if g[0]=='sumN']
    info={'reached':True,'answers':len(q['answers']),'goals':len(goals),'succ_goals':nsucc,'sum_goals':nsum,'sumN_terms':nsumN,'other':other[:3],'consistent':ok}
    if exp=='none':
        info['valid_none']=True
        info['equivalent']= (not ok)  # residual denotes empty set iff inconsistent
        return info
    msgs=[]; good=ok
    X=binds.get('Xs'); Y=binds.get('Ys')
    g1,m1=check_chain(uf,node,X,exp['X']); good&=g1; msgs.append('X:'+m1)
    if 'Y' in exp:
        g2,m2=check_chain(uf,node,Y,exp['Y']); good&=g2; msgs.append('Y:'+m2)
    if sub=='P16b':
        m=n//4
        if stage==3:
            good&= binds.get('Total')==str(10*m); msgs.append(f"Total={binds.get('Total')}")
        elif stage==2:
            # check the sum goals: total = x1+x_{m+1}+...; by substitution of offsets
            idx=[0,m,2*m,3*m,4*m]
            terms=[X[i] for i in idx]
            if nsumN:
                g=[g for g in goals if g[0]=='sumN'][0]
                good&= g[1]=='Total' and sorted(g[2])==sorted(terms); msgs.append('sumN '+str(g[1:])[:80])
            else:
                sums=[g for g in goals if g[0]=='sum']
                # chain sum(X1,X2,T1), sum(T1,X3,T2), sum(T2,X4,T3), sum(T3,X5,Total)
                chainok=len(sums)==4 and sums[0][1]==terms[0] and sums[0][2]==terms[1] and sums[-1][3]=='Total'
                for k in range(1,4): chainok&= sums[k][1]==sums[k-1][3] and sums[k][2]==terms[k+1]
                good&=chainok; msgs.append(f'sum chain ok={chainok}')
        # independent unknown count
    roots=set()
    for t in (X or [])+(Y or []):
        if not isint(t): roots.add(uf.find(t)[0])
    info['free_roots']=len(roots-{uf.find('__zero__')[0]})
    info['equivalent']=bool(good); info['msg']='; '.join(msgs)
    info['explicit']= not goals and all(isint(t) for t in (X or [])+(Y or []))
    return info

if __name__=='__main__':
    out={}
    for p in sorted(glob.glob(R+'*/P16/raw/*.json')):
        d=load(p); r=d['run']; sub=r['subproblem']; n=r['parameters']['n']
        key=os.path.relpath(p,R)
        out[key]={}
        for s in d['stages']:
            a=s['attempts'][-1]
            out[key][s['stage']]=classify(d,sub,n,s['stage'],a)
            out[key][s['stage']]['attempts']=len(s['attempts'])
    json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'check_p16.out.json'),'w'),indent=1)
    for k,v in out.items():
        print(k, json.dumps(v)[:600])
