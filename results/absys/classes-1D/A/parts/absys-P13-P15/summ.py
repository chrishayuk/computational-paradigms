import json,gzip,sys,glob,os
R='~/cp-roles/classifier-1D-A/results/absys'
def load(p):
    if p.endswith('.gz'):
        return json.load(gzip.open(p,'rt'))
    return json.load(open(p))
def short(s,n=300):
    if s is None: return None
    s=str(s)
    return s if len(s)<=n else s[:n]+f'...[{len(s)}]'
pats=sys.argv[1:]
for pat in pats:
  for p in sorted(glob.glob(pat)):
    d=load(p); r=d['run']
    print('###',p.replace(R+'/',''),'|',r['program']['path'],'| mode',r['mode'],'| complete',r['complete'],'| notes',short(r.get('incomplete_reason')))
    if d.get('harness_faults'): print('  HFAULTS',short(d['harness_faults'],600))
    for n in d.get('notes',[]):
        if not n.startswith('system:') and not n.startswith('notation:'): print('  NOTE',short(n,400))
    for st in d['stages']:
        for a in st['attempts']:
            print(f" S{st['stage']} att{a['attempt']} posed={a['posed']['how']}/{a['posed']['reason']} cab={a['posed'].get('continued_after_budget')} wall={a.get('wall_time_s')} cpu={a.get('cpu_time_s')} rss={a.get('max_rss_kb')} exit={a.get('exit')} safety={a['safety_limit'].get('hit')}/{a['safety_limit'].get('action')}")
            for c in a['computations']:
                es=c['execution_state']
                q=c['queries']
                print('   comp',c['id'],'states',es['states'],'|',short(es.get('basis'),200),'| err',short(es.get('error_verbatim'),200))
                for qq in q: print('    query',qq['id'],'cap',qq['cap'],'ended',qq['ended_by'],'nans',len(qq['answers']), 'ans0', short(qq['answers'][0] if qq['answers'] else None,400))
                s=c['steps']; print('    steps stage',s.get('stage'),'restated',s.get('restated'),'restart',s.get('restart_cost'),'to_end',s.get('to_end'),'budget_exh',s.get('budget_exhausted'),'rep',s.get('repeated_work'))
                al=c['alternatives']; print('    alts bnd',al.get('at_boundary'),'atbud',al.get('at_budget'),'peak',short(al.get('peak'),150))
                su=c['suspended']; print('    susp bnd',su.get('at_boundary'),'peak',short(su.get('peak'),100),'items',short(su.get('items'),300))
                if c.get('problem_operations'): print('    probops',short(c['problem_operations'],200))
            ob=a['observe']; print('   obs bindings',short(ob.get('bindings'),500))
            print('   raw',short(ob.get('raw'),600))
            if a.get('notes'): print('   anotes',short(a['notes'],400))
            if a.get('separate_run'): print('   seprun',short(a['separate_run'],300))
            q=a.get('store',{}).get('quantities')
            if q: print('   store',short({k:(v.get('boundary'),v.get('peak') if not isinstance(v.get('peak'),dict) else v['peak'].get('value')) for k,v in q.items()},500))
