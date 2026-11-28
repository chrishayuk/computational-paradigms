import csv, collections
T='~/cp-roles/classifier-1D-A/results/python/tokens/'
TEXTS=['core/P13a','core/P13b','core/P13c','core/P13d','core/P13e','core/P13f','core/P14a','core/P14b','core/P14c',
 'extended/P13a','extended/P13b','extended/P13c','extended/P13d','extended/P14a','extended/P14b','extended/P14c',
 'stdlib-concurrency/P14a','stdlib-concurrency/P14b','stdlib-concurrency/P14c']
LAYOUT={'<INDENT>','<DEDENT>','<NEWLINE>'}
def load(t):
    rows=list(csv.reader(open(T+t+'.py.tokens.tsv',encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE))[1:]
    return [(int(i),int(l),tok) for i,l,tok in rows]
def linekeys(rows):
    d=collections.OrderedDict()
    for i,l,tok in rows:
        if tok in LAYOUT: continue
        d.setdefault(l,[]).append(tok)
    return {l:' '.join(v) for l,v in d.items()}
if __name__=='__main__':
    seen=collections.OrderedDict()
    for t in TEXTS:
        for l,k in linekeys(load(t)).items():
            seen.setdefault(k,[]).append(t.replace('stdlib-concurrency','sc').replace('extended','ext')+':'+str(l))
    for k,v in seen.items(): print(len(v), '|', k, '|', ' '.join(v[:3]))
