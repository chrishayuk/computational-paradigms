import json,gzip,glob,os,sys
R='~/cp-roles/classifier-1D-A/results/absys'
def load(p):
    return json.load(gzip.open(p,'rt')) if p.endswith('.gz') else json.load(open(p))
for c in ['absys','absys-depth-first','absys-wake-back']:
  for p in sorted(glob.glob(f'{R}/{c}/P13/raw*/*')):
    d=load(p); r=d['run']
    prog=os.path.basename(r['program']['path'])
    out=[c,os.path.relpath(p,R+'/'+c+'/P13'),prog,r['instance'],r['mode']]
    for st in d['stages']:
      for a in st['attempts']:
        cm=a['computations'][0]; q=cm['queries'][0]
        ans=q['answers'][0]['verbatim'] if q['answers'] else ''
        b=a['observe'].get('bindings')
        bs={k:(v[:60]+('..%d'%len(v) if len(v)>60 else '')) for k,v in b.items()} if b else None
        s=cm['steps']
        out.append(f"att{a['attempt']}:{a['posed']['how']}/{a['posed']['reason']} st={cm['execution_state']['states']} end={q['ended_by']} nans={len(q['answers'])} alts={cm['alternatives'].get('at_boundary')} wall={a.get('wall_time_s')} cpu={a.get('cpu_time_s')} rss={a.get('max_rss_kb')} exit={a['exit']} steps={s.get('stage')}/{s.get('restated')} rc={s.get('restart_cost')} bex={s.get('budget_exhausted')} err={str(cm['execution_state'].get('error_verbatim'))[:90]!r} bind={bs} raw0={a['observe'].get('raw','')[:150]!r}")
    hf=d.get('harness_faults')
    if hf: out.append('HF='+str(hf)[:300])
    nn=[n for n in d.get('notes',[]) if not n.startswith(('system:','notation:'))]
    if nn: out.append('NOTES='+str(nn)[:600])
    print(' | '.join(out)); print()
