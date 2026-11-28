import json,gzip,collections
from pathlib import Path
ROOT=Path('~/cp-roles/classifier-1D-B')
def records():
 for config in ['absys','absys-depth-first','absys-wake-back']:
  for problem in ['P13','P14','P15']:
   for kind in ['raw','raw-rerun-m2']:
    for p in sorted((ROOT/'results/absys'/config/problem/kind).glob('*json*')):
     with gzip.open(p,'rt') if p.suffix=='.gz' else p.open() as f:d=json.load(f)
     yield p,d
if __name__=='__main__':
 for p,d in records():
  if d['run']['mode']!='behaviour':continue
  print('\nRECORD',str(p.relative_to(ROOT)),d['run']['program']['path'])
  for s in d['stages']:
   a=s['attempts'][-1]; c=a['computations'][0]
   print('stage',s['stage'],'attempts',len(s['attempts']),'states',c['execution_state'],'alts',c['alternatives']['at_boundary'],'susp',c['suspended']['at_boundary'],'notes',a.get('notes'), 'faults',d.get('harness_faults'))
   obs=a['observe']['raw']; print('observe',len(obs),repr(obs[:1600]),'...tail',repr(obs[-500:]) if len(obs)>1600 else '')
