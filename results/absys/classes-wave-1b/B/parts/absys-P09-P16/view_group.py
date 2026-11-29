from inspect_records import *
import sys,re
prefix=sys.argv[1]; config=sys.argv[2] if len(sys.argv)>2 else 'absys'
for r in selected:
 if not r['variant'].startswith(prefix) or r['configuration']!=config: continue
 d=read(r)
 print('\nRECORD',r['variant'],r['instance'],r['program'],r['records'],'complete',d['run']['complete'],d['run'].get('incomplete_reason'))
 if d['harness_faults']: print('FAULTS',d['harness_faults'])
 for s in d['stages']:
  a=s['attempts'][-1]; print('STAGE',s['stage'],'ATTEMPTS',len(s['attempts']),'posed',a['posed'],'NOTES',a.get('notes'))
  for c in a['computations']:
   print('COMPUTATION',c['id'],c['execution_state'])
   for q in c['queries']:
    print('QUERY',q['id'],q['ended_by'],'ANSWERS',len(q['answers']))
    for ans in q['answers']: print(ans['verbatim'][:2500])
  print('BINDINGS',str(a['observe']['bindings'])[:3500]); print('RAW',a['observe']['raw'][:5500]);print('STDERR',a['stderr'][:1000]); print('STDOUTTAIL',a['stdout'][-1500:])
 if d['effects']: print('EFFECTS',d['effects'])
