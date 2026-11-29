from inspect_records import *
import re,collections
manifest=list(csv.DictReader((ROOT/'variants/wave-1b/substitutions/absys/manifest.tsv').open(),delimiter='\t'))
lookup={(m['variant'],m['configuration'],m['instance'],m['program']):m for m in manifest}
for r in selected:
 m=lookup[(r['variant'],r['configuration'],r['instance'],r['program'])]
 p=ROOT/'variants/wave-1b/substitutions/absys'/m['substituted']
 assert p.is_file(),p
 d=read(r)
 assert d['run']['mode']=='behaviour'
 assert d['run']['constants']['variant']==r['variant']
 if r['subproblem']=='P09d':
  a=d['stages'][0]['attempts'][-1]
  print('P09d',r['variant'],r['configuration'],'total',(a['observe']['bindings'] or {}).get('total'),'todo',re.findall(r'^    to do.*$',a['observe']['raw'],re.M)[0][-350:])
 if r['subproblem']=='P10d':
  for s in d['stages'][1:]:
   for a in s['attempts']:
    print('P10d',r['variant'],r['configuration'],'stage',s['stage'],'attempt',a['attempt'],'stdoutlen',len(a['stdout']),'HELP SENTINELS',a['stdout'].count('  .quit      end (or end of input)'),'stdouttail',a['stdout'][-650:])
print('matched records to manifest',len(selected))
print('alternative reading rows',[r for r in selected if 'alternative reading' in r['verifier']])
print('sizes',collections.Counter((r['variant'][:3],r['record']) for r in rows))
