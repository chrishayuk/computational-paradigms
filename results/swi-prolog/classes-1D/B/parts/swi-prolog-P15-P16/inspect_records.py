from pathlib import Path
import json,gzip,collections,csv,re
BASE=Path('~/cp-roles/classifier-1D-B')
OUT=Path('~/cp-roles/classes-1D-B/swi-prolog-P15-P16')
CONFIGS=['plain','tabling','coroutines','constraints','session']
def read_json(f):
 with gzip.open(f,'rt') if f.suffix=='.gz' else f.open() as h:return json.load(h)
def records():
 for c in CONFIGS:
  for p in ['P15','P16']:
   for folder in ['raw','raw-rerun-m2']:
    for f in sorted((BASE/'results/swi-prolog'/c/p/folder).glob('*.json*')):
     yield f,read_json(f)
if __name__=='__main__':
 ds=list(records()); report=[]
 for f,d in ds:
  r=d['run']
  for s in d['stages']:
   for a in s['attempts']:
    c=a['computations'][0]
    report.append(dict(record=str(f.relative_to(BASE)),configuration=r['configuration'],instance=r['instance'],program=Path(r['program']['path']).name,mode=r['mode'],stage=s['stage'],attempt=a['attempt'],states=c['execution_state'],answers=[v['verbatim'] for q in c['queries'] for v in q['answers']],observe_chars=len(a['observe']['raw']),suspended=c['suspended'],restart=c['steps']['restart_cost_source'],steps=c['steps'],faults=d['harness_faults'],notes=a.get('notes'),print=a['print'] if len(a['print'])<100 else '<long>',exit=a['exit']))
 (OUT/'record_inventory.json').write_text(json.dumps(report,indent=2)+'\n')
 print('Read',len(ds),'records;',len(report),'stage attempts.')
 for c in CONFIGS:
  b=[v for v in report if v['configuration']==c and v['mode']=='behaviour']
  print(c,len(b),'behaviour stages',collections.Counter(tuple(v['states']['states']) for v in b))
 print('Storage zero-answer P16 stages:')
 for v in report:
  if v['instance'].startswith('P16') and v['mode']=='storage' and not v['answers'] and v['configuration'] not in ['plain','tabling']:
   print(v['configuration'],v['instance'],v['stage'], 'NOT REACHED' if v['restart'] and 'before stage' in v['restart'] else '',v['states']['states'])
