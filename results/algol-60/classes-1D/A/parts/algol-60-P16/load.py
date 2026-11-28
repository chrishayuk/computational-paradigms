import csv, os
ROOT='~/cp-roles/classifier-1D-A'
TOK=ROOT+'/results/algol-60/tokens'
TEXTS=['report/P16a.alg','report/P16b.alg','report/P16c.alg','report/P16d.alg','report/P16d2.alg',
       'x1/P16a.a60','x1/P16b.a60','x1/P16c.a60','x1/P16d.a60','x1/P16d2.a60']
def load(text):
    rows=list(csv.reader(open(f'{TOK}/{text}.tokens.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE))[1:]
    return [(int(i),int(l),t) for i,l,t in rows]
def lines(toks):
    out={}
    for i,l,t in toks: out.setdefault(l,[]).append((i,t))
    return out
def contexts(toks):
    """assign to each token index its enclosing procedure name (or None), body-aware"""
    ctx=[None]*len(toks)
    n=len(toks); i=0
    while i<n:
        if toks[i][2]=='procedure':
            name=toks[i+1][2]; start=i
            # heading to first ';'
            j=i
            while toks[j][2]!=';': j+=1
            j+=1
            # spec parts: 'value ... ;' and type spec lines until body
            while toks[j][2] in ('value','integer','real','Boolean','boolean') and toks[j+1][2] not in ('array','procedure') :
                # specification part: only if it lists params - assume yes when on spec line
                if toks[j][1]==toks[start][1]+1 or toks[j][2]=='value' or toks[j-1][2]==';' and toks[j][1]==toks[j-1][1]:
                    while toks[j][2]!=';': j+=1
                    j+=1
                else: break
            depth=0; k=j
            while True:
                t=toks[k][2]
                if t=='begin': depth+=1
                elif t=='end': depth-=1
                elif t==';' and depth==0: break
                k+=1
            for m in range(start,k+1): ctx[m]=name
            i=k+1
        else: i+=1
    return ctx
