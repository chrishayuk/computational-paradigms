import json,gzip,sys,os,re
exec(open('compact.py').read().split('W=')[0])
for line in open('lines.tsv'):
    f=line.rstrip('\n').split('\t')
    if not f[2].startswith('P12'): continue
    r=load(f[10])
    for s in r['stages']:
        a=s['attempts'][-1]
        for c in a['computations']:
            for q in c['queries']:
                sv=[]
                for an in q['answers']:
                    m=re.search(r'\n\s+s = (\S+)',an['verbatim'])
                    sv.append((m.group(1) if m else '?')+('' if 'hibernating' in an['verbatim'].split('\n')[0] else '[elab]'))
                print(f[1],f[2],f[4],'att',len(s['attempts']),c['execution_state']['states'],q['cap'],q['ended_by'],len(q['answers']),sv[:5],'safety',a['safety_limit']['hit'],(c['execution_state']['error_verbatim'] or '')[:80].replace('\n',' '), 'FAULT' if r.get('harness_faults') else '', 'alts',c['alternatives']['at_boundary'])
