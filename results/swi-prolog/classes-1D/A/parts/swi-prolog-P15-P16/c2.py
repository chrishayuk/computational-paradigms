import json,sys,glob,os
sys.path.insert(0,os.path.dirname(__file__))
from summ import load,R
def tr(s,n):
    s=str(s); return s if len(s)<=n else s[:n//2]+f'..[{len(s)}]..'+s[-n//2:]
pat=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 120
for p in sorted(glob.glob(R+pat)):
    d=load(p); r=d['run']
    print(f"## {os.path.relpath(p,R)} {r['program']['path'].split('/')[-1]} faults={d['harness_faults']}")
    for s in d['stages']:
        for a in s['attempts']:
            c=a['computations'][0]; q=c['queries'][0]; sp=c['steps']
            nr='NOTREACHED' if (sp.get('restart_cost_source') or '').find('before stage')>=0 else ''
            print(f"  s{s['stage']}a{a['attempt']} {a['posed']['how']}/{a['posed']['reason']} {nr} end={q['ended_by']} st={c['execution_state']['states']} nans={len(q['answers'])} steps={sp['restated']}/{sp['to_end']} rc={sp['restart_cost']} susp={c['suspended']['at_boundary']} ops={c['problem_operations']} lim={a['safety_limit']['hit']} sep={'Y' if a.get('separate_run') else ''} t={a['wall_time_s']}")
            if c['execution_state']['error_verbatim']: print('     err:',tr(c['execution_state']['error_verbatim'].split('\n')[0],120))
            for x in q['answers'][:2]: print('     ans:',repr(tr(x['verbatim'],n)))
            print('     obs:',repr(tr(a['observe']['raw'],n)), a['observe']['taken_on'])
