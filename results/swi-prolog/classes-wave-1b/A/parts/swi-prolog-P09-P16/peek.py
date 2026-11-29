import json,gzip,os,sys
ROOT='./results/'
def load(path):
    p=ROOT+path
    if not os.path.exists(p) and os.path.exists(p+'.gz'): p+='.gz'
    if p.endswith('.gz'):
        return json.load(gzip.open(p,'rt'))
    return json.load(open(p))
d=load(sys.argv[1])
for st in d['stages']:
    for a in st['attempts']:
        ob=a.get('observe') or {}
        raw=ob.get('raw') or ''
        print('stage',st['stage'],'raw len',len(raw),'tail:',raw[-300:])
        b=ob.get('bindings') or {}
        print(' bindings keys', {k:(v if len(v)<200 else v[:100]+'...'+v[-100:]) for k,v in b.items()})
        for k in sys.argv[2:]:
            print(' ',k, json.dumps(a.get(k))[:3000])
