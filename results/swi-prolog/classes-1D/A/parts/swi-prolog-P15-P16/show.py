import sys,csv
R='~/cp-roles/classifier-1D-A/'
path=sys.argv[1]
rows=list(csv.reader(open(R+'results/swi-prolog/tokens/'+path+'.tokens.tsv'),delimiter='\t'))[1:]
by={}
for i,l,t in rows: by.setdefault(int(l),[]).append((int(i),t))
for l in sorted(by):
    toks=by[l]
    print(f"L{l} [{toks[0][0]}-{toks[-1][0]}] "+' '.join(f"{i}:{t}" for i,t in toks))
print("TOTAL",len(rows))
