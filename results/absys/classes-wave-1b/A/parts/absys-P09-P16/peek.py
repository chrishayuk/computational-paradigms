import json,gzip,sys,os
base='./results/'
def load(p):
    p=base+p
    if not os.path.exists(p) and os.path.exists(p+'.gz'): p=p+'.gz'
    if p.endswith('.gz'): return json.load(gzip.open(p))
    return json.load(open(p))
for line in open(sys.argv[1]):
    f=line.rstrip('\n').split('\t')
    if not all(x in line for x in sys.argv[2:]): continue
    r=load(f[10])
    print('=====',f[1],f[2],f[4],f[5].split('/')[-1])
    for s in r['stages']:
        for a in s['attempts']:
            print('-- stage',s['stage'],'attempt',a['attempt'],a['posed']['how'],a['posed'].get('reason'),'safety',a['safety_limit'],'exit',a['exit'])
            print('   stdout tail:',(a.get('stdout') or '')[-int(os.environ.get('T','600')):].replace('\n','\n      '))
            b=(a.get('observe') or {}).get('bindings') or {}
            for k,v in b.items(): print('   bind',k,':',v[-300:].strip())
            print('   notes',a.get('notes'))
