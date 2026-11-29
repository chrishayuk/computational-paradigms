import json,gzip,sys,os
base='./results/'
def load(p):
    p=base+p
    if not os.path.exists(p) and os.path.exists(p+'.gz'): p=p+'.gz'
    if p.endswith('.gz'): return json.load(gzip.open(p))
    return json.load(open(p))
W=int(os.environ.get('W','160'))
for line in open(sys.argv[1]):
    f=line.rstrip('\n').split('\t')
    if not all(x in line for x in sys.argv[2:]): continue
    r=load(f[10])
    print('=====',f[1],f[2],f[4],f[5].split('/')[-1], f[10].split('/')[-1], 'FAULTS' if r.get('harness_faults') else '')
    for s in r['stages']:
        a=s['attempts'][-1]
        for c in a['computations']:
            qs=c['queries']
            n=sum(len(q['answers']) for q in qs)
            print(' st',s['stage'],'att',len(s['attempts']),a['posed']['how'],c['id'],c['execution_state']['states'],[q['ended_by'] for q in qs],'nans',n, 'err',(c['execution_state']['error_verbatim'] or '')[:200])
            for q in qs:
                for an in q['answers'][:int(os.environ.get('NA','6'))]:
                    print('    |', ' / '.join(l.strip()[:W] for l in an['verbatim'].split('\n') if l.strip() and not l.strip().startswith('procedures')))
