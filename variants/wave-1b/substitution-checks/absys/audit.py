from pathlib import Path
import csv, re, ast, json, collections

ROOT = Path('.')
OUT = Path('variants/wave-1b/substitution-checks/absys')
SUB = ROOT/'variants/wave-1b/substitutions/absys'
# Independently transcribed from set/p01.md ... p16.md, not manifest notes
# or verifier scripts. Python lists mean sequences; tuples mean unbracketed
# members substituted inside a 1969 list prefix.
RULES = {}
def add(v, **kw):
    assert v not in RULES
    RULES[v] = kw
add('P01a-1', zval=-13); add('P01a-2', zval=41)
add('P01b-1', left=[5], sval=[7,8]); add('P01b-2', left=[4,-1,9], sval=[])
add('P01c-1', pfx=(3,4)); add('P01c-2', pfx=(-2,))
for v, a,b,c in [('V1',12,5,2),('V2',20,7,10),('V3',0,1,1)]:
    add('P02-'+v, r1sum=a, r3add=b, r3sum=c)
add('P03a-1', ca=[], cb=[7,-2]); add('P03a-2', ca=[4,4,9], cb=[])
add('P03b-1', cc=[5,6,7]); add('P03b-2', cc=[])
add('P03c-1', ca=[2], cc=[1,2,3]); add('P03c-2', ca=[8,9], cc=[8,9])
add('P03d-1', cb=[2,3], cc=[1,2,3]); add('P03d-2', cb=[1], cc=[1,2,3])
add('P03e-1', ra=[6,-1,6,0]); add('P03e-2', ra=[])
add('P03f-1', rb=[9]); add('P03f-2', rb=[2,7,7,5,1])
add('P04a-1', xval=6); add('P04a-2', xval=-4)
add('P04b-1', xval=0); add('P04b-2', xval='a')
add('P04c-1', sq=['a']*5); add('P04c-2', sq=['a',0,'a'])
add('P04e-1', sq=['a']*7); add('P04e-2', sq=['a','a','a',0])
add('P05a-1', gtk=0, nek=3); add('P05a-2', gtk=2, nek=1)
add('P05b-1', gtk=2); add('P05b-2', gtk=3)
add('P05c-1', xeq2=2, xeq3=3); add('P05c-2', xeq2=0, xeq3=1)
add('P06a-2', nk1=0, xk2=5); add('P06b-1', xk1=4, nk2=4)
add('P06c-1', nk1=8, xk2=3)
add('P06d-1', s1v=[5,3,5,8,1], s2v=[1,5]); add('P06d-2', s1v=[2,4], s2v=[4,2,9])
add('P06e1-1', who='SMITH'); add('P06e1-2', who='C101')
add('P06e2-1', who='BROWN'); add('P06e2-2', who='C301')
add('P07a-1', r1sum=-4, r2sum=6, r3val=10); add('P07a-2', r1sum=20, r2sum=20, r3val=-5)
add('P07b-1', bsum=3, bdiff=-9); add('P07b-2', bsum=10, bdiff=3)
add('P07c-1', csum=-6); add('P07c-2', csum=0)
add('P07d-1', uval=-3, vval=12); add('P07d-2', uval=0, vval=0)
add('P07e-1', uval=5, vval=-35); add('P07e-2', uval=0, vval=4)
add('P07f-1', fsum1=-3, fsum2=4); add('P07f-2', fsum1=7, fsum2=7)
add('P07g-1', gsq=0); add('P07g-2', gsq=50)
add('P08a-1', pfx=(-8,)); add('P08a-2', pfx=(3,4))
add('P08c-1', rs=[7,-3,7], r1p=[], r1r=[]); add('P08c-2', rs=[5], r1p=[], r1r=[])
add('P09a-1', ra=[4,-4]); add('P09a-2', ra=[0,0,9,1])
add('P09b-1', ak1=5, ak2=5, bk=-2); add('P09b-2', ak1=0, ak2=-1, bk=8)
add('P09c-1', gk=-1); add('P09c-2', gk=4)
add('P09d-1', gk=-5); add('P09d-2', gk=10)
add('P09e-1', ek1=3, ek2=3); add('P09e-2', ek1=1, ek2=2)
add('P10a-1', c1=-4, c2=12, c3=0); add('P10a-2', c1=3, c2=-9, c3=25)
add('P10b-1', dk=3, c1=-4, c2=12, c3=0); add('P10b-2', dk=-1, c1=3, c2=-9, c3=25)
add('P10c-1', c1=6, dk=3, c2=1, c3=-2); add('P10c-2', c1=-5, dk=2, c2=20, c3=4)
add('P10d-1', gtk=5); add('P10d-2', gtk=2)
add('P11c-1', nek=3); add('P11c-2', nek=2)
add('P11d-1', nek=2); add('P11d-2', nek=3)
add('P15a-1', ma=[5], mb=[6,7,8]); add('P15a-2', ma=[7,3], mb=[])
add('P15b-1', bs=[-6], pk=-6); add('P15b-2', bs=[0], pk=0)
add('P15c-1', ga='b', gb='c'); add('P15c-2', ga='a', gb='a')

# Expected uses were read from committed code, including the named variants.
USES = {
'P01a':['z = zval'], 'P01b':['conc(left, s, t)','s = sval'], 'P01c':['x = [pfx&x]'],
'P02a':['u + v = r1sum','u + r3add = r3sum'],
'P02b':['u + v = r1sum','u + r3add = r3sum'],
'P02c':['u + v = r1sum','u + r3add = r3sum'],
'P03a':['conc(ca, cb, c)'], 'P03b':['conc(a, b, cc)'],
'P03c':['conc(ca, b, cc)'], 'P03d':['conc(a, cb, cc)'],
'P03e':['rev(ra, b)'], 'P03f':['rev(a, rb)'],
'P04a':['loop(x) or x = xval'], 'P04b':['x = xval or loop(x)'],
'P04c':['alist(sq)'], 'P04e':['alist(sq)'],
'P05a':['gt(x, gtk)','ne(x, nek)'], 'P05b':['gt(x, gtk)'],
'P05c':['x = xeq2','x = xeq3'],
'P06a':['not(x = nk1)','x = xk2'], 'P06b':['x = xk1','not(x = nk2)'],
'P06c':['not(x = nk1)','x = xk2'], 'P06d':['setdiff(s1v, s2v, d)'],
'P06e1':['nonmajor(who)'], 'P06e2':['nonmajor(who)'],
'P07a':['x + y + z = r1sum','y + z = r2sum','z = r3val'],
'P07b':['x + y = bsum','x - y = bdiff'], 'P07c':['x + y = csum'],
'P07d':['u = uval','v = vval'], 'P07e':['u = uval','v = vval'],
'P07f':['x + y = fsum1','x + y = fsum2'], 'P07g':['x * x = gsq'],
'P08a':['b = [pfx&c]'], 'P08c':['rev(rs, b)','p = r1p r = r1r'],
'P09a':['rev(ra, b)'], 'P09b':['x = ak1','x = ak2','y = bk'],
'P09c':['gen(gk, s)'], 'P09d':['genu(gk, s)'],
'P09e':['x = y + ek1','y = x - ek2'],
'P10a':['bv1 = c1','bv2 = bv1 + c2','bv3 = c3'],
'P10b':['e = dk * r','bv1 = c1','bv2 = bv1 + c2','bv3 = c3'],
'P10c':['bv1 = c1','dv1 = dk * bv1','bv2 = bv1 + c2','bv3 = c3'],
'P10d':['gt(x, gtk)'], 'P11c':['not(x = nek)'], 'P11d':['not(x = nek)'],
'P12a':['u = acc1 or u = acc2'], 'P12b':['u = acc1'],
'P12c':['u = acc1'], 'P12d':['u = acc1'],
'P15a1':['merge(ma, mb, m)'], 'P15a2':['merge(ma, mb, m)'],
'P15b':['merge(z, bs, m)','position(pk, m, i)'],
'P15b2':['merge(bs, z, m)','position(pk, m, i)'], 'P15c':['grant(ga, gb, g)'],
}

def expected(row, n):
    v=row['variant']
    if v in RULES: return RULES[v]
    if v.startswith('P12'):
        return {
            'P12a-1':dict(acc1=[],acc2=['r']+['l']*(n-1)),
            'P12a-2':dict(acc1=['l']*(n//2)+['r']*(n//2),acc2=['r','r']),
            'P12b-1':dict(acc1=['l','r']),
            'P12b-2':dict(acc1=['r']*(n+1)),
            'P12c-1':dict(acc1=['r']*(n-1)+['l']),
            'P12c-2':dict(acc1=['r']*(n-1)),
            'P12d-1':dict(acc1=['l']*(n-1)+['r']),
            'P12d-2':dict(acc1=['l']*(n-1)),
        }[v]
    if v=='P16d-1': return dict(dk2=0,dk3=n-1)
    if v=='P16d-2': return dict(dk2=4,dk3=3)
    raise ValueError('Unmapped substituted variant '+v)

READS=set()
def read(path):
    READS.add(str(path));return path.read_text()

def block(text):
    lines=text.splitlines(keepends=True)
    inside=False; values={}; shape=[]; names=[]
    for line in lines:
        if 'CONSTANTS BEGIN' in line:
            assert not inside;inside=True;shape.append(line);continue
        if 'CONSTANTS END' in line:
            assert inside;inside=False;shape.append(line);continue
        if inside and line.strip() and not line.lstrip().startswith('%'):
            m=re.fullmatch(r'(\s*([A-Za-z_]\w*)\s*=\s*)(.*?)(\s*(?:%[^\n]*)?\n?)',line)
            assert m, repr(line)
            prefix,name,value,suffix=m.groups()
            assert name not in values
            values[name]=value; names.append(name);shape.append(prefix+'<VALUE>'+suffix)
        else:shape.append(line)
    assert not inside
    return values,names,shape

def decode(v, prefix=False):
    v=v.strip()
    if prefix:
        return tuple(decode(x) for x in v.split(';'))
    if re.fullmatch(r'-?\d+',v): return int(v)
    if re.fullmatch(r"'[^']*'",v): return ast.literal_eval(v)
    if v.startswith('[') and v.endswith(']'):
        body=v[1:-1].strip()
        return [] if not body else [decode(x) for x in re.split('[;,]',body)]
    raise ValueError('Unexpected value syntax: '+v)

def code(text):
    return '\n'.join(l.split('%',1)[0].rstrip() for l in text.splitlines())

def stage(text,k):
    m=re.search(r'^\s*% STAGE '+str(k)+r'\s*\n(.*?)(?=^\s*% STAGE |\Z)',text,re.M|re.S)
    assert m, ('missing stage',k)
    return code(m[1]).strip()

def cannot(row,text,values,n):
    v=row['variant'];sp=row['subproblem'];c=code(text)
    if v in ['P06a-1','P06b-2','P06c-2']:
        assert Path(row['program']).suffix=='.abs'
        assert set(values)==({'xk1','nk2'} if sp=='P06b' else {'nk1','xk2'})
        for use in USES[sp]:assert use in c
        val={'P06a-1':-3,'P06b-2':-1,'P06c-2':-2}[v]
        return 'unclear',f'Block has the required value slots ({val}), but permitted independent sources do not establish that 1990 notation rejects negative integer literals; verifier\'s reported parser result was not independently checked (running the system is forbidden).'
    if sp in ['P11a','P11b']:
        assert {k:decode(values[k]) for k in ['pk1','pk2','pk3']}==dict(pk1=1,pk2=2,pk3=3)
        assert set(values)=={'pk1','pk2','pk3','gelo'}
        assert 'not(x = gelo)' in stage(text,1)
        assert 'gelo being the one value of pick\'s facts below k' in text
        k={'P11a-1':3,'P11a-2':4,'P11b-1':1,'P11b-2':3}[v]
        below=[i for i in [1,2,3] if i<k]
        assert len(below)!=1
        return 'correct',f'k={k} leaves {len(below)} pick facts below it; gelo is explicitly encoded as the one such fact, so this encoding has no value. Facts and stage expression verified.'
    if row['problem']=='P13':
        m=-7 if v=='P13-V1' else -n;end=m+n-1
        assert n in [100,1000,10000,100000]
        if sp in ['P13e','P13f']:
            assert not values and 'CONSTANTS BEGIN' not in text
            assert 'upto(n, [], s)' in stage(text,1)
            assert 'q = 0 w = a' in c and 'upto(q1, [q&a], w)' in c
            return 'correct',f'No constants block; upto(n, [], s) and its definition fix 1..n. Variant needs {m}..{end} at n={n}.'
        assert set(values)=={'rk'} and 'range(rk, n, s)' in stage(text,1)
        return 'correct',f'Only rk is a constant; range(rk, n, s) fixes upper endpoint n={n}. Variant needs range({m}, {end}, s).'
    if row['problem']=='P14':
        assert set(values)==({'inc1','inc2','inc4','inc6'} if sp=='P14c' else {'inc1','inc2','inc4'})
        if sp=='P14b':assert "run([inc1;inc2;['read';r1];inc4;['read';r2]], 0)" in stage(text,1)
        else:
            assert "[['read';r1]&t3]" in stage(text,3)
            assert "[['read';r2]&t5]" in stage(text,5)
            if sp=='P14c':assert "[['read';r3]&t7]" in stage(text,7)
        pos='1,5' if v=='P14-V1' else '2,3'
        if sp=='P14c':pos+=',6' if v=='P14-V1' else ',7'
        return 'correct',f'READ positions are fixed outside the block (3,5'+(',7' if sp=='P14c' else '')+f'); variant requires {pos}. INC slots cannot replace the existing READ messages.'
    if sp=='P15d':
        assert set(values)=={'rq1','rq2','rl3'}
        assert 'request(rq1,' in stage(text,1) and 'request(rq2,' in stage(text,2) and 'release(rl3,' in stage(text,3)
        return 'correct','Only requester/releaser atoms are constants; request,request,release is fixed in stage text. Variant requires '+('request,release,request.' if v=='P15d-1' else 'request,request,request.')
    if sp=='P16a':
        assert n in [100,1000,10000] and set(values)=={'xjk'}
        assert stage(text,2)==f'x{n//2} = xjk'
        target=f'x{n} = -3' if v=='P16a-1' else 'x1 = 17'
        return 'correct',f'Stage 2 fixes x{n//2} = xjk; target unknown is outside block. Variant requires {target}.'
    if sp=='P16b':
        assert set(values)=={'bk'} and stage(text,3)=='x1 = bk'
        assert stage(text,2)==f'total = x1 + x{n//4+1} + x{n//2+1} + x{3*n//4+1} + x{n+1}'
        return 'correct','Stage 3 is x1 = bk, with target fixed outside block; variant requires total = '+('0.' if v=='P16b-1' else '1.')
    if sp=='P16c':
        assert set(values)=={'ck2','ck3'}
        assert stage(text,2)=='x1 = ck2' and stage(text,3)=='y1 = ck3'
        target=f'x{n} = 0 and y{n} = -5' if v=='P16c-1' else f'x1 = -9 and y{n//2} = 0'
        return 'correct',f'Only values for fixed x1 and y1 targets are in block; variant requires {target}.'
    if sp=='P16d2':
        assert not values and 'CONSTANTS BEGIN' not in text
        assert stage(text,2)==f'x{n} = x1'
        target=f'x{n} = y{n}' if v=='P16d2-1' else f'x{n} = x2'
        return 'correct',f'No constants block; final stage fixes x{n} = x1. Variant requires {target}.'
    raise ValueError('Unmapped cannot substitute '+v)

rows=list(csv.DictReader(read(SUB/'manifest.tsv').splitlines(),delimiter='\t'))
variant_text={i:read(OUT/'set'/f'p{i:02}.md') for i in range(1,17)}
stages=json.loads(read(ROOT/'harnesses/stages.json'))
instances={i['id']:i['parameters'] for p in stages['problems'] for s in p['subproblems'] for i in s['instances']}
results=[]; evidence=[]
for rownum,row in enumerate(rows,2):
    errs=[];text=read(ROOT/row['program']);values,names,shape=block(text)
    assert row['instance'] in instances,row['instance']
    n=instances[row['instance']].get('n')
    assert row['variant'] in variant_text[int(row['problem'][1:])]
    if row['status']=='substituted':
        subtext=read(SUB/row['substituted']);new,newnames,newshape=block(subtext)
        rule=expected(row,n)
        if names!=newnames:errs.append('constant names/order changed')
        if shape!=newshape:errs.append('non-value text, formatting, or stage tags changed')
        for k in rule:
            if k not in values:errs.append('missing original slot '+k)
        for k,old in values.items():
            want=rule[k] if k in rule else decode(old,k=='pfx')
            if k not in new:errs.append('missing '+k);continue
            try:got=decode(new[k],k=='pfx')
            except ValueError as ex:errs.append(str(ex));continue
            if type(got)!=type(want) or got!=want:
                errs.append(f'{k}: expected {want!r}, got {got!r}')
        c=code(text)
        if row['subproblem']=='P16d':
            assert stage(text,2)=='x1 = dk2' and stage(text,3)==f'x{n} = dk3'
        else:
            for use in USES[row['subproblem']]:assert use in c,(row['program'],use)
        verdict='wrong' if errs else 'correct'
        detail='; '.join(errs) if errs else '; '.join(f'{k}={new[k]}' for k in rule)+('; n='+str(n) if n else '')+'; all other entries, names, tags and order preserved.'
    else:
        assert row['status']=='cannot substitute'
        assert not row['substituted']
        verdict,detail=cannot(row,text,values,n)
    results.append({k:row[k] for k in ['variant','configuration','instance','program','status']}|dict(verdict=verdict,note=detail))
    evidence.append(dict(manifest_line=rownum,variant=row['variant'],program=row['program'],verdict=verdict))
with (OUT/'check.tsv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=['variant','configuration','instance','program','status','verdict','note'],delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(results)
(OUT/'audit.reads.json').write_text(json.dumps(sorted(READS),indent=2)+'\n')
print('Rows',len(results),'variants',len({x['variant'] for x in rows}),'committed files',len({x['program'] for x in rows}),'substituted files',len({x['substituted'] for x in rows if x['substituted']}))
print('Counts',collections.Counter((x['status'],x['verdict']) for x in results))
for x in results:
    if x['verdict']=='wrong':print(x)
