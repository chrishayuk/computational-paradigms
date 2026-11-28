import json,sys,glob,os
sys.path.insert(0,os.path.dirname(__file__))
from summ import summ,R
pat=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 160
for p in sorted(glob.glob(R+pat)):
    s=summ(p,n)
    print(f"## {s['rec']} prog={s['prog']} complete={s['complete']} faults={s['faults']}")
    for e in s['stages']:
        print(f"  st{e['stage']}a{e['att']} posed={e['posed'][0]}/{e['posed'][1]}/{e['posed'][2]} sep={e['sep']} ended={e.get('ended')} coll={e.get('coll')} states={e['states']} nans={e.get('n_ans')} steps={e['steps']['restated']}/{e['steps']['to_end']} rc={e['steps']['restart_cost']} bex={e['steps']['budget_exhausted']} susp={e['susp']['at_boundary']} {e['susp']['items']} alt={e['alt']} ops={json.dumps(e['ops'])[:150]} safety={e['safety']['hit']}")
        print(f"     ans={e.get('ans')}")
        print(f"     err={e['err']}")
        print(f"     obs[{e['obs_taken']}]={e['obs']!r}")
        if e.get('stdout') or e.get('stderr'): print(f"     out={e['stdout']!r} errout={e['stderr']!r}")
        if e.get('sepinfo'): print(f"     sep={e['sepinfo']}")
