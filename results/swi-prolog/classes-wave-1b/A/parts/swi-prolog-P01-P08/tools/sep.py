import json
d = json.load(open('results/swi-prolog/classes-wave-1b/A/parts/swi-prolog-P01-P08/tools/extract.json'))
seen=set()
for e in d:
    for s in e['stages']:
        q = s['comps'][0]['q'][0]
        if q['on'] != 'this-run':
            ans = ' | '.join(a.strip().replace('\n',' ') for a in q['answers'])
            k=(e['line']['variant'], e['program'].split('/')[-1], s['stage'], ans, (s['observe'] or '').replace('\n',' '), ','.join(s['comps'][0]['states']), e['record'].endswith('INVALID.json'))
            if k in seen: continue
            seen.add(k); print(k)
