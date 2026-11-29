import sys,re
pat=sys.argv[1]
show=False
for line in open('summary.txt'):
    if line.startswith('P0'):
        show=re.match(pat,line) is not None
        if show: print('##',line.split(' verifier')[0])
        continue
    if not show: continue
    s=line.strip()
    if s.startswith(('====','python/','basis:','safety=','alts=0 {} susp={}','query q ended_by=no-enumeration n=0 answers=[]')): continue
    if s=='' or ('held[' in s and s.endswith('= []')) or (s.startswith('main.') and s.endswith('= []')) : continue
    if s.startswith('complete=True incomplete_reason=None faults=[] notes=[]'): continue
    s=s.replace('budget_exh=False ','').replace('posed=incremental/configuration','').replace('posed=fresh/first-stage','').replace('err= ','')
    print('  '+s[:700])
