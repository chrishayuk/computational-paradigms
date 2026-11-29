import json,gzip,sys,os
base='./results/'
def load(p):
    p=base+p
    if not os.path.exists(p) and os.path.exists(p+'.gz'): p=p+'.gz'
    if p.endswith('.gz'): return json.load(gzip.open(p))
    return json.load(open(p))
mx=int(os.environ.get('MX','1500'))
for line in open(sys.argv[1]):
    f=line.rstrip('\n').split('\t')
    if len(sys.argv)>2 and not all(x in line for x in sys.argv[2:]): continue
    rec=f[10]
    try: r=load(rec)
    except Exception as e:
        print('LOAD FAIL',rec,e); continue
    print('='*30, f[1], f[2], f[4], f[5].split('/')[-1], rec.split('/')[-1])
    if r.get('harness_faults'): print('FAULTS:', json.dumps(r.get('harness_faults'))[:800])
    if r.get('effects'): print('EFFECTS:', json.dumps(r.get('effects'))[:1500])
    for s in r['stages']:
        a=s['attempts'][-1]
        print('-- stage',s['stage'],'attempts',len(s['attempts']),'posed',a['posed']['how'],a['posed'].get('reason'), 'cont',a['posed'].get('continued_after_budget'), 'safety',a['safety_limit']['hit'])
        for c in a['computations']:
            es=c['execution_state']
            print('  comp',c['id'],'states',es['states'],'|',es['basis'][:120],'| err',es['error_verbatim'])
            for q in c['queries']:
                ans=q.get('answers',[])
                print('   query cap',q.get('cap'),'ended',q.get('ended_by'),'n_answers',len(ans))
                for an in ans[:int(os.environ.get('NA','4'))]: print('   >',an['verbatim'][:mx].replace('\n','\n     '))
            print('   alts',c['alternatives']['at_boundary'],'susp',c['suspended']['at_boundary'], c['suspended']['items'])
        ob=a.get('observe') or {}
        print('  BIND:',json.dumps(ob.get('bindings'))[:mx])
        if a.get('effects'): print('  EFFECTS:',json.dumps(a['effects'])[:1000])
