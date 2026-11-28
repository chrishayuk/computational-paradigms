"""Builds the token classes of batch 1D, P13-P14 (swi-prolog), and checks
that every token of every text is covered exactly once. Writes tokens.json."""
import csv, json, sys
ROOT='~/cp-roles/classifier-1D-A/results/swi-prolog/tokens/'
OUT='~/cp-roles/classes-1D-A/swi-prolog-P13-P14/'
def toks(path):
    rows=list(csv.reader(open(ROOT+path+'.tokens.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE))[1:]
    return [t for _,_,t in rows]

CONST='the information of a stage (a constant of the CONSTANTS block); METRICS class P'
HEADH='harness README s.12: the head of a stage/3, query/2 clause with its :-, and the whole unknowns/2 fact, are H; the clause terminator taken with the head'
HC='h_count/1, the harness counter of problem operations (harness README s.12, METRICS rule 13); its leading comma by rule 20'
HP='h_param/2 harness call (harness README s.12); its leading comma by rule 20'
CASE='transcription of a definition case of the problem file, head and neck (rule 3; rule 2 for the head pattern)'
COND="the case's condition, a comparison connective the problem states (class P)"
ARITH='arithmetic as evaluation in the direction the query uses (rule 8); leading comma by rule 20'
CALL='a conjunct of the case as the problem writes it; leading comma by rule 20'
TERM='clause terminator, with the clause (class of its head)'
READC="reads the stage's constant from the harness's list: removing it changes the solutions (rule 1); memberchk/2 listed as external mechanism (rule 12)"
QRY='the query as the problem poses it (rule 1); leading comma by rule 20'

def S(a,b,c,con,rule): return dict({'from':a,'to':b,'class':c,'construct':con,'rule':rule})

range_spans=lambda o=0:[
 S(5+o,14+o,'P','range case 1: head range(M, N, []) and neck',CASE),
 S(15+o,17+o,'P','range case 1 condition M > N',COND),
 S(18+o,22+o,'H',"h_count('range/1')",HC),
 S(23+o,23+o,'P','range case 1 terminator',TERM),
 S(24+o,36+o,'P','range case 2: head range(M, N, [M|T]) and neck',CASE),
 S(37+o,39+o,'P','range case 2 condition M =< N',COND),
 S(40+o,44+o,'H',"h_count('range/2')",HC),
 S(45+o,50+o,'P','M1 is M + 1 (m + 1)',ARITH),
 S(51+o,59+o,'P','range(M1, N, T)',CALL),
 S(60+o,60+o,'P','range case 2 terminator',TERM)]
konst=[S(0,4,'P','range_start(1): the first argument of range in the query',CONST)]

def stagecl(h0,h1,parts,query):
    return parts
T={}
# P13a
T['constraints/P13a.pl']=konst+range_spans()+[
 S(61,69,'H','unknowns(main, [S])',HEADH),
 S(70,80,'H','stage(1, [S], Cs) :-',HEADH),
 S(81,89,'P','memberchk(range_start(K), Cs)',READC),
 S(90,96,'H','h_param(n, N)',HP),
 S(97,105,'P','range(K, N, S), the query',QRY),
 S(106,106,'H','stage clause terminator',HEADH),
 S(107,113,'H','query(_, _).',HEADH)]
# P13b
T['constraints/P13b.pl']=konst+range_spans()+[
 S(61,68,'P','sum case 1: sum([], 0) and neck',CASE),
 S(69,72,'H',"h_count('sum/1')",HC),
 S(73,73,'P','sum case 1 terminator',TERM),
 S(74,84,'P','sum case 2: head sum([H|T], K) and neck',CASE),
 S(85,88,'H',"h_count('sum/2')",HC),
 S(89,95,'P','sum(T, J)',CALL),
 S(96,101,'P','K is H + J (k = h + j)',ARITH),
 S(102,102,'P','sum case 2 terminator',TERM),
 S(103,113,'H','unknowns(main, [S, K])',HEADH),
 S(114,126,'H','stage(1, [S, K], Cs) :-',HEADH),
 S(127,135,'P','memberchk(range_start(M), Cs)',READC),
 S(136,142,'H','h_param(n, N)',HP),
 S(143,151,'P','range(M, N, S), the query',QRY),
 S(152,158,'P','sum(S, K), the query',QRY),
 S(159,159,'H','stage clause terminator',HEADH),
 S(160,166,'H','query(_, _).',HEADH)]
# P13c
T['constraints/P13c.pl']=konst+range_spans()+[
 S(61,70,'P','conc case 1: conc([], B, B) and neck',CASE),
 S(71,74,'H',"h_count('conc/1')",HC),
 S(75,75,'P','conc case 1 terminator',TERM),
 S(76,92,'P','conc case 2: head conc([H|A], B, [H|C]) and neck',CASE),
 S(93,96,'H',"h_count('conc/2')",HC),
 S(97,105,'P','conc(A, B, C)',CALL),
 S(106,106,'P','conc case 2 terminator',TERM),
 S(107,115,'P','rev case 1: rev([], []) and neck',CASE),
 S(116,119,'H',"h_count('rev/1')",HC),
 S(120,120,'P','rev case 1 terminator',TERM),
 S(121,131,'P','rev case 2: head rev([H|L], R) and neck',CASE),
 S(132,135,'H',"h_count('rev/2')",HC),
 S(136,142,'P','rev(L, Q), first conjunct',CALL),
 S(143,153,'P','conc(Q, [H], R), second conjunct',CALL),
 S(154,154,'P','rev case 2 terminator',TERM),
 S(155,165,'H','unknowns(main, [S, R])',HEADH),
 S(166,178,'H','stage(1, [S, R], Cs) :-',HEADH),
 S(179,187,'P','memberchk(range_start(K), Cs)',READC),
 S(188,194,'H','h_param(n, N)',HP),
 S(195,203,'P','range(K, N, S), the query',QRY),
 S(204,210,'P','rev(S, R), the query',QRY),
 S(211,211,'H','stage clause terminator',HEADH),
 S(212,218,'H','query(_, _).',HEADH)]
# P13d
T['constraints/P13d.pl']=konst+range_spans()+[
 S(61,67,'P','revacc case 1: head revacc(A, B) and neck',CASE),
 S(68,71,'H',"h_count('revacc/1')",HC),
 S(72,81,'P',"racc(A, [], B): the accumulator is the problem's own (P13 defines revacc/racc)",CALL),
 S(82,82,'P','revacc terminator',TERM),
 S(83,92,'P','racc case 2: racc([], B, B) and neck',CASE),
 S(93,96,'H',"h_count('racc/2')",HC),
 S(97,97,'P','racc case 2 terminator',TERM),
 S(98,110,'P','racc case 3: head racc([H|T], C, B) and neck',CASE),
 S(111,114,'H',"h_count('racc/3')",HC),
 S(115,127,'P','racc(T, [H|C], B)',CALL),
 S(128,128,'P','racc case 3 terminator',TERM),
 S(129,139,'H','unknowns(main, [S, R])',HEADH),
 S(140,152,'H','stage(1, [S, R], Cs) :-',HEADH),
 S(153,161,'P','memberchk(range_start(K), Cs)',READC),
 S(162,168,'H','h_param(n, N)',HP),
 S(169,177,'P','range(K, N, S), the query',QRY),
 S(178,184,'P','revacc(S, R), the query',QRY),
 S(185,185,'H','stage clause terminator',HEADH),
 S(186,192,'H','query(_, _).',HEADH)]
NAT='native algorithm of P13e/P13f: not reformulation, its tokens are P (rule 18); a library(lists) predicate, listed under external mechanisms (rules 9, 12); leading comma by rule 20'
for nm,(pred,unk) in {'P13e':('sum_list(S, K): linear left-to-right sum, native','K'),'P13f':('reverse(S, R): accumulator reversal, native','R')}.items():
    T['constraints/%s.pl'%nm]=konst+[
     S(5,13,'H','unknowns(main, [%s])'%unk,HEADH),
     S(14,24,'H','stage(1, [%s], Cs) :-'%unk,HEADH),
     S(25,33,'P','memberchk(range_start(M), Cs)',READC),
     S(34,40,'H','h_param(n, N)',HP),
     S(41,49,'P','numlist(M, N, S): builds <1..n> as a list and holds it, native',NAT),
     S(50,56,'P',pred,NAT),
     S(57,57,'H','stage clause terminator',HEADH),
     S(58,64,'H','query(_, _).',HEADH)]

# P14a / P14c (database counter)
MSG='message(K, inc): the message of stage K (the information of that stage); class P'
DYN="':- dynamic count/1': lets the count be replaced by retractall/assertz; removing it changes only errors (a permission error on modifying a static procedure), so C (rule 1); a dynamic declaration, listed (rule 11), though count/1 has a clause and its undefined behaviour is not at issue"
PROC='the counter implemented as a process holding its count, which the problem file says is a transcription (P14 Vocabulary: "Either is a transcription of the problem (P)")'
def counter_db(o):
    # o = index of ':-' of the dynamic directive
    return [
     S(o,o+5,'C',':- dynamic count/1.',DYN),
     S(o+6,o+10,'P','count(0): the count, 0 at first',PROC),
     S(o+11,o+15,'P','receive(inc) head and neck: the INC case (run case 2), dispatched on the message by its head (rule 2)',PROC+'; rule 2'),
     S(o+16,o+19,'P','count(C): reads the count',PROC),
     S(o+20,o+25,'P','C1 is C + 1 (c + 1)',PROC+'; rule 8'),
     S(o+26,o+33,'P','retractall(count(_)): the old count replaced (retractall/1 outside the ISO core list of the systems file: external mechanism)',PROC+'; rule 12'),
     S(o+34,o+41,'P','assertz(count(C1)): the new count held',PROC),
     S(o+42,o+42,'P','receive(inc) terminator',TERM),
     S(o+43,o+50,'P','receive(read(R)) head and neck: the READ case (run case 3), dispatched by its head (rule 2)',PROC+'; rule 2'),
     S(o+51,o+54,'P','count(C)',PROC),
     S(o+55,o+58,'P','R = C (r = c)',PROC),
     S(o+59,o+59,'P','receive(read(R)) terminator',TERM)]
def stage_msg(h0,neck,k):
    # stage(K, _, Cs) :- memberchk(message(K, M), Cs), receive(M).
    return [S(h0,neck,'H','stage(%d, _, Cs) :-'%k,HEADH),
            S(neck+1,neck+11,'P','memberchk(message(%d, M), Cs): the message of stage %d'%(k,k),READC),
            S(neck+12,neck+16,'P','receive(M): the counter takes the message',QRY),
            S(neck+17,neck+17,'H','stage clause terminator',HEADH)]
def stage_read(h0,neck,k,r):
    return [S(h0,neck,'H','stage(%d, [...%s...], _) :-'%(k,r),HEADH),
            S(neck+1,neck+7,'P','receive(read(%s)): the READ message of stage %d'%(r,k),'the information of the stage, the message READ(r) (rule 1)'),
            S(neck+8,neck+8,'H','stage clause terminator',HEADH)]
msgs=lambda n:[S(7*i,7*i+6,'P','message(%s, inc)'%k,MSG) for i,k in enumerate(n)]
T['constraints/P14a.pl']=msgs([1,2,4])+counter_db(21)+[
 S(81,91,'H','unknowns(main, [R1, R2])',HEADH)]+stage_msg(92,100,1)+stage_msg(118,126,2)+stage_read(144,156,3,'R1')+stage_msg(165,173,4)+stage_read(191,203,5,'R2')+[
 S(212,218,'H','query(_, _).',HEADH)]
T['constraints/P14c.pl']=msgs([1,2,4,6])+counter_db(28)+[
 S(88,100,'H','unknowns(main, [R1, R2, R3])',HEADH)]+stage_msg(101,109,1)+stage_msg(127,135,2)+stage_read(153,167,3,'R1')+stage_msg(176,184,4)+stage_read(202,216,5,'R2')+stage_msg(225,233,6)+stage_read(251,265,7,'R3')+[
 S(274,280,'H','query(_, _).',HEADH)]
# P14b
RUN='transcription of run/2 by its three cases, in the order written (rule 3)'
def p14b(o):
    return [
     S(o,o+7,'P','run case 1: run([], _)',RUN),
     S(o+8,o+18,'P','run case 2: head run([inc|S], C) and neck',RUN+'; rule 2'),
     S(o+19,o+23,'P','C1 is C + 1',RUN+'; rule 8'),
     S(o+24,o+30,'P','run(S, C1)',CALL),
     S(o+31,o+31,'P','run case 2 terminator',TERM),
     S(o+32,o+45,'P','run case 3: head run([read(R)|S], C) and neck',RUN+'; rule 2'),
     S(o+46,o+48,'P','R = C (r = c)',RUN),
     S(o+49,o+55,'P','run(S, C)',CALL),
     S(o+56,o+56,'P','run case 3 terminator',TERM),
     S(o+57,o+67,'H','unknowns(main, [R1, R2])',HEADH),
     S(o+68,o+80,'H','stage(1, [R1, R2], Cs) :-',HEADH),
     S(o+81,o+91,'P','memberchk(message(1, M1), Cs)',READC),
     S(o+92,o+103,'P','memberchk(message(2, M2), Cs)',READC),
     S(o+104,o+115,'P','memberchk(message(4, M4), Cs)',READC),
     S(o+116,o+138,'P','run([M1, M2, read(R1), M4, read(R2)], 0): the query run(m, 0)',QRY),
     S(o+139,o+139,'H','stage clause terminator',HEADH),
     S(o+140,o+146,'H','query(_, _).',HEADH)]
T['constraints/P14b.pl']=msgs([1,2,4])+p14b(21)
# engine variants
ENG='engine calls are C (METRICS, class C: "engine and thread calls")'
def engine(o,nst):
    # o = index of 'counter' head
    sp=[
     S(o,o+4,'P','counter(C) :- the counter as a process holding its count C',PROC),
     S(o+5,o+8,'C','engine_fetch(M): takes the next message',ENG),
     S(o+9,o+19,'P','take(M, C, C1, Reply): the step the message makes',PROC+'; rule 20 for the comma'),
     S(o+20,o+24,'C','engine_yield(Reply): answers and suspends until the next message',ENG+'; rule 20 for the comma'),
     S(o+25,o+29,'P','counter(C1): the process continues with the new count (run(s, c + 1) / run(s, c))',PROC+'; rule 20 for the comma'),
     S(o+30,o+30,'P','counter terminator',TERM),
     S(o+31,o+37,'P','take(inc, C, C1, ...: the INC case (run case 2), message, count before and after',PROC+'; rule 2'),
     S(o+38,o+39,'R',', C1) reply argument of the INC case: an argument the problem does not give (INC has no answer), needed only because each engine_post/3 takes an answer',"rule 3/4: an argument the problem does not give"),
     S(o+40,o+41,'P',') :- closing the head of take(inc ...) and its neck',CASE),
     S(o+42,o+46,'P','C1 is C + 1',PROC+'; rule 8'),
     S(o+47,o+47,'P','take(inc) terminator',TERM),
     S(o+48,o+58,'P','take(read, C, C, C): the READ case (run case 3): the count unchanged, the reply r = c',PROC+'; rule 2'),
     S(o+59,o+64,'C',':- dynamic counter_engine/1.','a dynamic declaration that makes counter_engine/1 fail, not err, before it is asserted: C, listed (rule 11)'),
     S(o+65,o+66,'C','start_counter :- (a definition that starts the engine: control)',ENG+'; rule 10'),
     S(o+67,o+70,'C','engine_create(_, ',ENG+'; rule 10: the call\'s own tokens'),
     S(o+71,o+74,'P','counter(0): the counter, 0 at first (the goal inside engine_create/3)',PROC+'; rule 10: the nested construct classed on its own'),
     S(o+75,o+77,'C',', E): the engine handle',ENG+'; rule 10'),
     S(o+78,o+85,'C',', assertz(counter_engine(E)): the engine handle kept in the database between stages','keeps the process reachable between stages, removing it changes only which engine is reached (errors): C (rule 1), with the engine calls'),
     S(o+86,o+86,'C','start_counter terminator',TERM),
     S(o+87,o+91,'P','receive(inc) :- the INC message, dispatched by its head',PROC+'; rule 2'),
     S(o+92,o+95,'C','counter_engine(E): finds the engine','engine plumbing, C (with the engine calls; rule 1)'),
     S(o+96,o+104,'C','engine_post(E, inc, _): sends INC to the process',ENG),
     S(o+105,o+105,'P','receive(inc) terminator',TERM),
     S(o+106,o+113,'P','receive(read(R)) :- the READ message, dispatched by its head',PROC+'; rule 2'),
     S(o+114,o+117,'C','counter_engine(E)','engine plumbing, C (rule 1)'),
     S(o+118,o+126,'C','engine_post(E, read, R): sends READ and binds r to the answer, the count','engine call: C; it also gives r its value, so it changes both meaning and operation, which rule 2 classes C'),
     S(o+127,o+127,'P','receive(read(R)) terminator',TERM)]
    return sp
e=engine(21,5)
# P14a-engine after engine block: unknowns at 149
T['session/P14a-engine.pl']=msgs([1,2,4])+e+[
 S(149,159,'H','unknowns(main, [R1, R2])',HEADH),
 S(160,168,'H','stage(1, _, Cs) :-',HEADH),
 S(169,169,'C','start_counter: starts the counter process at stage 1','engine creation (C); the comma after it goes with the next goal (rule 20)'),
 S(170,181,'P','memberchk(message(1, M), Cs)',READC),
 S(182,186,'P','receive(M)',QRY),
 S(187,187,'H','stage clause terminator',HEADH)]+stage_msg(188,196,2)+stage_read(214,226,3,'R1')+stage_msg(235,243,4)+stage_read(261,273,5,'R2')+[
 S(282,288,'H','query(_, _).',HEADH)]
e=engine(28,7)
T['session/P14c-engine.pl']=msgs([1,2,4,6])+e+[
 S(156,168,'H','unknowns(main, [R1, R2, R3])',HEADH),
 S(169,177,'H','stage(1, _, Cs) :-',HEADH),
 S(178,178,'C','start_counter: starts the counter process at stage 1','engine creation (C); the comma after it goes with the next goal (rule 20)'),
 S(179,190,'P','memberchk(message(1, M), Cs)',READC),
 S(191,195,'P','receive(M)',QRY),
 S(196,196,'H','stage clause terminator',HEADH)]+stage_msg(197,205,2)+stage_read(223,237,3,'R1')+stage_msg(246,254,4)+stage_read(272,286,5,'R2')+stage_msg(295,303,6)+stage_read(321,335,7,'R3')+[
 S(344,350,'H','query(_, _).',HEADH)]

# tabling: the constraints text with a table directive inserted
TAB='a tabling declaration: C (METRICS class C, "tabling declarations")'
def shifted(base, at, length, label):
    out=[]
    for s in base:
        s=dict(s)
        if s['from']>=at: s['from']+=length; s['to']+=length
        out.append(s)
    out.append(S(at,at+length-1,'C',label,TAB))
    return sorted(out,key=lambda s:s['from'])
for nm,lab,at in [('P13a',':- table range/3.',5),('P13b',':- table range/3, sum/2.',5),('P13c',':- table range/3, conc/3, rev/2.',5),
                  ('P13d',':- table range/3, revacc/2, racc/3.',5),('P14b',':- table run/2.',21)]:
    tt=toks('tabling/%s.pl'%nm); bt=toks('constraints/%s.pl'%nm)
    L=len(tt)-len(bt)
    assert tt[:at]==bt[:at] and tt[at+L:]==bt[at:], nm
    assert tt[at]==':-' and tt[at+1]=='table' and tt[at+L-1]=='.', nm
    T['tabling/%s.pl'%nm]=shifted(T['constraints/%s.pl'%nm],at,L,lab)

# checks
ok=True
tot={}
for k,sp in T.items():
    tk=toks(k); n=len(tk)
    cov=[0]*n
    for s in sp:
        assert s['class'] in 'PCRSH'
        for i in range(s['from'],s['to']+1): cov[i]+=1
        tot.setdefault(k,{}).setdefault(s['class'],0)
        tot[k][s['class']]+=s['to']-s['from']+1
    bad=[i for i,c in enumerate(cov) if c!=1]
    if bad: ok=False; print('COVERAGE',k,n,bad[:20])
for k in T: print(k, len(toks(k)), tot[k])
json.dump(T,open(OUT+'tokens.json','w'),indent=1)
print('OK' if ok else 'FAIL')
