from inspect_records import *
import sys,re
for r in selected:
 if not r['variant'].startswith(sys.argv[1]) or (len(sys.argv)>2 and r['configuration']!=sys.argv[2]):continue
 d=read(r); print('\n',r['variant'],r['configuration'],r['instance'],r['program'],'complete',d['run']['complete'],d['run'].get('incomplete_reason'))
 print('faults',d['harness_faults']) if d['harness_faults'] else None
 for s in d['stages']:
  a=s['attempts'][-1]; print('stage',s['stage'],'posed',a['posed']['how'],'attempts',len(s['attempts']),'states',[(c['id'],c['execution_state']['states'],c['execution_state']['error_verbatim']) for c in a['computations']])
  b=a['observe']['bindings']; print('bindings', {k:(v if len(v)<400 else v[:100]+' ... '+v[-100:]) for k,v in (b or {}).items()})
  raw=a['observe']['raw']; ls=[l if len(l)<450 else l[:200]+' ... '+l[-180:] for l in raw.splitlines()]
  print('\n'.join(ls[:20]+(['...']+ls[-6:] if len(ls)>20 else [])))
  for c in a['computations']:
   for q in c['queries']:print('query',c['id'],q['ended_by'],'answers',len(q['answers']))
  print('notes',a.get('notes')) if a.get('notes') else None
 if d['effects']:print('effects',d['effects'])
