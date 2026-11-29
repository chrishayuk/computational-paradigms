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
    if s.startswith(('====','python/','basis:','safety=')): continue
    if s.startswith('alts=') and 'susp={}' in s and '0 {}' in s: continue
    if s=='' or 'held[' in s and s.endswith('= []'): continue
    if s.startswith('complete=True incomplete_reason=None faults=[] notes=[]'): continue
    print('  '+s[:600])
