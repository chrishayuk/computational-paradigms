import csv, sys
from itertools import groupby
ROOT='~/cp-roles/classifier-1D-A/results/python/tokens/'
def lines(text):
    rows=list(csv.reader(open(ROOT+text+'.tokens.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE))[1:]
    return [(int(l),[(int(r[0]),r[2]) for r in g]) for l,g in groupby(rows,key=lambda r:r[1])]
if __name__=='__main__':
    lo=int(sys.argv[2]) if len(sys.argv)>2 else 0
    for l,toks in lines(sys.argv[1]):
        if l>=lo: print(l, '%d-%d'%(toks[0][0],toks[-1][0]), ' '.join(t for _,t in toks))
