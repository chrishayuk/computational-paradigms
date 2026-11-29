import json,gzip,os,re,sys
ROOT='./results/'
def load(path):
    p=ROOT+path
    if not os.path.exists(p) and os.path.exists(p+'.gz'): p+='.gz'
    return json.load(gzip.open(p,'rt')) if p.endswith('.gz') else json.load(open(p))
rows=[l.rstrip('\n').split('\t') for l in open('status.tsv')]
hdr=rows[0]
for r in rows[1:]:
    r=dict(zip(hdr,r))
    if not r['variant'].startswith('P16d') or r['record']!='valid': continue
    d=load(r['records']); n=int(r['instance'].split('.n')[1])
    out=[]
    for st in d['stages']:
        a=st['attempts'][-1]; c=a['computations'][0]; q=c['queries'][0]
        desc='att=%d %s %s n=%d'%(len(st['attempts']),c['execution_state']['states'],q['ended_by'],len(q['answers']))
        if q['answers']:
            v=q['answers'][0]['verbatim']
            mx=re.search(r'Xs = \[(.*?)\]',v,re.S); my=re.search(r'Ys = \[(.*?)\]',v,re.S)
            xs=[t.strip() for t in mx.group(1).split(',')] if mx else None
            ys=[t.strip() for t in my.group(1).split(',')] if my else None
            def summ(l):
                if l is None: return 'NA'
                nums=[t for t in l if re.fullmatch(r'-?\d+',t)]
                return 'len%d nums%d first=%s last=%s'%(len(l),len(nums),l[0],l[-1])
            rest=v[my.end():] if my else v
            kinds={}
            for g in re.findall(r'\n(\w+)\(',rest): kinds[g]=kinds.get(g,0)+1
            for g in re.findall(r'(#=|#\\=|#<|#>)',rest): kinds[g]=kinds.get(g,0)+1
            xsok=None
            if xs and all(re.fullmatch(r'-?\d+',t) for t in xs):
                x0=int(xs[0]); xsok=all(int(t)==x0+i for i,t in enumerate(xs))
            desc+=' X[%s ok=%s] Y[%s] resid=%s tail=%r'%(summ(xs),xsok,summ(ys),kinds,v[-60:])
        if c['execution_state'].get('error_verbatim'): desc+=' ERR '+c['execution_state']['error_verbatim'][:90].replace('\n',' ')
        sa=a.get('safety_limit',{})
        if sa.get('hit'): desc+=' SAFETY'
        out.append('  s%d %s'%(st['stage'],desc))
    print(r['variant'],r['configuration'],r['instance']); print('\n'.join(out))
