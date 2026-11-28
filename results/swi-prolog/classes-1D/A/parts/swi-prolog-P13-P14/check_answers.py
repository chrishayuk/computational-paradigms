"""Checks each P13/P14 record's answers against the problem's valid outcomes.
Read-only over the records; prints one line per record and stage."""
import json, glob, os, re, gzip
ROOT='~/cp-roles/classifier-1D-A'
def parse(verb):
    # toplevel rendering "A = v,\nB = w ." -> dict
    t=verb.strip()
    t=re.sub(r'\s*(;|\.)\s*$','',t)
    d={}
    for part in re.split(r',\n',t):
        if ' = ' in part:
            k,v=part.split(' = ',1); d[k.strip()]=v.strip()
    return d
def lst(v):
    try: return json.loads(v)
    except Exception: return None
def expected(inst):
    sub,_,nn=inst.partition('.n')
    if sub.startswith('P13'):
        n=int(nn); s=list(range(1,n+1))
        return sub,{'P13a':{'S':s},'P13b':{'S':s,'K':n*(n+1)//2},'P13c':{'S':s,'R':s[::-1]},
                'P13d':{'S':s,'R':s[::-1]},'P13e':{'K':n*(n+1)//2},'P13f':{'R':s[::-1]}}[sub],n
    return sub,None,None
def expops(sub,n):
    return {'P13a':{'range/1':1,'range/2':n},'P13b':{'range/1':1,'range/2':n,'sum/1':1,'sum/2':n},
            'P13c':{'range/1':1,'range/2':n,'rev/1':1,'rev/2':n,'conc/1':n,'conc/2':n*(n-1)//2},
            'P13d':{'range/1':1,'range/2':n,'revacc/1':1,'racc/2':1,'racc/3':n}}.get(sub)
P14={'P14a':{1:{},2:{},3:{'R1':2},4:{'R1':2},5:{'R1':2,'R2':3}},
     'P14b':{1:{'R1':2,'R2':3}},
     'P14c':{1:{},2:{},3:{'R1':2},4:{'R1':2},5:{'R1':2,'R2':3},6:{'R1':2,'R2':3},7:{'R1':2,'R2':3,'R3':4}}}
for f in sorted(glob.glob(ROOT+'/results/swi-prolog/*/P1[34]/raw/*.json*')):
    op=gzip.open if f.endswith('.gz') else open
    r=json.load(op(f,'rt')); run=r['run']; inst=run['instance']
    sub,exp,n=expected(inst)
    for st in r['stages']:
        at=st['attempts'][-1]; c=at['computations'][0]
        ans=[a['verbatim'] for q in c['queries'] for a in q['answers']]
        res=[]
        for a in ans:
            d=parse(a)
            if exp is not None:
                ok=all(k in d and (lst(d[k])==v) for k,v in exp.items()) and set(d)==set(exp)
            else:
                e=P14[sub][st['stage']]
                ok={k:int(v) if re.fullmatch(r'-?\d+',v) else v for k,v in d.items()}==e
            res.append(ok)
        ops=c.get('problem_operations')
        opsok=None
        if exp is not None and ops is not None and expops(sub,n):
            opsok = ops==expops(sub,n)
        # observe vs answer
        ob=at['observe']['bindings']
        print(run['configuration'],inst,os.path.basename(run['program']['path']),run['mode'],st['stage'],
              'attempts=%d'%len(st['attempts']),'how=%s/%s'%(at['posed']['how'],at['posed']['reason']),
              'answers=%d'%len(ans),'valid=%s'%res,'ended=%s'%[q['ended_by'] for q in c['queries']],
              'coll=%s'%[q.get('collected_on') for q in c['queries']],
              'state=%s'%c['execution_state']['states'],'ops_ok=%s'%opsok,
              'obs=%s'%((list(ob.items()) if ob else ob) if exp is None else (sorted(ob) if ob else ob)),
              'susp=%s'%c['suspended']['at_boundary'],
              'alt=%s/%s'%(c['alternatives']['at_boundary'],[a.get('alternatives_at') for q in c['queries'] for a in q['answers']]),
              os.path.basename(f))
