import json,gzip,os,re
ROOT='./results/'
def load(path):
    p=ROOT+path
    if not os.path.exists(p) and os.path.exists(p+'.gz'): p+='.gz'
    return json.load(gzip.open(p,'rt')) if p.endswith('.gz') else json.load(open(p))
rows=[l.rstrip('\n').split('\t') for l in open('status.tsv')]
hdr=rows[0]; bad=0; tot=0
for r in rows[1:]:
    r=dict(zip(hdr,r))
    if not r['variant'].startswith('P16d') or r['record']!='valid' or r['configuration'] in ('plain','tabling'): continue
    d=load(r['records'])
    for st in d['stages']:
        q=st['attempts'][-1]['computations'][0]['queries'][0]
        if not q['answers']: continue
        v=q['answers'][0]['verbatim']
        xs=[t.strip() for t in re.search(r'Xs = \[(.*?)\]',v,re.S).group(1).split(',')]
        ys=[t.strip() for t in re.search(r'Ys = \[(.*?)\]',v,re.S).group(1).split(',')]
        pairs=set(re.findall(r'successor_known\((\w+), (\w+)\)',v))|set(re.findall(r'(\w+)\+1#=(\w+)',v))
        need=set()
        for l in (xs,ys):
            for a,b in zip(l,l[1:]):
                if a.startswith('_') or b.startswith('_'): need.add((a,b))
        tot+=1
        if pairs!=need: bad+=1; print('MISMATCH',r['variant'],r['configuration'],r['instance'],st['stage'],len(pairs),len(need))
print('checked',tot,'bad',bad)
