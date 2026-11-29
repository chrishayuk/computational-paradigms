from pathlib import Path
import csv, collections, re
OUT=Path('variants/wave-1b/admissibility/B')
BASE=Path('.')
files={int(p.name[:2]):'problems/'+p.name for p in (BASE/'problems').glob('[0-9][0-9]-*.md')}
rows=[]
GEN='PROTOCOL.md, Writing a program, rule 6: "the constants in a problem\'s stages are changed"; '
VAL='SPECIFICATION.md, Conventions / Values and names: "Values are integers, atoms and finite sequences of values" and "An unknown ranges over all values unless its problem says otherwise".'
SEQ='harnesses/stages.json, about: "<seq> for a sequence of values"; '+VAL
INT='SPECIFICATION.md, Conventions / Arithmetic and comparison: "+, −, · on integers"; '
def add(v,s,els,why,domain='within',ruling=None):
    if isinstance(s,str): s=[s]
    if ruling is None:
        ruling='structural' if any(c=='structure' for _,c in els) else ('ambiguous' if any(c=='ambiguous' for _,c in els) else 'admissible')
    for sub in s:
        rows.append([v,sub,ruling,'; '.join(f'{e}: {c}' for e,c in els),domain,GEN+why])
def const(v,s,changes,why,domain='within'):
    add(v,s,[(e,'constant') for e in changes],why,domain)
def src(n,section): return files[n]+', '+section+': '
# P01
for i,val in [(1,'−13'),(2,'41')]:
 const(f'P01a-{i}','P01a',[f'stage 3 RHS 2 → {val}'],src(1,'P01a')+'"z = 2"; harnesses/stages.json P01a stage 3: "z = <k>"; both replacements are integers. '+VAL)
for i,a,b in [(1,'⟨5⟩','⟨7,8⟩'),(2,'⟨4,−1,9⟩','⟨⟩')]:
 const(f'P01b-{i}','P01b',[f'stage 1 prefix ⟨1,2⟩ → {a} (length and elements)',f'stage 2 s value ⟨3⟩ → {b} (length and elements)'],src(1,'P01b')+'"conc(⟨1,2⟩, s, t)" and "s = ⟨3⟩"; harnesses/stages.json P01b: "conc(<seq>, s, t)", "s = <seq>"; Vocabulary: "So conc relates sequences only." '+SEQ)
for i,a in [(1,'⟨3,4⟩'),(2,'⟨−2⟩')]:
 const(f'P01c-{i}','P01c',[f'stage 1 prefix ⟨1⟩ → {a} (elements'+(', length 1 → 2' if i==1 else '')+')'],src(1,'P01c')+'"x = ⟨1⟩ ++ x"; harnesses/stages.json P01c: "x = <seq> ++ x". The substituted prefix is finite under both finite and rational readings. '+SEQ)
# P02
for i,a,b,c in [(1,'12','5','2'),(2,'20','7','10'),(3,'0','1','1')]:
 const(f'P02-V{i}', ['P02a','P02b','P02c'],[f'R1 RHS 16 → {a}',f'R3 addend 10 → {b}',f'R3 RHS 12 → {c}'],src(2,'The relations; P02a–c')+'"R1: u + v = 16", "R3: u + 10 = 12"; "All unknowns are integers." harnesses/stages.json P02a: "u + v = <k>", "u + <k> = <k>"; P02b permutes those relations and P02c conjoins them. All replacements are integers; no order or relation changes. Rule 6 permits consistent stages to become inconsistent or finite outcomes infinite.')
# P03
queries={
'a': [('first argument ⟨1,2⟩ → ⟨⟩','second argument ⟨3⟩ → ⟨7,−2⟩'),('first argument ⟨1,2⟩ → ⟨4,4,9⟩','second argument ⟨3⟩ → ⟨⟩')],
'b': [('⟨1,2⟩ → ⟨5,6,7⟩',),('⟨1,2⟩ → ⟨⟩',)],
'c': [('first argument ⟨1⟩ → ⟨2⟩',),('first argument ⟨1⟩ → ⟨8,9⟩','third argument ⟨1,2,3⟩ → ⟨8,9⟩')],
'd': [('second argument ⟨3⟩ → ⟨2,3⟩',),('second argument ⟨3⟩ → ⟨1⟩',)],
'e': [('⟨1,2,3⟩ → ⟨6,−1,6,0⟩',),('⟨1,2,3⟩ → ⟨⟩',)],
'f': [('⟨1,2,3⟩ → ⟨9⟩',),('⟨1,2,3⟩ → ⟨2,7,7,5,1⟩',)]}
shapes={'a':'conc(<seq>, <seq>, c)','b':'conc(a, b, <seq>)','c':'conc(<seq>, b, <seq>)','d':'conc(a, <seq>, <seq>)','e':'rev(<seq>, b)','f':'rev(a, <seq>)'}
for sub,variants in queries.items():
 for i,changes in enumerate(variants,1):
  const(f'P03{sub}-{i}',f'P03{sub}',[x+' (literal sequence, including length/elements)' for x in changes],src(3,'Queries / P03'+sub)+'the known sequence arguments change; harnesses/stages.json P03'+sub+': "'+shapes[sub]+'". Unknown argument positions and relation definitions remain fixed. '+SEQ)
# P04
for sub,i,val in [('a',1,'6'),('a',2,'−4'),('b',1,'0'),('b',2,'ᴀ')]:
 domain='outside (equality RHS ᴀ: <k> requires integer; within the problem\'s general value domain)' if val=='ᴀ' else 'within'
 const(f'P04{sub}-{i}',f'P04{sub}',[f'equality RHS 1 → {val}'],src(4,'Queries / P04'+sub)+'"loop(x) or x = 1" (a) / "x = 1 or loop(x)" (b); harnesses/stages.json P04'+sub+' uses "x = <k>"; about defines "<k> for an integer". '+VAL+(' The atom is a value allowed for x by the problem, but outside the explicit integer placeholder domain.' if val=='ᴀ' else ' The replacement is an integer.'),domain)
for sub,i,seq in [('c',1,'⟨ᴀ,ᴀ,ᴀ,ᴀ,ᴀ⟩'),('c',2,'⟨ᴀ,0,ᴀ⟩'),('e',1,'⟨ᴀ,ᴀ,ᴀ,ᴀ,ᴀ,ᴀ,ᴀ⟩'),('e',2,'⟨ᴀ,ᴀ,ᴀ,0⟩')]:
 const(f'P04{sub}-{i}',f'P04{sub}',[f'query sequence ⟨ᴀ,ᴀ⟩ → {seq} (length and elements)'],src(4,'Vocabulary; Queries / P04'+sub)+'"alist(s): s is a finite sequence of the atom ᴀ" defines the true instances; harnesses/stages.json P04'+sub+': "alist(<seq>)"; its domain is a sequence of values. A 0 makes the relation false, not an ill-typed sequence; no separate restriction on query inputs is stated. '+SEQ)
# P05
for sub,i,changes in [
 ('a',1,['stage 2 threshold 1 → 0','stage 3 excluded value 2 → 3']),('a',2,['stage 2 threshold 1 → 2','stage 3 excluded value 2 → 1']),
 ('b',1,['stage 1 threshold 1 → 2']),('b',2,['stage 1 threshold 1 → 3']),
 ('c',1,['stage 2 RHS 4 → 2']),('c',2,['stage 2 RHS 4 → 0','stage 3 RHS 3 → 1'])]:
 const(f'P05{sub}-{i}',f'P05{sub}',changes,src(5,'P05'+sub)+'comparison/equality numeric literals; harnesses/stages.json P05'+sub+' marks their RHSs <k>. '+INT+'SPECIFICATION.md, Values and names allows integers; pick membership is a relation, not a restriction on the substituted comparison constants. All replacements are integers.')
# P06
for sub,i,changes in [
 ('a',1,['stage 1 excluded value 1 → −3','stage 2 RHS 2 → −3']),('a',2,['stage 1 excluded value 1 → 0','stage 2 RHS 2 → 5']),
 ('b',1,['stage 1 RHS 2 → 4','stage 2 excluded value 1 → 4']),('b',2,['stage 1 RHS 2 → −1','stage 2 excluded value 1 → 7']),
 ('c',1,['stage 1 excluded value 1 → 8','stage 2 RHS 1 → 3']),('c',2,['stage 1 excluded value 1 → −2','stage 2 RHS 1 → −2'])]:
 const(f'P06{sub}-{i}',f'P06{sub}',changes,src(6,'P06'+sub)+'equality values under the same negation/stage order; harnesses/stages.json P06'+sub+' uses <k> for those values. All replacements are integers. P06a/P06c say "every value x other than 1"; Observations: restricting x to integers is "partial". '+VAL)
for i,a,b in [(1,'⟨5,3,5,8,1⟩','⟨1,5⟩'),(2,'⟨2,4⟩','⟨4,2,9⟩')]:
 const(f'P06d-{i}','P06d',[f'first sequence ⟨1,2,3,4⟩ → {a} (length/elements)',f'second sequence ⟨2,4,6⟩ → {b} (length/elements)'],src(6,'P06d')+'"d is the elements of s1 that are not elements of s2, in their order in s1"; harnesses/stages.json P06d: "setdiff(<seq>, <seq>, d)". '+SEQ)
for v,sub,old,new in [('P06e1-1','P06e1','ʙʀᴏᴡɴ','ꜱᴍɪᴛʜ'),('P06e1-2','P06e1','ʙʀᴏᴡɴ','ᴄ101'),('P06e2-1','P06e2','ꜱᴍɪᴛʜ','ʙʀᴏᴡɴ'),('P06e2-2','P06e2','ꜱᴍɪᴛʜ','ᴄ301')]:
 const(v,sub,[f'query atom {old} → {new}'],src(6,'P06e')+'"nonmajor(p) if student(p) and maths(k) and not takes(p, k)"; harnesses/stages.json '+sub+': "nonmajor(<atom>)". The replacement is an atom explicitly present in the problem\'s closed-world facts. student(p) is a conjunct that can fail, not an input sort declaration.')
# P07
changes={
'a':[['first RHS 12 → −4','second RHS 7 → 6','z RHS 3 → 10'],['first RHS 12 → 20','second RHS 7 → 20','z RHS 3 → −5']],
'b':[['sum RHS 10 → 3','difference RHS 4 → −9'],['difference RHS 4 → 3']],
'c':[['RHS 10 → −6'],['RHS 10 → 0']],
'd':[['u RHS 2 → −3','v RHS 14 → 12'],['u RHS 2 → 0','v RHS 14 → 0']],
'e':[['u RHS 2 → 5','v RHS 15 → −35'],['u RHS 2 → 0','v RHS 15 → 4']],
'f':[['first RHS 10 → −3','second RHS 11 → 4'],['first RHS 10 → 7','second RHS 11 → 7']],
'g':[['square RHS 9 → 0'],['square RHS 9 → 50']]}
for sub,vs in changes.items():
 for i,els in enumerate(vs,1):
  const(f'P07{sub}-{i}',f'P07{sub}',els,src(7,'opening; P07'+sub+' table row')+'"All unknowns are integers. Each set of relations is one stage, in the order given." harnesses/stages.json P07'+sub+' replaces exactly these numeric literals by <k>. All replacements are integers; no operator/unknown changes. Rule 6 permits changed outcome classes.')
# P08
for i,s in [(1,'⟨−8⟩'),(2,'⟨3,4⟩')]:
 const(f'P08a-{i}','P08a',[f'stage 6 prefix ⟨42⟩ → {s} (elements'+(', length 1 → 2' if i==2 else '')+')'],src(8,'P08a, stage 6')+'"b = ⟨42⟩ ++ c"; harnesses/stages.json P08a stage 6: "b = <seq> ++ c". The three-unknown structure at stage 1 and both readings remain fixed. '+SEQ)
for i,s in [(1,'⟨7,−3,7⟩'),(2,'⟨5⟩')]:
 const(f'P08c-{i}','P08c',[f'stage 2 known argument ⟨1,2⟩ → {s} (length/elements)'],src(8,'P08c, stage 2')+'"rev(⟨1, 2⟩, b)"; harnesses/stages.json P08c stage 2: "rev(<seq>, b)". No arriving definition changes. '+SEQ)
# P09
for i,s in [(1,'⟨4,−4⟩'),(2,'⟨0,0,9,1⟩')]:
 const(f'P09a-{i}','P09a',[f'B known argument ⟨1,2,3⟩ → {s} (length/elements)'],src(9,'P09a')+'"B: rev(⟨1, 2, 3⟩, b)"; harnesses/stages.json P09a: "B: rev(<seq>, b)". Both spawn orders and independent computations remain fixed. '+SEQ)
for i,els in [(1,['A first RHS 1 → 5','A second RHS 2 → 5','B RHS 3 → −2']),(2,['A first RHS 1 → 0','A second RHS 2 → −1','B RHS 3 → 8'])]:
 const(f'P09b-{i}','P09b',els,src(9,'P09b')+'"A: x = 1 and x = 2", "B: y = 3"; harnesses/stages.json P09b marks all three RHSs <k>. Replacements are integers. '+VAL)
for sub,i,k in [('c',1,'−1'),('c',2,'4'),('d',1,'−5'),('d',2,'10')]:
 const(f'P09{sub}-{i}','P09c' if sub=='c' else ['P09d1','P09d2'],[f'producer starting argument 1 → {k}'],src(9,'P09'+sub)+'"gen(1, s)" (c) / "genu(1, s)" (d); harnesses/stages.json P09'+sub+' marks starting argument <k>. '+INT+'The gen/genu definitions increment the integer argument by 1; all replacements are integers. A producer yielding fewer than three elements can make sum3 fail without an input-domain violation. Both P09d readings keep the same substitution.')
for i,els in [(1,['first offset 1 → 3','second offset 1 → 3']),(2,['second offset 1 → 2'])]:
 const(f'P09e-{i}','P09e',els,src(9,'P09e')+'"x = y + 1 and y = x − 1"; harnesses/stages.json P09e: "x = y + <k> and y = x - <k>". '+INT+'P09e says "every integer pair"; all replacements are integers. Offsets are separate placeholders; equality of the two is not structural.')
# P10
changes={
'a':[['stage 1 value 10 → −4','stage 2 increment 5 → 12','stage 3 value 7 → 0'],['stage 1 value 10 → 3','stage 2 signed increment +5 → −9 (b − 9 = b + (−9))','stage 3 value 7 → 25']],
'b':[['standing coefficient 2 → 3','stage 2 value 10 → −4','stage 3 increment 5 → 12','stage 4 value 7 → 0'],['standing coefficient 2 → −1','stage 2 value 10 → 3','stage 3 signed increment +5 → −9 (b − 9 = b + (−9))','stage 4 value 7 → 25']],
'c':[['stage 1 value 10 → 6','snapshot coefficient 2 → 3','stage 3 increment 5 → 1','stage 4 value 7 → −2'],['stage 1 value 10 → −5','stage 3 increment 5 → 20','stage 4 value 7 → 4']],
'd':[['stage 2 threshold 1 → 5 (same replacement in stage 3 withdrawal)'],['stage 2 threshold 1 → 2 (same replacement in stage 3 withdrawal)']]}
for sub,vs in changes.items():
 for i,els in enumerate(vs,1):
  const(f'P10{sub}-{i}',f'P10{sub}',els,src(10,'Vocabulary; P10'+sub)+'"b becomes e" takes b at "its value before the stage"; "withdraw R" leaves information "without R". harnesses/stages.json P10'+sub+' marks values, coefficients, increments or threshold <k>; the withdrawal still targets stage 2. '+INT+'All replacements are integers. '+('Subtraction by 9 expresses the signed integer increment −9 in the same relative replacement relation.' if sub in 'ab' and i==2 else ''))
# P11
for sub,old,vals in [('a','2',['3','4']),('b','2',['1','3']),('c','1',['3','2']),('d','1',['2','3'])]:
 for i,k in enumerate(vals,1):
  const(f'P11{sub}-{i}',f'P11{sub}',[f'{"comparison threshold" if sub in "ab" else "excluded value"} {old} → {k}'],src(11,'P11'+sub)+'the numeric test changes; harnesses/stages.json P11'+sub+' uses <k> there. Vocabulary: "queries for any one outcome"; the emit/test order and commit stage remain fixed. All replacements are integers. '+VAL)
# P12
facts={
'a':[('⟨ʀ⟩ → ⟨⟩','ʟ^n → ʀʟ^(n−1)'),('⟨ʀ⟩ → ʟ^(n/2)ʀ^(n/2)','ʟ^n → ⟨ʀ,ʀ⟩')],
'b':[('⟨ʀ⟩ → ⟨ʟ,ʀ⟩',),('⟨ʀ⟩ → ʀ^(n+1)',)],
'c':[('ʀ^n → ʀ^(n−1)ʟ',),('ʀ^n → ʀ^(n−1)',)],
'd':[('ʟ^n → ʟ^(n−1)ʀ',),('ʟ^n → ʟ^(n−1)',)]}
for sub,vs in facts.items():
 for i,els in enumerate(vs,1):
  const(f'P12{sub}-{i}',f'P12{sub}',[f'accept fact {e} (word elements/length, evaluated at each fixed n)' for e in els],src(12,'Vocabulary; Queries / P12'+sub)+'"accept is given by facts, in a closed world, and differs by sub-problem"; sizes 8,12,16 with "12" read as n; harnesses/stages.json P12'+sub+' marks accept <facts>. The facts are finite words over ʟ and ʀ; size n and choice remain fixed. '+('"choice(n, s): s is a sequence over the atoms ʟ and ʀ, of length at most n" describes candidates, not a separate domain restriction on facts of accept; an accept word of length n+1 has no matching candidate. ' if sub=='b' and i==2 else '')+SEQ)
# P13: prescribed upper endpoint is explicit structure; native content lacks a placeholder, creating genuine tension with genericity.
for i,start,end in [(1,'−7','n−8'),(2,'−n','−1')]:
 for sub in 'abcd':
  add(f'P13-V{i}',f'P13{sub}',[(f'range start 1 → {start} (integer at each fixed n)','constant'),(f'range upper endpoint n → {end}','structure')],src(13,'Vocabulary; Queries / P13'+sub)+'"range(m, n, s): s = ⟨m, m+1, …, n⟩"; original query range(1,n,s). harnesses/stages.json P13'+sub+' fixes "range(<k>, n, s)"; only the first argument is a placeholder. Changing the second argument changes the query\'s fixed use of n even though length stays n. Domain: '+INT+'start/end are integers at each of n=100,1000,10000,100000; the endpoint change is structural, not an out-of-domain integer.')
 for sub in 'ef':
  add(f'P13-V{i}',f'P13{sub}',[(f'native sequence start 1 → {start}','ambiguous'),(f'native sequence upper endpoint n → {end} (n entries retained)','ambiguous')],src(13,'opening native requirement; Queries / P13'+sub)+'"The sequence ⟨1, …, n⟩ must be built and held until the answer is given"; harnesses/stages.json P13'+sub+': "native: build the sequence of n integers and '+('sum' if sub=='e' else 'reverse')+' it". Constant reading: rule 6 varies the content/start of that built integer sequence while keeping n entries and the native task. Structural reading: the literal requirement fixes ⟨1,…,n⟩ and stages.json provides no content placeholder; its endpoints are part of the prescribed native input. Domain: all substituted entries are integers; n remains one of the four fixed sizes. See notes for both readings.')
# P14
for i in [1,2]:
 for sub in 'abc':
  if i==1:
   els=[('stage 1 message INC → READ(r1)','structure'),('stage 3 message READ(r1) → INC','structure')]
   if sub=='c': els += [('stage 6 message INC → READ(r3)','structure'),('stage 7 message READ(r3) → INC','structure')]
  else:
   els=[('stage 2 message INC → READ(r1)','structure'),('stage 3 read target r1 → r2','structure'),('stage 5 message READ(r2) → INC','structure')]
  if sub=='b': els=[(e.replace('stage ','stage 1 message position '),c) for e,c in els]
  add(f'P14-V{i}',f'P14{sub}',els,src(14,'Vocabulary; P14a–c')+'"INC adds one" and "READ(r) makes r equal to the count"; "Messages are taken in the order they arrive." harnesses/stages.json P14a/P14c fix "message READ(r1)", "message READ(r2)" (and READ(r3)); only original INC messages are "message <atom>". READ(r) has an unknown argument, so is not a replacement atom. P14b receives "the messages of P14a as one sequence", inheriting their fixed read positions/targets. The message kinds and which unknown is bound change. Domain: all messages are valid INC or READ(r) from the vocabulary, but READ(r) is outside <atom> at a slot marked <atom>; those slot changes are structural. No numeric counter constants change.','outside (READ(r1) replaces an <atom> message'+('; READ(r3) also replaces an <atom> message' if sub=='c' and i==1 else '')+')' if sub!='b' else 'within')
# P15
for i,a,b in [(1,'⟨5⟩','⟨6,7,8⟩'),(2,'⟨7,3⟩','⟨⟩')]:
 const(f'P15a-{i}',['P15a1','P15a2'],[f'first input ⟨1,2⟩ → {a} (length/elements)',f'second input ⟨3,4⟩ → {b} (length/elements)'],src(15,'P15a')+'"m is an interleaving of a and b that keeps the order of each"; harnesses/stages.json P15a1/P15a2: "merge(<seq>, <seq>, m)" with their original answer modes. '+SEQ)
for i,k in [(1,'−6'),(2,'0')]:
 const(f'P15b-{i}',['P15b','P15b2'],[f'finite merge input ⟨9⟩ → ⟨{k}⟩',f'position search value 9 → {k}'],src(15,'P15b')+'"merge(z, ⟨9⟩, m) and position(9, m, i)"; harnesses/stages.json P15b/P15b2 use <seq> for the finite input and <k> for position\'s value. '+INT+'Both replacements are integers, including 0. The definition of zeros, argument order in each sub-problem, and fairness requirement remain fixed; coincidences with zeros change outcomes, not structure. '+SEQ)
for i,els in [(1,['first request atom ᴀ → ʙ','second request atom ʙ → ᴄ']),(2,['second request atom ʙ → ᴀ'])]:
 const(f'P15c-{i}','P15c',els,src(15,'P15c')+'"grant(p, q, g): of two requests, from p and from q"; cases grant(p,q,p) and grant(p,q,q); harnesses/stages.json P15c: "grant(<atom>, <atom>, g)". A, B and C are atoms; no distinctness or closed list of request identities is imposed. '+VAL)
add('P15d-1','P15d',[('stage 2 requester atom ʙ → ᴀ','constant'),('stage 2 operation requests → releases','structure'),('stage 3 actor atom ᴀ → ʙ','constant'),('stage 3 operation releases → requests','structure')],src(15,'P15d')+'original stages "ᴀ requests", "ʙ requests", "ᴀ releases"; harnesses/stages.json fixes "<atom> requests", "<atom> requests", "<atom> releases". Identities are atom constants (A and B within domain); request versus release is fixed stage structure. The two operations have different replacing cases.')
add('P15d-2','P15d',[('stage 1 requester atom ᴀ → ᴄ','constant'),('stage 3 operation releases → requests','structure')],src(15,'P15d')+'original stage 3 "ᴀ releases"; harnesses/stages.json fixes stage 1 "<atom> requests" and stage 3 "<atom> releases". C is an atom within the identity domain; no distinctness/closed identity list is imposed. Stage 3 changes the operation, whose replacing case differs from a request.')
# P16
for i,target,k in [(1,'x_n','−3'),(2,'x_1','17')]:
 add(f'P16a-{i}','P16a',[(f'stage 2 constrained unknown x_j (j=ceil(n/2)) → {target}','structure'),(f'stage 2 RHS 0 → {k}','constant')],src(16,'Vocabulary; P16a')+'"All unknowns are integers"; stage 2 "x_j = 0, where j = ⌈n/2⌉"; harnesses/stages.json P16a: "x_j = <k>, where j = ceil(n/2)". j and the target unknown are fixed, only RHS is a placeholder. RHS is an integer at every fixed n; new indices also name existing unknowns.')
for i,k in [(1,'0'),(2,'1')]:
 els=[('stage 3 constrained unknown x_1 → total','structure')]
 if i==2: els += [('stage 3 RHS 0 → 1','constant')]
 add(f'P16b-{i}','P16b',els,src(16,'Vocabulary; P16b')+'"All unknowns are integers"; original stage 3 "x₁ = 0"; harnesses/stages.json P16b fixes "x_1 = <k>". total is a different unknown whose relation is posed at stage 2; changing the constrained unknown is structural. RHS '+k+' is an integer; in variant 1 it is unchanged.')
add('P16c-1','P16c',[('stage 2 constrained unknown x_1 → x_n','structure'),('stage 3 constrained unknown y_1 → y_n','structure'),('stage 3 RHS 5 → −5','constant')],src(16,'Vocabulary; P16c')+'"All unknowns are integers"; stages "x₁ = 0", "y₁ = 5"; harnesses/stages.json P16c fixes "x_1 = <k>" and "y_1 = <k>". The target indices are not placeholders; −5 is an integer and both new targets exist at every n.')
add('P16c-2','P16c',[('stage 2 RHS 0 → −9','constant'),('stage 3 constrained unknown y_1 → y_j, j=n/2','structure'),('stage 3 RHS 5 → 0','constant')],src(16,'Vocabulary; P16c')+'"All unknowns are integers"; harnesses/stages.json P16c fixes "x_1 = <k>" and "y_1 = <k>". Changing the y target to y_(n/2) changes a fixed unknown; −9 and 0 are integers. n/2 names an existing y unknown at all fixed sizes, but is not a placeholder.')
const('P16d-1','P16d',['stage 3 RHS 0 → n−1 (99, 999, 9999 at the three fixed sizes)'],src(16,'Vocabulary; P16d')+'"All unknowns are integers"; original stage 3 "xₙ = 0"; harnesses/stages.json P16d: "x_n = <k>". Each fixed size receives an integer RHS; n itself, the target x_n, succ and all orders remain fixed. Rule 6 allows a contradiction to become consistent. A per-size constant table is not a new stage relation involving an unknown n.')
const('P16d-2','P16d',['stage 2 RHS 0 → 4','stage 3 RHS 0 → 3'],src(16,'Vocabulary; P16d')+'"All unknowns are integers"; harnesses/stages.json P16d uses "x_1 = <k>" and "x_n = <k>"; only the two integer RHSs change.')
for i,target in [(1,'y_n'),(2,'x_2')]:
 add(f'P16d2-{i}','P16d2',[(f'last-stage RHS unknown x_1 → {target} (equation/chain linkage)','structure')],src(16,'P16d / P16d2')+'"stage 2 omitted and stage 3 replaced by xₙ = x₁"; harnesses/stages.json P16d2 fixes "x_n = x_1" with no placeholder; harnesses/QUESTIONS.md Q15 only renumbers that stage. Replacing an unknown by another is not substituting a value constant. Domain: "All unknowns are integers" (Vocabulary); both targets are existing integer unknowns at every fixed n; no constant changes.')
# Output and structural validation
assert len(rows)==147, len(rows)
assert len({(r[0],r[1]) for r in rows})==len(rows)
assert len({r[0] for r in rows})==121
rows.sort(key=lambda r:(int(re.match(r'P(\d+)',r[0])[1]),r[0],r[1]))
with (OUT/'admissibility.tsv').open('w',newline='') as f:
 f.write('variant\tsubproblem\truling\telements\tdomain\treason\n')
 for row in rows:
  assert all('\t' not in field and '\n' not in field for field in row)
  f.write('\t'.join(row)+'\n')
counts=collections.Counter(r[2] for r in rows)
print('Rows:',len(rows),'Variants:',len({r[0] for r in rows}),'Rulings:',dict(counts))
print('Outside-domain rows:',sum(r[4].startswith('outside') for r in rows))
