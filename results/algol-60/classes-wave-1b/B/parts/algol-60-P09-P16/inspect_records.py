import pathlib,json,gzip,collections
ROOT=pathlib.Path('.')
rows=[r for r in json.loads(pathlib.Path('status.json').read_text()) if r[9] in ('valid','harness fault')]
records=[]
for row in rows:
 p=ROOT/'results'/row[10]
 with (gzip.open(p,'rt') if p.suffix=='.gz' else p.open()) as f: d=json.load(f)
 stages=[]
 for s in d['stages']:
  a=s['attempts'][-1] if s['attempts'] else None
  stages.append({'stage':s['stage'],'other':{k:v for k,v in s.items() if k not in ('stage','attempts')},'computations':[{k:c[k] for k in ('id','queries','execution_state')} for c in a['computations']] if a else [],'observe':a['observe'] if a else None,'stdout':a['stdout'] if a else None,'stderr':a['stderr'] if a else None,'effects':a['effects'] if a else [],'notes':a.get('notes',[]) if a else []})
 records.append({'row':row,'stages':stages,'faults':d.get('harness_faults'),'effects':d['effects'],'notes':d.get('notes'),'complete':d['run']['complete'],'incomplete_reason':d['run']['incomplete_reason']})
pathlib.Path('evidence.json').write_text(json.dumps(records,indent=2))
print('records',len(records),'stages',sum(len(d['stages']) for d in records))
for prob in ('P09','P10','P11','P12','P14','P15','P16'):
 ds=[d for d in records if d['row'][3].startswith(prob)]
 print(prob,'records',len(ds),'stages',sum(len(d['stages']) for d in ds),'stdout variants',len(set(s['stdout'] for d in ds for s in d['stages'])))
for d in records:
 if d['faults'] or not d['complete']:
  print(d['row'][1:5],d['faults'],d['incomplete_reason'])
