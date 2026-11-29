import json,sys,gzip
p='./'+sys.argv[1]
d=json.load(gzip.open(p,'rt') if p.endswith('.gz') else open(p))
for st in d['stages']:
    if len(sys.argv)>2 and str(st['stage'])!=sys.argv[2]: continue
    for a in st['attempts']:
        print('== stage',st['stage'],'attempt',a['attempt'])
        print('STDOUT:',a['stdout'][:4000]); print('STDERR:',a['stderr'][:1500]); print('NOTES:',a.get('notes')); print('SAFETY:',a.get('safety_limit'), a.get('computations',[{}])[0].get('execution_state'))
print('FAULTS',d['harness_faults'],'NOTES',d['notes'])
