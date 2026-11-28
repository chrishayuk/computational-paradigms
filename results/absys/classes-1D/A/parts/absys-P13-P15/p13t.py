import json,gzip,glob,os,csv
R='~/cp-roles/classifier-1D-A/results/absys'
st={}
for row in csv.DictReader(open('~/cp-roles/classifier-1D-A/results/P13-STATUS.tsv'),delimiter='\t'):
    if row['system']=='absys': st[(row['configuration'],row['records'])]=row['status']
def load(p):
    return json.load(gzip.open(p,'rt')) if p.endswith('.gz') else json.load(open(p))
for c in ['absys','absys-depth-first','absys-wake-back']:
  for p in sorted(glob.glob(f'{R}/{c}/P13/raw*/*')):
    d=load(p); r=d['run']; prog=r['program']['path'].split('/')[-1]
    line=[c[6:] or 'abs',prog,r['instance'].split('.')[1],r['mode'][:4],st.get((c,os.path.basename(p)),'??')[:12]]
    for s in d['stages']:
      for a in s['attempts']:
        cm=a['computations'][0]; q=cm['queries'][0]
        ans=q['answers'][0]['verbatim'] if q['answers'] else ''
        ans=ans.replace('\n','\\n')
        line.append(f"a{a['attempt']} {cm['execution_state']['states']} {q['ended_by']} n={len(q['answers'])} w={a.get('wall_time_s')} cpu={a.get('cpu_time_s')} rss={a.get('max_rss_kb')} sig={a['exit'].get('signal')} steps={cm['steps'].get('stage')} {ans[:110]!r}")
    if d.get('harness_faults'): line.append('HF')
    print(' | '.join(line))
