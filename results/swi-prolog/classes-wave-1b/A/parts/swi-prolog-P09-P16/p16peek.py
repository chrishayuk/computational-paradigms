import json,gzip,os,sys
ROOT='./results/'
def load(path):
    p=ROOT+path
    if not os.path.exists(p) and os.path.exists(p+'.gz'): p+='.gz'
    return json.load(gzip.open(p,'rt')) if p.endswith('.gz') else json.load(open(p))
d=load(sys.argv[1])
for st in d['stages']:
    a=st['attempts'][-1]; c=a['computations'][0]
    for q in c['queries']:
        for x in q['answers']:
            v=x['verbatim']; print('STAGE',st['stage'],len(v)); print(v[:int(sys.argv[2])]); print('...'); print(v[-int(sys.argv[3]):])
