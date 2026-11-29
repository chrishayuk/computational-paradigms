import json, re
d = json.load(open('results/swi-prolog/classes-wave-1b/A/parts/swi-prolog-P01-P08/swi-prolog.json'))['outcomes']
seen = {}
for o in d:
    if o['semantic'] == 'none reported': continue
    r = o['reasoning'][:150]
    k = (o['variant'][:5], o['program'].split('/')[-1], o['stage'], o['reading'], o['semantic'], o['representation'], ','.join(o['execution_state']), re.sub(r'\s+',' ', r))
    seen.setdefault(k, set()).add(o['configuration'])
for k, v in seen.items():
    print(' | '.join(map(str, k)), '|', ','.join(sorted(v)))
