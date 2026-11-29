import json,sys
d=json.load(open('digest.json'))
for e in d:
    if e['variant']==sys.argv[1] and e['configuration']==sys.argv[2] and (len(sys.argv)<4 or e['instance']==sys.argv[3]):
        for s in e['stages']:
            print(s['stage'], json.dumps(s, indent=1)[:3000])
