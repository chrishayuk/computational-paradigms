"""Read saved observations; solve their simple linear chains, without running Absys."""
import collections
import gzip
import json
import re
from pathlib import Path

def blocks(text):
    return re.split(r'(?=  derivation #)', text)[1:]

def interval(block):
    graph=collections.defaultdict(list)
    def node(s):
        return ('ZERO',int(s)) if re.fullmatch(r'-?[0-9]+',s) else (s,0)
    def edge(left,right,difference):
        graph[left].append((right,difference));graph[right].append((left,-difference))
    for a,b,c in re.findall(r'([\w-]+) \+ ([\w-]+) = ([\w-]+)',block):
        na,va=node(a);nb,vb=node(b);nc,vc=node(c)
        if na=='ZERO': edge(nb,nc,va+vb-vc)
        elif nb=='ZERO': edge(na,nc,va+vb-vc)
        else: raise AssertionError((a,b,c))
    m=re.search(r'^    x = (-?[0-9]+)$',block,re.M)
    if m:edge('ZERO','x',int(m[1]))
    dist={'x':0};q=['x']
    for v in q:
        for w,d in graph[v]:
            new=dist[v]+d
            if w in dist: assert dist[w]==new,(w,new,dist[w])
            else:dist[w]=new;q.append(w)
    if 'ZERO' in dist:return (-dist['ZERO'],-dist['ZERO'])
    pos=re.findall(r'pos\((\w+)\)',block)
    for v in pos:
        if v in dist:return (1-dist[v],None)
    # The unelaborated disjunction is exactly the body of pos(t).
    m=re.search(r'to do\s+(\w+) = 1 or \{pos\(\?\), \? \+ 1 = \1\}',block)
    if m and m[1] in dist:return (1-dist[m[1]],None)
    raise AssertionError(block[:200]+' ... '+block[-250:])

def check(data):
    results=[]
    for r in data:
        if not r['variant'].startswith('P05b'):continue
        k=2 if r['variant']=='P05b-1' else 3
        for s in r['stages']:
            bs=blocks(s['attempts'][-1]['print'])
            ivs=[interval(b) for b in bs]
            assert all(a>=k+1 for a,b in ivs)
            if s['stage']==1:
                finite={a for a,b in ivs if a==b}
                tails=[a for a,b in ivs if b is None]
                assert tails
                tail=min(tails)
                assert set(range(k+1,tail))<=finite,(r['configuration'],tail)
                union=f'all integers >= {k+1}'
            else:
                surviving={v for a,b in ivs for v in (1,2,3) if v>=a and (b is None or v<=b)}
                assert surviving==({3} if k==2 else set())
                # Every live branch still has pick pending, or has already checked it.
                assert all('(hibernating)' in b.splitlines()[0] or 'pick(' in b or '… ' in b for b in bs)
                union=str(sorted(surviving))
            results.append(dict(variant=r['variant'],configuration=r['configuration'],stage=s['stage'],branches=len(bs),singleton_branches=sum(a==b for a,b in ivs),tail_branches=sum(b is None for a,b in ivs),union=union))
    return results

if __name__=='__main__':
    with gzip.open('compact.json.gz','rt') as f:
        data=json.load(f)
    result=check(data)
    Path('frontier-checks.json').write_text(json.dumps(result,indent=2))
    for r in result:print(r)
