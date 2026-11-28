import json,csv,sys
root='~/cp-roles/classifier-1D-A/results/algol-60/tokens/'
d=json.load(open('tokens.json'))
t=sys.argv[1]
rows=[r for r in csv.reader(open(root+t+'.tokens.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE)][1:]
for s in d[t]:
  txt=' '.join(r[2].replace('̲','') for r in rows[s['from']:s['to']+1])
  print(f"{s['from']}-{s['to']} {s['class']} | {txt[:110]} | {s['construct'][:60]}")
