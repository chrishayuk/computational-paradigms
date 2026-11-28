import json,sys,csv
sys.path.insert(0,'.')
from classify_tokens import load
d=json.load(open('tokens_spans.json'))
t=sys.argv[1]; rows=load(t); m={}
for s in d[t]:
    for i in range(s['from'],s['to']+1): m[i]=s['_key']
cur=None; out=[]
for i,l,tok in rows:
    if l!=cur:
        if out: print(cur, ' '.join(out))
        cur=l; out=[]
    out.append('%s/%s'%(tok,m[i].split('_')[0]+('' if not m[i].startswith('H') else '')))
print(cur,' '.join(out))
