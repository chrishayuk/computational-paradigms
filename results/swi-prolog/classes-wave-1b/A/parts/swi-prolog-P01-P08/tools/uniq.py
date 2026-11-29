import json, sys, re
d = json.load(open('results/swi-prolog/classes-wave-1b/A/parts/swi-prolog-P01-P08/tools/extract.json'))
def errshort(e):
    if not e: return ''
    m = re.search(r'% term: (.*)', e, re.S)
    t = m.group(1) if m else e
    t = re.sub(r'_\d+', '_', t)
    t = re.sub(r'S_\d+','S',t)
    return t[:160].replace('\n',' ')
keys = {}
for e in d:
    l = e['line']
    prog = e['program'].split('/')[-1]
    for s in e['stages']:
        assert len(s['comps']) == 1
        c = s['comps'][0]
        assert len(c['q']) == 1
        q = c['q'][0]
        k = (l['variant'], e['instance'], prog.replace('.pl',''), s['stage'], ' | '.join(a.strip().replace('\n',' ') for a in q['answers']), q['ended_by'], ','.join(c['states']), errshort(c['err']))
        keys.setdefault(k, []).append(l['configuration'])
pref = sys.argv[1] if len(sys.argv) > 1 else ''
n = 0
for k, v in keys.items():
    if not k[0].startswith(pref): continue
    n += 1
    print('\t'.join(map(str, k)), '\t', ','.join(v))
print(n, file=sys.stderr)
