import json,re,sys
D=json.load(open('evidence.json'))
def norm(s):
 s=re.sub(r'\[operations[^\]]*\]','',s or '')
 s=re.sub(r'([+-])\s+(\d)',r'\1\2',s)
 return re.sub(r'\s+',' ',s).strip()
for d in D:
 if sys.argv[1] and not d['row'][3].startswith(sys.argv[1]):continue
 print(*d['row'][1:5], 'INVALID' if 'INVALID' in d['row'][10] else '')
 for s in d['stages']:
  cs=[(c['id'],[norm(a['verbatim']) for q in c['queries'] for a in q['answers']],c['execution_state']['states']) for c in s['computations']]
  print(' ',s['stage'],cs,'OBS',norm(s['observe']['raw'] if s['observe'] else None),'ERR',norm(s['stderr'])[:200])
 if d['effects']:print(' LOG',[(e['entry'],e['stage']) for e in d['effects']['log_after_run']])
