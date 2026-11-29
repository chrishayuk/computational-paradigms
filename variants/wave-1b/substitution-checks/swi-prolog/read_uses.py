from pathlib import Path
exec(Path('inspect.py').read_text().split('groups=')[0])
uses=collections.defaultdict(list)
for p in sorted({r['program'] for r in rows}):
 s=(R/p).read_text()
 # Read every source, report posing clauses and constant lookups for independent review.
 lines=s.splitlines(); out=[]; active=False
 for line in lines:
  if line.startswith(('stage(', 'spawned(', 'query(')): active=True
  if active:
   out.append(line)
   if line.rstrip().endswith('.'): active=False
 uses[(Path(p).name,'\n'.join(out))].append(p.split('/')[2])
with Path('program-uses.txt').open('w') as f:
 for (name,b),cs in uses.items(): f.write(f'\n### {name} ({", ".join(cs)})\n{b}\n')
print(len(uses),'distinct sets of posing clauses')
