import pathlib,json,gzip,re,collections
ROOT=pathlib.Path('.')
rows=json.load(open('scope-status.json'))
slim=[]
for row in rows:
 if row['record'] not in ('valid','harness fault'): continue
 p=ROOT/'results'/row['records']; assert '/raw-variants/' in str(p)
 with (gzip.open(p,'rt') if str(p).endswith('.gz') else p.open()) as f: rec=json.load(f)
 assert rec['run']['mode']=='behaviour' and rec['run']['purpose']=='variant'
 stages=[]
 for s in rec['stages']:
  a=s['attempts'][-1]
  stages.append(dict(stage=s['stage'],attempt_count=len(s['attempts']),answers=[z['verbatim'] for c in a['computations'] for q in c['queries'] for z in q['answers']],states=[c['execution_state'] for c in a['computations']],observe=a['observe'],stdout=a['stdout'],stderr=a['stderr'],notes=a.get('notes',[]),posed=a['posed']))
 slim.append(dict(row=row,stages=stages,complete=rec['run']['complete'],incomplete_reason=rec['run']['incomplete_reason'],faults=rec['harness_faults'],notes=rec['notes']))
pathlib.Path('record-evidence.json').write_text(json.dumps(slim,indent=2))
print('records',len(slim),'stages',sum(len(r['stages']) for r in slim),'incomplete',sum(not r['complete'] for r in slim),'faults',sum(bool(r['faults']) for r in slim))
print('stage schema',json.dumps(json.load(open(ROOT/'harnesses/stages.json'))['problems'][0],indent=2))

def norm(s):
 s=re.sub(r'\+\s*(\d)',r'\1',s)
 return re.sub(r'\s+',' ',s).strip()
by=collections.defaultdict(list)
for r in slim:
 signature=(r['row']['variant'],r['row']['instance'],tuple((s['stage'],tuple(norm(z) for z in s['answers']),norm(s['observe']['raw']),tuple(tuple(c['states']) for c in s['states'])) for s in r['stages']))
 by[signature].append(r)
with open('grouped-evidence.txt','w') as out:
 for sig,rr in by.items():
  r=rr[0];out.write('\n'+r['row']['variant']+' '+r['row']['instance']+' '+','.join(z['row']['configuration'] for z in rr)+'\n')
  for s in r['stages']:
   out.write(f"  {s['stage']} {','.join('/'.join(c['states']) for c in s['states'])} A={list(map(norm,s['answers']))} O={norm(s['observe']['raw'])}\n")
   if any('error' in c['states'] for c in s['states']): out.write('    ERROR '+norm(s['stderr'])[:700]+'\n')
print('unique groups',len(by))
