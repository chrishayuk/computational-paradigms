from pathlib import Path
import csv, re, collections
R=Path('.')
S=R/'variants/wave-1b/substitutions/swi-prolog'
rows=list(csv.DictReader((S/'manifest.tsv').open(),delimiter='\t'))
def block(s):
 m=re.search(r'^[^\n]*CONSTANTS BEGIN[^\n]*\n(.*?)^[^\n]*CONSTANTS END[^\n]*$',s,re.M|re.S)
 return m.group(1) if m else '(none)'
groups=collections.defaultdict(list)
for p in sorted({r['program'] for r in rows}): groups[(Path(p).name,block((R/p).read_text()))].append(p.split('/')[2])
with Path('original-blocks.txt').open('w') as f:
 for (name,b),cs in groups.items(): f.write(f'\n### {name} ({", ".join(cs)})\n{b}\n')
print('rows',len(rows),'statuses',collections.Counter(r['status'] for r in rows),'original block groups',len(groups))
for (v,n),rs in __import__('itertools').groupby(sorted((r for r in rows if r['status']!='substituted'),key=lambda r:(r['variant'],r['note'])),lambda r:(r['variant'],r['note'])):
 rs=list(rs); print(v,len(rs),n)
