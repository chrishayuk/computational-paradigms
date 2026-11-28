"""Class the tokens of every text of TEXTS-1D-P15-P16.tsv by construct (METRICS.md).
The token files are read as given (never re-tokenised).  Each text is cut into
clauses at the depth-0 '.' tokens; a clause into its head (with ':-') and its
depth-0 body goals; each goal is classed by its construct, with the
separator before it (rule 20).  Wrappers (freeze/2, when/2, once/1) are classed
C, and the goal inside them on its own (rule 10)."""
import csv,json,sys,os
R='~/cp-roles/classifier-1D-A/'
HERE=os.path.dirname(os.path.abspath(__file__))

CONSTS={'merge_first','merge_second','position_of','first_request','second_request','requests','releases','xj_value','x1_value','y1_value','xn_value'}
H_CALLS={'h_param','h_count','h_held','h_wait','h_candidate','emit','h_commitment'}
R_DEFS={('pairs',3),('succ_chain',2)}   # rule 5: the argument carrying the previous element, added for determinism

def load(path):
    rows=list(csv.reader(open(R+'results/swi-prolog/tokens/'+path+'.tokens.tsv'),delimiter='\t'))[1:]
    return [r[2] for r in rows]

def clauses(toks):
    out=[];start=0;depth=0
    for i,t in enumerate(toks):
        if t in '([{': depth+=1
        elif t in ')]}': depth-=1
        elif t=='.' and depth==0:
            out.append((start,i)); start=i+1
    assert start==len(toks),(start,len(toks))
    return out

def split_depth0(toks,a,b,sep=','):
    """indices of depth-0 separators in toks[a..b] inclusive"""
    d=0;idx=[]
    for i in range(a,b+1):
        t=toks[i]
        if t in '([{': d+=1
        elif t in ')]}': d-=1
        elif t==sep and d==0: idx.append(i)
    return idx

def arity(toks,a,b):
    # toks[a] functor, toks[a+1]=='(' ... toks[b]==')'
    if a+1>b or toks[a+1]!='(': return 0
    return len(split_depth0(toks,a+2,b-1))+1

def find_close(toks,i):
    d=0
    for j in range(i,len(toks)):
        if toks[j] in '([{': d+=1
        elif toks[j] in ')]}':
            d-=1
            if d==0: return j
    raise ValueError

spans=[]
def add(a,b,c,con,rule):
    if a>b: return
    spans.append({'from':a,'to':b,'class':c,'construct':con,'rule':rule})

def goal(toks,a,b,ctx,cfg):
    """class goal toks[a..b] (a may be a separator ',' or ';' or '->', which takes the goal's class)"""
    s=a
    while toks[a] in (',',';','->') : a+=1
    f=toks[a]
    ar=arity(toks,a,b) if a+1<=b and toks[a+1]=='(' else 0
    if f in ('freeze','when','once'):
        op=a+1; cl=b
        assert toks[cl]==')',(toks[a:b+1])
        if f=='once':
            inner_a=op+1
            add(s,op,'C',f'once/1: commitment to the first solution of the goal inside','METRICS C (commitment beyond the definition, rule 2); rule 10 for the goal inside')
            goal(toks,inner_a,cl-1,ctx,cfg)
            add(cl,cl,'C','once/1: closing',"rule 10")
        else:
            seps=split_depth0(toks,op+1,cl-1)
            last=seps[-1]
            what='freeze/2: the goal waits until its variable is bound' if f=='freeze' else 'when/2: the goal waits until its condition holds'
            add(s,last-1,'C',what+' (the call and its condition)','METRICS C: coroutine and freeze calls, delay declarations; rule 10')
            goal(toks,last,cl-1,ctx,cfg)
            add(cl,cl,'C',what+' (closing)','rule 10')
        return
    if f in H_CALLS:
        add(s,b,'H',f'{f}/{ar}: harness call','harness README 12 (H predicates); METRICS H')
        return
    if f=='nonvar':
        add(s,b,'C','nonvar/1: mode test choosing the direction of the evaluation','rule 1 and rule 2: a guard beyond the case\'s own head that only orders or avoids an instantiation error (C); by analogy rule 19 would call it R')
        return
    if f=='!':
        add(s,b,'C','cut committing to the direction chosen by nonvar/1','METRICS C (cuts); rule 2 (a red cut is C)')
        return
    if (f,ar) in R_DEFS:
        add(s,b,'R',f'call of {f}/{ar}, the definition with the carried previous element','rule 5 (an extra argument added for determinism/efficiency is R)')
        return
    if f in ('memberchk',) and ctx=='stage':
        add(s,b,'P','memberchk/2 reading this stage\'s constant (the stage\'s information)','rule 1 (removing it changes the solutions); rule 9 (memberchk/2 built-in, library(lists), listed)')
        return
    # default: problem
    if f=='(' :
        con='if-then-else on the case condition (the problem\'s "if ... otherwise" cases)' if ctx=='def' else 'conjunction'
        add(s,b,'P',con,'rule 2 and rule 3 (case dispatch on the problem\'s condition is P); rule 10')
        return
    if toks[a+1:a+2]==['('] and f[0].islower():
        lib={'nth1','last','length','reverse','append','memberchk','retractall','assertz','dif','is'}
        con=f'goal {f}/{ar}'
        rule='rule 1 (P: the problem\'s relation, information or query)'
        if f in ('nth1','last','length','reverse','append','memberchk'): rule+='; rule 9/12: built-in of library(lists), listed under external mechanisms'
        if f=='dif': rule='rule 1: the problem\'s disequality, by dif/2 (rule 9: built-in equivalent in the directions used; coroutines extension, listed)'
        if f in ('retractall','assertz'): rule='P15d: "q becomes e" by these replacements is a transcription (problem file); core database built-ins'
        if f in ('successor','sum') and ctx=='stage': con=f'goal {f}/{ar}: posing the relation'
        add(s,b,'P',con,rule)
        return
    # expression goal: X = Y, X is E, X #= E, X \= Y
    ops=[t for t in toks[a:b+1] if t in ('=','is','#','\\','=:=')]
    con='goal: '+(' '.join(toks[a:min(b+1,a+4)]))+(' ...' if b-a>3 else '')
    rule='rule 1 (equality/arithmetic connective of the problem, P); rule 8 (evaluation in the direction used)'
    if '\\' in ops: rule='rule 2 (the problem\'s guard, b /= <> or h /= e); rule 9 (\\=/2 is equivalent where both places are known, as they always are here)'
    if '#' in ops: rule='rule 1: the problem\'s arithmetic relation, as a clpfd constraint (library(clpfd), listed under external mechanisms; rule 12)'
    add(s,b,'P',con,rule)

def classify(path,cfg):
    toks=load(path); spans.clear()
    for (a,e) in clauses(toks):
        # directive
        if toks[a]==':-':
            d=toks[a+1]
            if d=='table': add(a,e,'C',':- table directive','METRICS C (tabling declarations)')
            elif d=='use_module': add(a,e,'P',':- use_module(library(clpfd)): the library that gives #= its meaning','rule 12 (library outside the core, counted as its tokens and listed under external mechanisms); P since the arithmetic relations it serves are the problem\'s (rule 1)')
            elif d=='dynamic': add(a,e,'P',':- dynamic holder/1, queue/1: the named quantities made replaceable','rule 11 does not apply (holder/1 and queue/1 are defined, so it does not change how an undefined relation behaves); it declares the problem\'s named quantities as replaceable state, rule 1')
            else: raise ValueError(d)
            continue
        f=toks[a]
        neck=None
        d=0
        for i in range(a,e):
            if toks[i] in '([{': d+=1
            elif toks[i] in ')]}': d-=1
            elif toks[i]==':-' and d==0: neck=i;break
        hend=(neck if neck is not None else e-1)
        har=arity(toks,a,hend-1 if neck is not None else hend)
        if f in CONSTS:
            add(a,e,'P',f'constant {f}/{har} (this stage\'s information)','METRICS P (the information of each stage); harness README 2.5')
            continue
        if f=='unknowns':
            add(a,e,'H','unknowns/2 fact','harness README 12 (the whole of each unknowns/2 fact is H)'); continue
        if neck is None and f not in ('stage','query'):
            if (f,har) in R_DEFS:
                add(a,e,'R',f'{f}/{har} fact (definition with the carried previous element)','rule 5 (extra argument added for determinism, as the program says)')
            else:
                add(a,e,'P',f'{f}/{har} fact','rule 1 / rule 3: transcription of the problem\'s definition or of the stage\'s information (rule 6: a set of facts the problem states)')
            continue
        if neck is None:
            add(a,e,'H',f'{f}/{har} fact','harness README 12 (query/2 clause: head, H)'); continue
        if f in ('stage','query'):
            add(a,hend,'H',f'{f}/{har} clause head with :-' if neck else f'{f}/{har} fact','harness README 12 (heads of stage/3 and query/2, with their :-)')
            ctx='stage'
            hc='H'
        else:
            ctx='def'
            if (f,har) in R_DEFS:
                hc='R'; add(a,hend,'R',f'{f}/{har} clause head (definition with the carried previous element)','rule 5 (extra argument added for determinism, as the program says: O\'Keefe idiom so that first-argument indexing keeps it deterministic)')
            else:
                hc='P'; add(a,hend,'P',f'{f}/{har} clause head' if neck else f'{f}/{har} fact','rule 1 / rule 3: transcription of the problem\'s definition or of the stage\'s information')
        if neck is not None:
            seps=split_depth0(toks,neck+1,e-1)
            bounds=[neck+1]+seps
            for k,st in enumerate(bounds):
                en=(seps[k]-1) if k<len(seps) else e-1
                goal(toks,st,en,ctx,cfg)
        add(e,e,hc,'clause terminator (takes the class of the clause)','rule 10 (the tokens that close a construct take its class)')
    return toks,list(spans)

if __name__=='__main__':
    texts=[l.split('\t')[0] for l in open(R+'results/swi-prolog/tokens/TEXTS-1D-P15-P16.tsv').read().splitlines()[1:] if l.strip()]
    allsp={}
    for t in texts:
        toks,sp=classify(t,t.split('/')[0])
        # coverage check
        cov=[0]*len(toks)
        for s in sp:
            for i in range(s['from'],s['to']+1): cov[i]+=1
        assert all(c==1 for c in cov),(t,[i for i,c in enumerate(cov) if c!=1][:10])
        allsp[t]=sp
        if len(sys.argv)>1 and sys.argv[1] in ('-v',t):
            print('=====',t,len(toks))
            for s in sp: print(f"  {s['from']:>4}-{s['to']:<4} {s['class']} {' '.join(toks[s['from']:s['to']+1])[:90]!s:92} | {s['construct'][:60]}")
    json.dump(allsp,open(os.path.join(HERE,'token_spans.json'),'w'),indent=0)
    import collections
    for t,sp in allsp.items():
        c=collections.Counter()
        for s in sp: c[s['class']]+=s['to']-s['from']+1
        print(t,dict(c))
