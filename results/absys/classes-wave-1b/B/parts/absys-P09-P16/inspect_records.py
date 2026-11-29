import csv,json,gzip,collections,pathlib
ROOT=pathlib.Path('.')
lines=[]
with (ROOT/'results/VARIANT-STATUS.tsv').open() as f:
 for line in f:
  if line.split('\t',1)[0]=='absys': lines.append(line)
fields='system configuration variant subproblem instance program verifier ruling domain record records'.split()
rows=[dict(zip(fields,line.rstrip('\n').split('\t'))) for line in lines]
rows=[r for r in rows if 9<=int(r['variant'][1:3])<=16]
selected=[r for r in rows if r['record'] in ['valid','harness fault']]
def read(r):
 p=ROOT/'results'/r['records']; return json.load(gzip.open(p,'rt') if p.suffix=='.gz' else p.open())
def brief(r):
 d=read(r)
 return {'row':r,'run':{k:d['run'].get(k) for k in ['complete','incomplete_reason','program']},'faults':d['harness_faults'],'effects':d['effects'],'stages':[{'stage':s['stage'],'notes':s.get('notes'),'attempts':[{'posed':a['posed'],'states':[(c['id'],c['execution_state'],[(q['id'],q['ended_by'],len(q['answers'])) for q in c['queries']]) for c in a['computations']],'bindings':a['observe']['bindings'],'rawlen':len(a['observe']['raw']),'printlen':len(a.get('print') or ''),'notes':a.get('notes'),'effects':a['effects']} for a in s['attempts']]} for s in d['stages']]}
if __name__=='__main__':
 import sys
 if len(sys.argv)==1:
  print('All lines',len(rows),'Selected',len(selected),'Excluded',len(rows)-len(selected))
  print(collections.Counter((r['subproblem'],r['record']) for r in rows))
  for r in selected:
   d=read(r)
   print(r['variant'],r['configuration'],r['instance'],'OR' if '/variants/' in r['program'] else '',len(d['stages']),d['run']['complete'],[(s['stage'],[(c['id'],c['execution_state']['states']) for c in s['attempts'][-1]['computations']]) for s in d['stages']])
 else:
  for r in selected:
   if r['variant'].startswith(sys.argv[1]) and (len(sys.argv)<3 or r['configuration']==sys.argv[2]): print(json.dumps(brief(r),ensure_ascii=False))
