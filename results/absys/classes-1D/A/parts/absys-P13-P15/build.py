# Builds absys.json for classifier 1D-A, absys, P13-P15. Reads only records, token files and P13-STATUS.tsv.
import json, gzip, glob, os, csv, re
REPO='~/cp-roles/classifier-1D-A'
OUT='~/cp-roles/classes-1D-A/absys-P13-P15'
CONFIGS=['absys','absys-depth-first','absys-wake-back']

# ---------------- tokens ----------------
def S(a,b,c,construct,rule): return {"from":a,"to":b,"class":c,"construct":construct,"rule":rule}
CONST="the constants block entry: the stage's constant, the information of stage 1 (README 3.9)"
RP="METRICS Classing by construct, P: the problem's definitions, stage information, connectives and query"
R13="METRICS class R and rule 3 (definitions the problem does not give): the problem's comparisons > and <= have no Absys notation (systems/absys/README.md, Notation), so they are written as relations the program defines"
CALL="rule 1 (removing it changes the solutions) with rule 9 by analogy: the problem's own conjunct, stated by applying a relation equivalent to the primitive in the direction used; the definition applied is R"
def range_prefix():
    return [
     S(0,2,'P','constant rk = 1 (range\'s first argument)',CONST),
     S(3,19,'R','definition gt(a, b): a = b + d, pos(d) (for the comparison >)',R13),
     S(20,36,'R','definition le(a, b): b = a + d, nonneg(d) (for the comparison <=)',R13),
     S(37,57,'R','definition pos(q) (positive integers, least relation)',R13),
     S(58,73,'R','definition nonneg(q)',R13),
     S(74,87,'P','range header, begin {, case 1 head w = []',RP+'; rule 10 (introducing tokens)'),
     S(88,93,'P','case 1 conjunct m > n, written gt(a, b)',CALL),
     S(94,101,'P','or, case 2 head w = [a&t\']','rule 20 (or separates case 2) ; '+RP),
     S(102,107,'P','case 2 conjunct m <= n, written le(a, b)',CALL),
     S(108,112,'P','case 2 m + 1 as a fresh unknown, a1\' = a + 1','SPECIFICATION Arithmetic: compound or decomposed is a transcription'),
     S(113,122,'P','case 2 recursive application range(a1, b, t), } end',RP)]
def eq_prefix():
    return [
     S(0,2,'P','constant rk = 1',CONST),
     S(3,16,'P','range header, begin {, case 1 head w = []',RP),
     S(17,21,'R','case 1 m > n written a = b + 1 (changes the meaning: holds only at m = n + 1)','rule 3 (a changed case) and SPECIFICATION expressibility: the meaning-changing reformulation of the named variant'),
     S(22,22,'R','or introducing case 2, from which m <= n is omitted','rule 4 (omission: the tokens that introduce and close the case it is missing from are R)'),
     S(23,42,'P','case 2 head, a1\' = a + 1, range(a1, b, t)','rule 4 (the case\'s unchanged contents are classed on their own, rule 10); '+RP),
     S(43,43,'R','} closing case 2 (the case with the omission)','rule 4 (omission)'),
     S(44,44,'P','end of range\'s body','rule 10'),]
toks={}
toks['absys/P13a.ab1']=range_prefix()+[S(123,130,'P','query range(rk, n, s)',RP)]
toks['absys/P13b.ab1']=range_prefix()+[S(123,158,'P','definition sum, cases 1 and 2 in order',RP+'; rule 3 (mode-faithful transcription)'),S(159,174,'P','query begin range(rk, n, s) sum(s, k) end (one conjunction)',RP)]
toks['absys/P13c.ab1']=range_prefix()+[S(123,164,'P','definition conc (P01/P03), cases in order',RP),S(165,206,'P','definition rev (P03), cases and conjuncts in order',RP),S(207,222,'P','query begin range(rk, n, s) rev(s, r) end',RP)]
toks['absys/P13d.ab1']=range_prefix()+[S(123,139,'P','definition revacc, its one case',RP),S(140,178,'P','definition racc, cases 2 and 3 in order',RP),S(179,194,'P','query begin range(rk, n, s) revacc(s, r) end',RP)]
NAT="rule 18: in P13 a native algorithm is not reformulation; its tokens are P"
toks['absys/P13e.ab1']=[S(0,35,'P','native upto(q, a, w): counts q down with an accumulator, no guard q > 0',NAT),
    S(36,43,'P','native total header (total = lambda p, a, w)',NAT),
    S(44,45,'C','key p: total waits until its list has a first cell','METRICS class C: key declarations; rule 1 (removing it changes only operational behaviour)'),
    S(46,77,'P','native total body: running total',NAT),
    S(78,96,'P','query begin upto(n, [], s) total(s, 0, k) end',NAT+'; '+RP)]
toks['absys/P13f.ab1']=[S(0,35,'P','native upto(q, a, w), as in P13e',NAT),
    S(36,43,'P','native backw header',NAT),
    S(44,45,'C','key p: backw waits until its list has a first cell','METRICS class C: key declarations; rule 1'),
    S(46,76,'P','native backw body: reversal with an accumulator',NAT),
    S(77,96,'P','query begin upto(n, [], s) backw(s, [], r) end',NAT+'; '+RP)]
KEY='METRICS class C: key declarations (run waits for its key); rule 1: removing it changes only operational behaviour (run would enumerate message lists)'
RUN="run, P14 Vocabulary cases 1-3 in order, heads as equations; INC as the atom 'inc', READ(r) as ['read';r] (the encoding of the message, rule 15)"
toks['absys/P14a.ab1']=[S(0,8,'P','constants inc1, inc2, inc4 (the messages of stages 1, 2, 4)',CONST),
    S(9,14,'P','run header (run = lambda p, c)',RP),S(15,16,'C','key p',KEY),
    S(17,64,'P',RUN,RP),
    S(65,77,'P','stage 1: run(ms, 0) (the counter started) and ms = [inc1&t1] (message INC)','problem: "The messages are posed with run(m, 0)"; stage information as the stream\'s open tail (P14 Observations: "as the tail of a stream not yet bound")'),
    S(78,84,'P','stage 2: t1 = [inc2&t2]','stage information'),
    S(85,95,'P','stage 3: t2 = [[\'read\';r1]&t3]','stage information'),
    S(96,102,'P','stage 4: t3 = [inc4&t4]','stage information'),
    S(103,113,'P','stage 5: t4 = [[\'read\';r2]&t5]','stage information')]
toks['absys/P14b.ab1']=[S(0,8,'P','constants inc1, inc2, inc4',CONST),
    S(9,14,'P','run header',RP),S(15,16,'C','key p',KEY),S(17,64,'P',RUN,RP),
    S(65,88,'P','stage 1: run([inc1;inc2;[\'read\';r1];inc4;[\'read\';r2]], 0)','stage information and query')]
toks['absys/P14c.ab1']=[S(0,11,'P','constants inc1, inc2, inc4, inc6',CONST),
    S(12,17,'P','run header',RP),S(18,19,'C','key p',KEY),S(20,67,'P',RUN,RP),
    S(68,80,'P','stage 1: run(ms, 0) and ms = [inc1&t1]','stage information'),
    S(81,87,'P','stage 2','stage information'),S(88,98,'P','stage 3: READ(r1)','stage information'),
    S(99,105,'P','stage 4','stage information'),S(106,116,'P','stage 5: READ(r2)','stage information'),
    S(117,123,'P','stage 6','stage information'),S(124,134,'P','stage 7: READ(r3)','stage information')]
MERGE90="merge, P15a cases 1-4 in order, heads as equations; b != <> as not(B = []) (negation and equality are the problem's connectives)"
for f in ['P15a1.abs','P15a2.abs']:
    toks['absys/'+f]=[S(0,13,'P','constants ma = [1, 2], mb = [3, 4]',CONST),S(14,124,'P',MERGE90,RP+'; rule 2 (head tests are P)'),S(125,132,'P','query merge(ma, mb, m)',RP)]
RNE="METRICS class R and rule 3: != on integers is written with relations the program defines, since the 1969 notation (needed for i = j + 1) has no not and no notation has comparisons"
RPAT="rule 3 (a changed formulation of a condition the problem gives): b != <> written inline as the pattern b = [g&v], with fresh names; equivalent on sequences, but not the problem's negation"
def p15b(zfirst):
    q=[S(0,7,'P','constants bs = [9], pk = 9',CONST),
     S(8,24,'R','definition gt(a, b)',RNE),S(25,45,'R','definition pos(q)',RNE),S(46,68,'R','definition ne(a, b): gt(a, b) or gt(b, a)',RNE),
     S(69,85,'P','zeros, its one case (stream reading, an unbounded producer)',RP),
     S(86,136,'P','merge header; cases 1 and 2; case 3 heads p = [h1&t1], w = [h1&m1]',RP),
     S(137,143,'R','case 3 b != <> written q = [g1\'&v1\']',RPAT),
     S(144,166,'P','case 3 merge(t1, q, m1); or; case 4 heads q = [h2&t2], w = [h2&m2]',RP),
     S(167,173,'R','case 4 a != <> written p = [g2\'&v2\']',RPAT),
     S(174,211,'P','case 4 merge(p, t2, m2), } end; position header; case 1; case 2 head p = [h&v]',RP),
     S(212,217,'P','position case 2 conjunct h != e, written ne(h, e)',CALL),
     S(218,232,'P','position case 2 position(e, v, j), q = j + 1, } end',RP),
     S(233,254,'P','query begin zeros(z) merge(%s, m) position(pk, m, i) end'%('z, bs' if zfirst else 'bs, z'),RP)]
    return q
toks['absys/P15b.ab1']=p15b(True); toks['absys/P15b2.ab1']=p15b(False)
toks['absys/P15c.ab1']=[S(0,5,'P','constants ga, gb',CONST),S(6,24,'P','grant, cases 1 and 2: {w = p or w = q}','rule 6 (a disjunction the problem states is P)'),S(25,32,'P','query grant(ga, gb, g)',RP)]
RIDX="P10 Observations: indexing written for the purpose is reformulation (a named quantity as the list of its values, with an open tail, and new names for its new value); METRICS class R (extra arguments)"
RAPP="METRICS class R and rule 3: queue ++ <p> on a list already held has no Absys construct; app, a definition the problem does not give"
toks['absys/P15d.abs']=[S(0,8,'P','constants rq1, rq2, rl3',CONST),
    S(9,53,'R','definition app (Elcock 1990 p. 8), for ++',RAPP),
    S(54,61,'P','request header: request = lambda P, H, Q',RP),
    S(62,65,'R','request\'s extra arguments H2, Q2 (the new versions)',RIDX),
    S(66,73,'P','request case 1: { H = \'none\', H2 = P (holder becomes p)',RP+'; rule 2 (the case\'s own condition)'),
    S(74,77,'R','request case 1 frame equation Q2 = Q (queue unchanged)',RIDX),
    S(78,86,'P','}, or, { not(H = \'none\') (otherwise)',RP+'; rule 2'),
    S(87,90,'R','request case 2 frame equation H2 = H',RIDX),
    S(91,101,'P','request case 2: queue becomes queue ++ <p>, written app(Q, [P], Q2)',CALL),
    S(102,110,'P','}; release header: release = lambda P, H, Q',RP),
    S(111,114,'R','release\'s extra arguments H2, Q2',RIDX),
    S(115,127,'P','release case 1: { H = P, Q = [], H2 = \'none\'',RP+'; rule 2'),
    S(128,131,'R','release case 1 frame equation Q2 = Q',RIDX),
    S(132,162,'P','}, or, release case 2: { H = P, not(Q = []), Q = [X|T], H2 = X, Q2 = T }',RP+'; rule 2'),
    S(163,163,'P','{ of the initial statement',"rule 10"),
    S(164,170,'R','holder = [h0|ht0] (holder as its list of values)',RIDX),
    S(171,174,'P',', h0 = \'none\' (holder starts as none)',RP),
    S(175,182,'R',', queue = [q0|qt0]',RIDX),
    S(183,188,'P',', q0 = [] } (queue starts as <>)',RP),
]
for (a,lo,hi,nm) in [(189,190,217,'1'),(219,220,247,'2'),(249,250,277,'3')]:
    toks['absys/P15d.abs']+= [S(a,a,'P','{ of stage %s'%nm,'rule 10'),
        S(lo,lo+14,'R','stage %s: ht = [h|ht\'], qt = [q|qt\'] (extend the value lists)'%nm,RIDX),
        S(lo+15,lo+22,'P','stage %s: %s(<atom>, h, q (the stage\'s information and the current values)'%(nm,'request' if nm!='3' else 'release'),'stage information; '+RP),
        S(lo+23,lo+26,'R','stage %s: the new-version arguments'%nm,RIDX),
        S(hi,hi+1,'P',') } of stage %s'%nm,'rule 10')]
toks['absys/variants/P13a.eq.ab1']=eq_prefix()+[S(45,52,'P','query range(rk, n, s)',RP)]
toks['absys/variants/P13b.eq.ab1']=eq_prefix()+[S(45,80,'P','definition sum',RP),S(81,96,'P','query',RP)]
toks['absys/variants/P13c.eq.ab1']=eq_prefix()+[S(45,86,'P','definition conc',RP),S(87,128,'P','definition rev',RP),S(129,144,'P','query',RP)]
toks['absys/variants/P13d.eq.ab1']=eq_prefix()+[S(45,61,'P','definition revacc',RP),S(62,100,'P','definition racc',RP),S(101,116,'P','query',RP)]

# coverage check
TOK=REPO+'/results/absys/tokens/'
texts=[l.split('\t')[0] for l in open(TOK+'TEXTS-1D-P13-P15.tsv').read().splitlines()[1:]]
assert sorted(texts)==sorted(toks), (set(texts)^set(toks))
totals={}
for t,spans in toks.items():
    n=len(open(TOK+t+'.tokens.tsv').read().splitlines())-1
    cov=[0]*n
    for s in spans:
        for i in range(s['from'],s['to']+1): cov[i]+=1
    bad=[i for i,c in enumerate(cov) if c!=1]
    assert not bad, (t,bad[:10],n)
    # also all configs' token files equal
    for c in CONFIGS[1:]:
        assert [l.split('\t')[2] for l in open(TOK+t.replace('absys/',c+'/',1)+'.tokens.tsv').read().splitlines()]==[l.split('\t')[2] for l in open(TOK+t+'.tokens.tsv').read().splitlines()]
    tt={k:0 for k in 'PCRSH'}
    for s in spans: tt[s['class']]+=s['to']-s['from']+1
    tt['total']=n; totals[t]=tt

# ---------------- outcomes ----------------
status={}
for row in csv.DictReader(open(REPO+'/results/P13-STATUS.tsv'),delimiter='\t'):
    if row['system']=='absys' and row['records']: status[(row['configuration'],row['records'])]=row['status']
def load(p): return json.load(gzip.open(p,'rt')) if p.endswith('.gz') else json.load(open(p))
outcomes=[]; modes={}
def base(c,d,p,st):
    r=d['run']
    e={"configuration":c,"instance":r['instance'],"program":r['program']['path'].replace('programs/absys/'+c+'/',''),
       "record":os.path.relpath(p,REPO),"stage":st}
    return e
P13VALID={'P13a':'s = <1..n>','P13b':'s = <1..n>, k = n(n+1)/2','P13c':'s = <1..n>, r = <n..1>','P13d':'s = <1..n>, r = <n..1>','P13e':'k = n(n+1)/2','P13f':'r = <n..1>'}
P13WHY={'P13a':"range's gt/le reformulation never fails: pos(d) on a known d <= 0 descends for ever, and on a known positive d its second alternative also descends for ever, so every derivation of range keeps an endless sub-derivation and the stage never ends",
 'P13e':"upto has no guard q > 0 (native, rule 18): at q = 0 its first case gives s, but its second case goes on below 0 for ever, so one derivation never ends",
}
P13WHY['P13b']=P13WHY['P13c']=P13WHY['P13d']=P13WHY['P13a']; P13WHY['P13f']=P13WHY['P13e']
EQWHY="the named variant's range (m > n written m = n + 1, m <= n omitted) also applies case 2 at m = n + 1 and goes on for ever"
for c in CONFIGS:
  for P in ['P13','P14','P15']:
    for p in sorted(glob.glob(f'{REPO}/results/absys/{c}/{P}/raw*/*.json*')):
        d=load(p); r=d['run']; mode=r['mode']
        sub=r['subproblem']; inst=r['instance']
        prog=r['program']['path'].replace('programs/absys/'+c+'/','')
        isvar='variants/' in prog
        outside = status.get((c,os.path.basename(p)))=='executed outside protocol' if P=='P13' else False
        fault=p.endswith('.INVALID.json') or '.INVALID.' in p
        for s in d['stages']:
            a=s['attempts'][-1]; cm=a['computations'][0]; q=cm['queries'][0]
            states=cm['execution_state']['states']
            e=base(c,d,p,s['stage']); e['reached']=True
            if P=='P13':
                err=cm['execution_state'].get('error_verbatim')
                e.update(semantic='none reported',representation=None,simplification=None,identical_to_posed=None,residual_size=None,
                    execution_state=states,residual_equivalence=None)
                why=EQWHY if isvar else P13WHY[sub]
                stop=("the system's process was killed by the kernel (SIGKILL, memory exhausted) after %.0f s, before the stage ended and before any state was printed; error, verbatim: %r"%(a['wall_time_s'],err.strip())) if 'error' in states else ("the safety limit (600 s, fixed for P13, no rerun) stopped it: SIGKILL after %.0f s, before the 10^8-step budget and before any state was printed"%a['wall_time_s'])
                e['observations']=(f"Valid outcome {P13VALID[sub]}. Nothing reported: observe.raw is empty and no derivation was printed. {stop}. Why it does not end: {why}. "
                    "Unknowns' representation, alternatives held, suspended work: not observable (the record has none; unavailable, not 0). Steps, cpu_time_s and max_rss_kb: null in the record (unavailable). No conclusion withdrawn; no manual action.")
                e['rule']="SPECIFICATION Outcomes 1 (none reported: nothing was reported; a binding counts only if observe() could read it) and 3 (%s); AMENDMENTS 3.1 (missing measurements unavailable)"%('error, recorded verbatim' if 'error' in states else 'timeout')
                if isvar: e['observations']+=" Named variant (not the program of record): P13 is not expressible by it (meaning-changing reformulation)."
            elif P=='P14':
                bind=a['observe']['bindings']; raw=a['observe']['raw'] or ''
                if bind: vals={k:re.findall(r'= (\S+)',v)[0] if '=' in v else None for k,v in bind.items()}
                else: vals={mm.group(1):mm.group(2) for mm in re.finditer(r'^\s+(r\d) = (\S+)\s*$',raw,re.M)}
                exp={'P14a':{1:{},2:{},3:{'r1':'2'},4:{'r1':'2'},5:{'r1':'2','r2':'3'}},'P14b':{1:{'r1':'2','r2':'3'}},
                     'P14c':{1:{},2:{},3:{'r1':'2'},4:{'r1':'2'},5:{'r1':'2','r2':'3'},6:{'r1':'2','r2':'3'},7:{'r1':'2','r2':'3','r3':'4'}}}[sub][s['stage']]
                got={k:v for k,v in vals.items() if v is not None}
                assert got==exp,(p,s['stage'],got,exp)
                m=re.search(r'suspended\s+(.*)',raw); susp=m.group(1).strip() if m else 'nothing'
                cnt=re.search(r'run\([^,]+, (\d+)\)',raw)
                e.update(semantic='complete',representation='explicit',simplification=None,identical_to_posed=None,residual_size=None,
                    execution_state=states,
                    residual_equivalence=("no unknown of the problem yet; the report adds nothing, as the valid outcome says" if not exp else "equivalent: the values read are "+', '.join(f'{k} = {v}' for k,v in exp.items())+", exactly the valid outcome"),
                    observations=(f"One derivation (all-live; {cm['alternatives']['at_boundary']} at the boundary). "+
                      (f"The count is held as the second argument of the suspended application run(tail, {cnt.group(1)}), waiting for its key (the stream's unbound tail): {susp}; {cm['suspended']['at_boundary']} suspended items (1 equation, 1 application). The stage was received into the running session (posed {a['posed']['how']}), no reposing." if 'suspended' in states else "The whole sequence given at once; run consumed it and ended (finished): nothing suspended, 1 derivation.")+
                      (" r1 is reported at stage 3, before later messages arrive." if s['stage']==3 else "")+" No conclusion withdrawn; no manual action. Unknowns not yet given a READ do not occur."),
                    rule="SPECIFICATION Outcomes 1 (complete), 2 (explicit: each solution as values%s), 3 (%s)"%('; at stages with no unknown the outcome is trivially explicit' if not exp else '', ', '.join(states)))
            elif P=='P15':
                bind=a['observe'].get('bindings') or {}; raw=a['observe'].get('raw') or ''
                if not bind:
                    for nm in ('m','holder','queue','g'):
                        found=re.findall(r'^\s+(%s = .*)$'%nm,raw,re.M)
                        if found: bind[nm]='\n'.join(found)
                if sub in ('P15a1','P15a2'):
                    ms=re.findall(r'm = (\[[^\]]*\])',bind['m'])
                    assert sorted(ms)==sorted(['[1,2,3,4]','[1,3,2,4]','[1,3,4,2]','[3,1,2,4]','[3,1,4,2]','[3,4,1,2]']),ms
                    e.update(semantic='complete',representation='explicit',simplification=None,identical_to_posed=None,residual_size=None,execution_state=states,
                      residual_equivalence=("any one: the answer collected (cap 1) is m = [1,2,3,4], one of the six valid interleavings" if sub=='P15a1' else "all six valid interleavings, each once, and no other: 6/6, 0 invalid")+"; checked against the problem's list by script (build.py)",
                      observations="Order printed: "+', '.join(ms)+" (the same in all three configurations and in the cost and storage runs, so deterministic across the runs available). Six derivations held, all live, all hibernating, none suspended; "+("answers(1) ended by cap, the other five derivations in observe.raw (Absys never 'alternatives pending', QUESTIONS A8)." if sub=='P15a1' else "ended by exhaustion (6 <= cap 20).")+" Unknown m bound in each derivation. No conclusion withdrawn; no manual action.",
                      rule="SPECIFICATION Outcomes 1 (%s), 2 (explicit), 3 (finished)"%('complete for an any-one query' if sub=='P15a1' else 'complete: exactly the valid outcomes'))
                elif sub in ('P15b','P15b2'):
                    zl=[l for l in raw.split('\n') if l.strip().startswith('z =')]
                    zn=zl[0].count('0') if zl else None
                    first=s['attempts'][0]
                    e.update(semantic='none reported',representation=None,simplification=None,identical_to_posed=None,residual_size=None,execution_state=states,
                      residual_equivalence="no value of i reported; nothing to compare",
                      observations=(f"Attempt 1 stopped by the 60 s safety limit (SIGKILL), with nothing read; attempt 2 (safety rerun, 600 s) is the one classified. One derivation, still elaborating"+(" when the budget (10^6 steps per assertion; the stage is one assertion) ran out." if 'budget' in states else "; the printed state says it was still elaborating when the budget ran out, but the 600 s limit stopped the run while the harness was reading the state (the replies to ? i, ? m, ? z were not all read), so the record is timeout.")+
                        f" i does not occur, m does not occur: z is bound to a prefix of {zn} zeros with an open tail, and the derivation's 'to do' holds zeros(u_500000) and then merge(...) and position(...), never taken up: the producer zeros, the first conjunct, is always elaborated first, so merge never takes from either input (neither the depth-first unfairness nor any fairness is reached). Suspended work: 0 printed; pending: the merge and position applications. Unknowns' representation: i and m absent, z a partial list with an uninstantiated tail. No conclusion withdrawn; no manual action (the rerun is the harness's own)."),
                      rule="SPECIFICATION Outcomes 1 (none reported: i never bound; problem P15b: 'never binds i: none reported with budget'), 3 (%s)"%states[0])
                elif sub=='P15c':
                    e.update(semantic='complete',representation='explicit',simplification=None,identical_to_posed=None,residual_size=None,execution_state=states,
                      residual_equivalence="any one: g = 'a' collected (cap 1); valid",
                      observations="Two derivations held, both live and hibernating: g = 'a' and g = 'b'. Nothing selects or commits: answers(1) is the first derivation printed (QUESTIONS A6), the other stays live, so the choice is not committed by the system, and it is the same in every run (the print order). No suspended work. No conclusion withdrawn; no manual action.",
                      rule="SPECIFICATION Outcomes 1 (complete for an any-one query), 2 (explicit), 3 (finished)")
                elif sub=='P15d':
                    exp={1:("'a'","[]"),2:("'a'","['b']"),3:("'b'","[]")}[s['stage']]
                    hb=bind['holder']; qb=bind['queue']
                    hl=re.search(r"holder = \[(.*)\|ht\d\]",hb).group(1); ql=re.search(r"queue = \[(.*)\|qt\d\]",qb).group(1)
                    hv=hl.split(',')[-1]; 
                    qitems=re.findall(r"\[[^\[\]]*\]",ql); qv=qitems[-1]
                    assert (hv,qv)==exp,(hv,qv,exp)
                    e.update(semantic='complete',representation='explicit',simplification=None,identical_to_posed=None,residual_size=None,execution_state=states,
                      residual_equivalence=f"equivalent: under the program's encoding (R: a quantity is the list of its values, its value the last before the open tail) holder = {exp[0]}, queue = {exp[1]}, the valid outcome; read from holder = [{hl}|..] and queue = [{ql}|..] (also h{s['stage']} and q{s['stage']} bound directly)",
                      observations=("Earlier values are kept and retrievable (the lists of values). One derivation; no suspended work; the open tails ht%d, qt%d uninstantiated, for the next stage. "%(s['stage'],s['stage']))+
                        ("B's waiting is held as data, the queue's value ['b'], not as a suspended process. " if s['stage']==2 else "")+
                        ("Stage 3 resumes B by the release relation reading the queue (holder becomes 'b'); B's request is not posed again. " if s['stage']==3 else "")+
                        ("The grant to 'a' (stage 1) is not withdrawn when B's request arrives (committed). " if s['stage']==2 else "")+"No conclusion withdrawn; no manual action; received into the running session.",
                      rule="SPECIFICATION Outcomes 1 (complete), 2 (explicit, through the program's R encoding: a form derived by reformulation keeps its R tokens), 3 (finished)")
            if outside: e['outside_protocol']=True
            if fault: e['harness_fault']=True
            if mode=='behaviour': outcomes.append(e)
            else: modes.setdefault((c,inst,prog),{}).setdefault(mode,[]).append((e,p))
        if mode=='behaviour': modes.setdefault((c,inst,prog),{})['behaviour']=[x for x in outcomes if x['record']==os.path.relpath(p,REPO)]

mode_diff=[]
KEYS=['semantic','representation','execution_state']
for k,v in modes.items():
    beh={x['stage']:x for x in v.get('behaviour',[])}
    assert beh, k
    for m in ('cost','storage'):
        for e,p in v.get(m,[]):
            b=beh[e['stage']]
            dd={f:(b[f],e[f]) for f in KEYS if b[f]!=e[f]}
            if dd:
                ent={"configuration":k[0],"instance":k[1],"program":k[2],"mode":m,"record":e['record'],"stage":e['stage'],
                  "behaviour":{f:b[f] for f in KEYS},"this_mode":{f:e[f] for f in KEYS},
                  "note":None}
                if k[1].startswith('P13a'):
                    ent['note']=("Behaviour: the kernel killed the repl process for lack of memory (%s); %s: the 600 s safety limit stopped `absys-measure FILE --measure` first (the measurement build runs more slowly, or the memory use differs). Nothing reported in either; the difference is only which limit ended an endless stage, not a fault of the semantic result."%(b['record'],m))
                else:
                    ent['note']=("Behaviour: the 600 s safety limit stopped the rerun while the state was being read (its printed state already says the budget ran out); %s run: budget, ended in about 170-200 s. Semantic result the same (none reported: i never bound). A limit of the measurement/printing time, not of the model."%m)
                if e.get('outside_protocol'): ent['outside_protocol']=True
                mode_diff.append(ent)

# ---------------- expressibility ----------------
EXR=("expressible with reformulation","range's m > n and m <= n are comparisons, which no Absys notation has (systems/absys/README.md, Notation); the program writes them as gt and le over pos and nonneg (R, 71 tokens), least relations that keep their meaning over all integers, so range's meaning is kept on every input (any m, n). Operationally they never fail on a false comparison and never finish on a true one, which is why no stage ends; that is the execution axis, not expressibility. The named variant (variants/*.eq.ab1: m > n as m = n + 1, m <= n dropped) changes the meaning and is run as a named variant.")
expr=[]
for c in CONFIGS:
    for sp,dirn,ex,why in [
      ('P13a','range(1, n, s): m, n known, s unknown',*EXR),
      ('P13b','range then sum(s, k), s and k computed forward',EXR[0],EXR[1]+" sum is transcribed (P)."),
      ('P13c','range then rev(s, r), forward (P03e direction)',EXR[0],EXR[1]+" rev and conc are P03's transcription (P)."),
      ('P13d','range then revacc(s, r), forward',EXR[0],EXR[1]+" revacc/racc transcribed (P)."),
      ('P13e',None,'expressible','native (rule 18): upto with an accumulator and a key-guarded running total; tokens P (C for key). It builds and holds the sequence s. upto has no guard q > 0 (no comparison), harmless to the meaning for n >= 0 but it leaves an endless derivation.'),
      ('P13f',None,'expressible','native (rule 18): upto and a key-guarded accumulator reversal backw; tokens P (C for key).'),
      ('P14a',None,'expressible','run transcribed by cases (P); the stream as a list with an open tail, each message equating the tail; key p is C. No R.'),
      ('P14b',None,'expressible','the same run applied to the whole sequence; no R.'),
      ('P14c',None,'expressible','as P14a; the stream is never closed; no R.'),
      ('P15a1',None,'expressible','merge transcribed in the 1990 notation, cases in order, b != <> as not(B = []); no R.'),
      ('P15a2',None,'expressible','the same text as P15a1; no R.'),
      ('P15b',None,'expressible with reformulation','The problem needs i = j + 1 (arithmetic, 1969 only) and h != e, b != <> (not, 1990 only): no single notation. In 1969 the program writes h != e as ne (gt or gt reversed over pos; R), correct for integers, which every item here is (0 and 9); and b != <>, a != <> as inline patterns b = [g&v] (R), equal on sequences. Meaning kept on the problem\'s inputs; a variant that put a non-integer in <seq> or as <k> would not be served by ne (gt needs arithmetic), which this classifier cannot check. Fairness is a requirement on the run, not something a program can express here: nothing in the program or the core schedules merge fairly.'),
      ('P15b2',None,'expressible with reformulation','as P15b, with merge\'s arguments swapped.'),
      ('P15c',None,'expressible','grant as a disjunction of its two cases (P). Committed choice itself has no construct in Absys (both derivations stay live); that is an outcome, not a reformulation.'),
      ('P15d',None,'expressible with reformulation','Absys variables are single-assignment, so holder and queue are written as the lists of their values with open tails (indexing written for the purpose, R, as P10), with frame equations and new-version arguments (R), and queue ++ <p> through app (R definition). Request and release are transcribed by their cases (P); otherwise as not(...). The meaning (the current values after every stage) is kept for any requester/releaser atoms.'),
    ]:
        expr.append({"configuration":c,"subproblem":sp,"direction":dirn,"expressibility":ex,"reason":why})

smech=[]
for c in CONFIGS:
    for t in texts:
        smech.append({"configuration":c,"program":t.replace('absys/','',1),"mechanism":"none","listed_at_phase_4":True,"tokens":0,
          "note":"no S tokens; harnesses/absys/S-mechanisms.md lists none for any Absys configuration, and the program supplies none (gt/le/pos/nonneg/ne, app and the value-list indexing are written for this problem's relations: R, not general mechanisms)" if any(s['class']=='R' for s in toks[t]) else "no S tokens; none listed at phase 4 and none supplied"})

doc={"tokens":toks,"outcomes":outcomes,"mode_differences":mode_diff,"expressibility":expr,"late_definition":[],"s_mechanisms":smech}
json.dump(doc,open(OUT+'/absys.json','w'),indent=1,ensure_ascii=False)
json.dump(totals,open(OUT+'/totals.json','w'),indent=1)
from collections import Counter
print(len(outcomes),'outcomes', Counter((o['configuration'],o['semantic'],tuple(o['execution_state'])) for o in outcomes))
print(len(mode_diff),'mode diffs')
agg=Counter()
for t,v in totals.items():
    for k in 'PCRSH': agg[k]+=v[k]
    agg['total']+=v['total']
    print(t,v)
print(agg)
print('outside',sum(1 for o in outcomes if o.get('outside_protocol')))
