"""Independent coverage/integrity checks; never executes a problem program."""
from pathlib import Path
import csv,json,collections,hashlib,gzip
from inspect_records import BASE,OUT,records

def pointer(x,p):
 for bit in p.lstrip('/').split('/'):
  bit=bit.replace('~1','/').replace('~0','~')
  x=x[int(bit)] if isinstance(x,list) else x[bit]
 return x

def main():
 x=json.loads((OUT/'swi-prolog.json').read_text())
 assert set(x)=={'tokens','outcomes','mode_differences','expressibility','late_definition','s_mechanisms'}
 manifest=list(csv.DictReader((BASE/'results/swi-prolog/tokens/TEXTS-1D-P15-P16.tsv').open(),delimiter='\t'))
 assert set(x['tokens'])=={r['text'] for r in manifest}
 totals=collections.Counter();programs=set()
 for row in manifest:
  p=row['text'];ss=x['tokens'][p];f=BASE/'results/swi-prolog/tokens'/(p+'.tokens.tsv')
  frozen=list(csv.DictReader(f.open(),delimiter='\t'));assert len(frozen)>0
  covered=[]
  for s in ss:
   assert s['class'] in 'PCRSH' and s['rule'] and s['construct']
   assert isinstance(s['from'],int) and s['to']>=s['from']
   covered.extend(range(s['from'],s['to']+1));totals[s['class']]+=s['to']-s['from']+1
  assert covered==list(range(len(frozen))),(p,'coverage')
  for p2 in [p]+row['also the text of'].split():
   programs.add(p2)
   ft=list(csv.DictReader((BASE/'results/swi-prolog/tokens'/(p2+'.tokens.tsv')).open(),delimiter='\t'))
   assert [v['token'] for v in ft]==[v['token'] for v in frozen]
 ds={str(f.relative_to(BASE)):d for f,d in records()}
 keys=collections.Counter((d['run']['configuration'],d['run']['instance'],Path(d['run']['program']['path']).name,d['run']['mode']) for d in ds.values())
 assert all(v==1 for v in keys.values())
 # Every logged job must have exactly one raw record, including INVALID.
 logged=collections.Counter()
 for c in ['plain','tabling','coroutines','constraints','session']:
  for p in ['P15','P16']:
   for line in (BASE/f'results/swi-prolog/logs/1D-{c}-{p}.tsv').read_text().splitlines():
    parts=line.split('\t')
    if len(parts)>=6:logged[(parts[1],parts[2],parts[3],parts[4])]+=1
 assert logged==keys,('log/record discrepancy',logged-keys,keys-logged)
 expected={(path,s['stage'],a['attempt']) for path,d in ds.items() if d['run']['mode']=='behaviour' for s in d['stages'] for a in s['attempts']}
 got=[(e['record'],e['stage'],e['attempt']) for e in x['outcomes']]
 assert len(got)==len(set(got)) and set(got)==expected
 assert {e['configuration']+'/'+e['program'] for e in x['outcomes']}==programs
 refs=0
 def check_refs(obj):
  nonlocal refs
  if isinstance(obj,dict):
   if set(['record','json_pointer','characters','sha256']).issubset(obj):
    text=pointer(ds[obj['record']],obj['json_pointer']);assert len(text)==obj['characters'];assert hashlib.sha256(text.encode()).hexdigest()==obj['sha256'];refs+=1
   for v in obj.values():check_refs(v)
  elif isinstance(obj,list):
   for v in obj:check_refs(v)
 check_refs(x)
 for e in x['outcomes']:
  if not e['reached']:
   assert e['status']=='not reached' and e['semantic'] is None and e['execution_state'] is None and e['stopped_by']
  if e['representation']=='residual':
   assert e['simplification'] in ['reduced','reducible','inconsistency undetected'] and isinstance(e['identical_to_posed'],bool) and e['residual_size'] and e['residual_equivalence'].startswith('Equivalent')
 for e in x['mode_differences']:
  assert e['mode'] in ['cost','storage']
  b=e['behaviour'];m=e['this_mode'];assert m['record']==e['record']
  fields=['reached','semantic','representation','simplification','identical_to_posed','residual_size','execution_state','harness_fault']
  assert any(b.get(k)!=m.get(k) for k in fields)
  if '.INVALID.' in e['record']:assert e['harness_fault'] and m['harness_fault']
 assert len(x['expressibility'])==55 and len({(e['configuration'],e['subproblem']) for e in x['expressibility']})==55
 assert not x['late_definition']
 report=dict(valid_json=True,frozen_texts=len(manifest),program_paths_including_aliases=len(programs),token_total=sum(totals.values()),tokens_by_class={c:totals[c] for c in ['P','C','R','S','H']},logged_jobs=len(logged),raw_records=len(ds),raw_stage_attempts=sum(len(s['attempts']) for d in ds.values() for s in d['stages']),behaviour_stage_entries=len(got),mode_differences=len(x['mode_differences']),long_verbatim_references_verified=refs,expressibility_entries=len(x['expressibility']),missing_or_duplicate_tokens=0,missing_or_duplicate_behaviour_stages=0)
 (OUT/'validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
