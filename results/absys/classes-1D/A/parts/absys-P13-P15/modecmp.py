import json,gzip,glob,os,re
R='~/cp-roles/classifier-1D-A/results/absys'
def load(p):
    return json.load(gzip.open(p,'rt')) if p.endswith('.gz') else json.load(open(p))
def norm(s): return re.sub(r'#\d+','#',s or '')
def summ(d):
    out={}
    for s in d['stages']:
        a=s['attempts'][-1]; cm=a['computations'][0]; q=cm['queries'][0]
        b=a['observe'].get('bindings') or {}
        out[s['stage']]=dict(states=cm['execution_state']['states'],ended=q['ended_by'],nans=len(q['answers']),
            bind={k:norm(v)[:200] for k,v in b.items()},ans=[norm(x['verbatim']) for x in q['answers']],attempts=len(s['attempts']),alts=cm['alternatives'].get('at_boundary'),
            susp=cm['suspended'].get('at_boundary'),wall=a.get('wall_time_s'))
    return out
recs={}
for c in ['absys','absys-depth-first','absys-wake-back']:
  for P in ['P13','P14','P15']:
    for p in sorted(glob.glob(f'{R}/{c}/{P}/raw*/*')):
        d=load(p); r=d['run']
        recs.setdefault((c,r['instance'],r['program']['path'].replace('programs/absys/'+c+'/','')),{})[r['mode']]=(os.path.relpath(p,'~/cp-roles/classifier-1D-A'),summ(d))
for k,v in sorted(recs.items()):
    if 'behaviour' not in v: print('NO BEHAVIOUR',k,list(v)); continue
    bp,bs=v['behaviour']
    for m in ('cost','storage'):
        if m not in v: continue
        p,s=v[m]
        for st in bs:
            x=bs[st]; y=s.get(st)
            if y is None: print('MISSING STAGE',k,m,st); continue
            diffs=[f for f in ('states','ended','nans','ans','alts','susp') if x[f]!=y[f]]
            if diffs: print('DIFF',k,m,st,p,'|',{f:(str(x[f])[:300],str(y[f])[:300]) for f in diffs})
