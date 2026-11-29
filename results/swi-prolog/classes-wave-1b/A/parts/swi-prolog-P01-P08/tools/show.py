import json, sys
d = json.load(open('results/swi-prolog/classes-wave-1b/A/parts/swi-prolog-P01-P08/tools/extract.json'))
pref = sys.argv[1]
for e in d:
    l = e['line']
    if not l['variant'].startswith(pref): continue
    print('##', l['variant'], l['configuration'], e['instance'], e['program'].split('/')[-1], l['ruling'], l['record'], 'faults=%s' % (e['faults'] or ''))
    for s in e['stages']:
        for c in s['comps']:
            for q in c['q']:
                ans = ' | '.join(a.strip().replace('\n', ' ') for a in q['answers'])
                print('  s%d %s n=%d [%s] %s susp=%s: %s%s' % (s['stage'], s['posed'], s['nattempts'], ','.join(c['states']), q['ended_by'], c['susp'], ans[:600], (' ERR=' + c['err'][:200].replace('\n',' ')) if c['err'] else ''))
        if s['stdout']: print('    stdout:', s['stdout'][:200].replace('\n',' '))
