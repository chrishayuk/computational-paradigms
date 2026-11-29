from pathlib import Path
import sys,json,re,collections
records=json.loads(Path('records.json').read_text())
problem=sys.argv[1]
groups=collections.defaultdict(list)
for rec in records:
 r,d=rec['row'],rec['data']
 if not r[2].startswith(problem):continue
 ss=[]
 for s in d['stages']:
  a=s['attempts'][-1];b=a['observe']['bindings'] or {}; raw=a['observe']['raw'] or ''
  ss.append({'s':s['stage'],'c':[(c['id'],[([v['verbatim'][:400] for v in q['answers']],q['ended_by']) for q in c['queries']],c['execution_state']['states'],(c['execution_state'].get('error_verbatim') or '').splitlines()[-1:]) for c in a['computations']], 'bindings':{k:v[:200] for k,v in b.items()} if len(b)<15 else {'count':len(b),'first':list(b.items())[:3],'last':list(b.items())[-3:]},'obs':re.sub(r'0x[0-9a-f]+','ADDR',raw[:700]) if problem!='P12' else '', 'effects':a['effects']})
 key=json.dumps(ss,ensure_ascii=False)
 groups[key].append((r[1],r[2],r[4]))
for key,ids in groups.items():
 print('RUNS',ids);print(key)
