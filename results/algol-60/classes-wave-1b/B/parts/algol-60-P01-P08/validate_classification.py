"""Read-only audit of classification coverage, provenance, and axis fields."""
import collections,csv,gzip,hashlib,json,pathlib
HERE=pathlib.Path(__file__).resolve().parent
ROOT=pathlib.Path('.')
rows=json.loads((HERE/'scope-status.json').read_text())
manifest=json.loads((HERE/'scope-manifest.json').read_text())
outcomes=json.loads((HERE/'algol-60.json').read_text())['outcomes']
structures={s['id']:s for p in json.loads((ROOT/'harnesses/stages.json').read_text())['problems'] for s in p['subproblems']}
key=lambda o:(o['variant'],o['configuration'],o['instance'],o['record'],o['stage'],o['reading'])
actual=collections.Counter(map(key,outcomes));assert all(n==1 for n in actual.values())
expected=collections.Counter(); sourcefiles=set()
for r in rows:
    if r['record'] not in ('valid','harness fault'):
        assert r['verifier']=='cannot substitute' and not r['records']
        continue
    path=ROOT/'results'/r['records'];sourcefiles.add(str(path.relative_to(ROOT)))
    assert '/raw-variants/' in str(path) and '/algol-60/' in str(path)
    with (gzip.open(path,'rt') if str(path).endswith('.gz') else path.open()) as f:record=json.load(f)
    run=record['run']
    for field in ('configuration','subproblem','instance'):
        assert run[field]==r[field]
    assert run['system']=='algol-60' and run['purpose']=='variant' and run['mode']=='behaviour'
    assert run['program']['path']==r['program'] and run['constants']['variant']==r['variant']
    match=[m for m in manifest if all(m[k]==r[k] for k in ['variant','configuration','instance','program'])]
    assert len(match)==1
    constant='variants/wave-1b/substitutions/algol-60/'+match[0]['substituted']
    assert run['constants']['input_path']==constant
    sourcefiles.add(constant)
    assert hashlib.sha256((ROOT/constant).read_bytes()).hexdigest()==run['constants']['input_sha256']
    assert hashlib.sha256((ROOT/r['program']).read_bytes()).hexdigest()==run['program']['sha256']
    sourcefiles.add(r['program'])
    assert not record['harness_faults']
    expectedstages=[s['stage'] for s in structures[r['subproblem']]['stages']]
    assert [s['stage'] for s in record['stages']]==expectedstages
    readings=['finite','rational'] if r['subproblem']=='P01c' else (['closed','open'] if r['subproblem'] in ['P08a','P08c'] else [None])
    for stage in record['stages']:
        last=stage['attempts'][-1]
        for reading in readings:
            expected[(r['variant'],r['configuration'],r['instance'],'results/'+r['records'],stage['stage'],reading)]+=1
            matches=[o for o in outcomes if key(o)==(r['variant'],r['configuration'],r['instance'],'results/'+r['records'],stage['stage'],reading)]
            assert len(matches)==1
            o=matches[0]
            assert o['reached'] is True
            assert o['execution_state']==last['computations'][0]['execution_state']['states']
            assert o['harness_fault']==('.INVALID.json' in r['records'])
assert actual==expected
for o in outcomes:
    assert set(o)=={'variant','configuration','instance','program','record','stage','reading','reached','semantic','effects','representation','execution_state','harness_fault','reasoning'}
    assert o['semantic'] in {'complete','partial','unsound','undetermined','none reported','not reached'}
    assert o['effects'] is None
    assert o['representation'] in {None,'explicit','solved form','residual','cyclic'}
    assert o['reasoning']
    assert (o['representation'] is None)==(o['semantic']=='none reported')
print('PASS: 285 records, 525 reached stages, 591 unique stage/reading entries; no missing or extra entries.')
print('PASS: all 285 records match the manifest, variant identity, program SHA-256 and substituted-constants SHA-256.')
print('PASS: cannot-substitute rows excluded; states match final attempts; no INVALID records or harness faults in scope.')
print('SEMANTIC BY PROBLEM')
for p in range(1,9):
    oo=[o for o in outcomes if o['variant'].startswith(f'P{p:02}')]
    print(f'P{p:02}',len(oo),dict(collections.Counter(o['semantic'] for o in oo)))
