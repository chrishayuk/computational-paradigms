import json,gzip,sys,os,glob
R='~/cp-roles/classifier-1D-A/results/swi-prolog/'
def load(p):
    if p.endswith('.gz'): return json.load(gzip.open(p))
    return json.load(open(p))
def tr(s,n=300):
    if s is None: return None
    s=str(s); return s if len(s)<=n else s[:n//2]+f' ...[{len(s)} chars]... '+s[-n//2:]
def summ(p,n=300):
    d=load(p); r=d['run']
    out={'rec':os.path.relpath(p,R),'prog':r['program']['path'].split('/')[-1],'mode':r['mode'],'inst':r['instance'],'complete':r['complete'],'incomplete':r.get('incomplete_reason'),'faults':d['harness_faults'],'notes':[tr(x,400) for x in d['notes']]}
    st=[]
    for s in d['stages']:
        for a in s['attempts']:
            e={'stage':s['stage'],'att':a['attempt'],'posed':(a['posed']['how'],a['posed']['reason'],a['posed']['replayed']),'safety':a['safety_limit'],'exit':a['exit'],'stdout':tr(a['stdout'],200),'stderr':tr(a['stderr'],200),'sep':bool(a.get('separate_run'))}
            for c in a['computations']:
                for q in c['queries']:
                    e['n_ans']=len(q['answers']); e['ans']=[tr(x['verbatim'],n) for x in q['answers'][:3]]; e['ended']=q['ended_by']; e['coll']=q['collected_on']
                es=c['execution_state']; e['states']=es['states']; e['basis']=tr(es['basis'],300); e['err']=tr(es['error_verbatim'],300)
                sp=c['steps']; e['steps']={k:sp[k] for k in ('restated','restart_cost','to_first_answer','to_end','stage','budget_exhausted','budget')}
                e['susp']=c['suspended']; e['alt']={k:c['alternatives'][k] for k in ('at_boundary','at_budget','problem_defined')}
                e['ops']=c['problem_operations']
            e['obs']=tr(a['observe']['raw'],n); e['obs_taken']=a['observe']['taken_on']; e['obs_method']=tr(a['observe']['method'],150)
            if a.get('separate_run'): e['sepinfo']=tr(json.dumps(a['separate_run']),600)
            st.append(e)
    out['stages']=st
    return out
if __name__=='__main__':
    for p in sys.argv[1:]:
        print(json.dumps(summ(p),indent=1)); print('-----')
