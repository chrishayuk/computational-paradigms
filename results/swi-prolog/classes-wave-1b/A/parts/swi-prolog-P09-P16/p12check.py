import json,gzip,os,re,collections
ROOT='./results/'
def load(path):
    p=ROOT+path
    if not os.path.exists(p) and os.path.exists(p+'.gz'): p+='.gz'
    return json.load(gzip.open(p,'rt')) if p.endswith('.gz') else json.load(open(p))
def exp(v,n):
    h=n//2
    return {'P12a-1':[(),tuple('r'+'l'*(n-1))],'P12a-2':[tuple('l'*h+'r'*h),('r','r')],
     'P12b-1':[('l','r')],'P12b-2':[],'P12c-1':[tuple('r'*(n-1)+'l')],'P12c-2':[tuple('r'*(n-1))],
     'P12d-1':[tuple('l'*(n-1)+'r')],'P12d-2':[tuple('l'*(n-1))]}[v]
rows=[l.rstrip('\n').split('\t') for l in open('status.tsv')]
hdr=rows[0]
res=collections.Counter()
for r in rows[1:]:
    r=dict(zip(hdr,r))
    if not r['variant'].startswith('P12') or r['record']!='valid': continue
    d=load(r['records'])
    n=int(re.search(r'\.n(\d+)\.',r['instance']).group(1)); mode=r['instance'].split('.')[-1]
    st=d['stages'];assert len(st)==1
    a=st[-1]['attempts'][-1]; c=a['computations'];assert len(c)==1;c=c[0]
    q=c['queries'][0]
    got=[]
    for x in q['answers']:
        m=re.fullmatch(r'\s*S = \[(.*)\]\s*\.?\s*',x['verbatim'],re.S)
        got.append(tuple(t.strip() for t in m.group(1).split(',')) if m and m.group(1).strip() else (() if m else ('??',x['verbatim'])))
    e=exp(r['variant'],n)
    states=c['execution_state']['states']
    if mode=='all':
        sem='complete' if sorted(got)==sorted(e) and len(got)==len(set(got)) else ('partial' if got and set(got)<set(e) else ('none reported' if not got and e else 'unsound'))
        if not e and not got: sem='complete' if q['ended_by']=='exhausted' else 'none reported'
    else:
        sem='complete' if (len(got)==1 and got[0] in e) or (not e and not got and q['ended_by']=='exhausted') else ('none reported' if not got else 'unsound')
    key=(r['variant'],r['configuration'],mode,sem,tuple(states),q['ended_by'],len(st[-1]['attempts']))
    res[key]+=1
    if sem!='complete' or states not in (['finished'],['alternatives pending']):
        print(r['variant'],r['configuration'],r['instance'],sem,states,q['ended_by'],got[:3],len(st[-1]['attempts']), c['execution_state'].get('error_verbatim'))
for k,v in sorted(res.items()): print(k,v)
