import json,re
d=json.load(open('digest.json'))
def norm(s):
    if s is None: return s
    s=re.sub(r'\+\s+(\d)',r'\1',s); s=re.sub(r'-\s+(\d)',r'-\1',s); s=re.sub(r'\s+',' ',s); s=re.sub(r' ([,)\]])',r'\1',s); s=re.sub(r' \[/',r'[/',s)
    return s.strip()
def sig(e):
    out=[]
    for s in e['stages']:
        for c in s['comps']:
            out.append((s['stage'],c['id'],tuple(norm(a) for a in c['answers']),tuple(c['states']),c['error'],norm(s['observe'])))
    return out
groups={}
for e in d: groups.setdefault((e['variant'],e['instance']),{})[e['configuration']]=e
lines=[]
for (v,i),g in groups.items():
    base=g.get('report') or list(g.values())[0]
    lines.append(f"##### {v} {i}  confs={list(g)}  faults={[ (c,g[c]['harness_faults']) for c in g if g[c]['harness_faults']]}")
    bs=sig(base)
    for st in bs:
        lines.append(f"  [{base['configuration']}] st{st[0]} {st[1]} ans={list(st[2])} state={list(st[3])} err={st[4]}\n        obs={st[5]}")
    for c,e in g.items():
        if e is base: continue
        s=sig(e)
        if s==bs: lines.append(f"  [{c}] SAME")
        else:
            for st in s:
                lines.append(f"  [{c}] st{st[0]} {st[1]} ans={list(st[2])} state={list(st[3])} err={st[4]}\n        obs={st[5]}")
open('compact.txt','w').write('\n'.join(lines)+'\n')
