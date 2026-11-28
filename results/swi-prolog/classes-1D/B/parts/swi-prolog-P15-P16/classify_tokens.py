"""Classify ONLY the supplied frozen token indices; this is not a tokenizer."""
from inspect_records import BASE,OUT
import csv,collections,json
TOKEN_ROOT=BASE/'results/swi-prolog/tokens'
TEXTS=[]
for row in csv.DictReader((TOKEN_ROOT/'TEXTS-1D-P15-P16.tsv').open(),delimiter='\t'):
 TEXTS.append((row['text'],row['also the text of'].split()))

def load_tokens(path):
 rows=list(csv.DictReader((TOKEN_ROOT/(path+'.tokens.tsv')).open(),delimiter='\t'))
 assert [int(r['index']) for r in rows]==list(range(len(rows)))
 return rows

def classify(path):
 rows=load_tokens(path); ts=[r['token'] for r in rows]; n=len(ts); marks=[None]*n
 def mark(lo,hi,cls,construct,rule):
  assert 0<=lo<=hi<n,(path,lo,hi)
  for i in range(lo,hi+1):marks[i]=(cls,construct,rule)
 def matching(i):
  close={'(':')','[':']','{':'}'}[ts[i]]; depth=1
  for j in range(i+1,n):
   if ts[j]==ts[i]:depth+=1
   elif ts[j]==close:
    depth-=1
    if not depth:return j
  raise AssertionError((path,i))
 def args(i,end):
  # i is opening parenthesis. Return the supplied lexical ranges for arguments.
  out=[]; start=i+1;j=start
  while j<end:
   if ts[j] in ['(','[','{']:j=matching(j)+1;continue
   if ts[j]==',':out.append((start,j-1));start=j+1
   j+=1
  out.append((start,end-1));return out
 def goals(lo,hi):
  start=lo;j=lo
  while j<=hi:
   if ts[j] in ['(','[','{']:j=matching(j)+1;continue
   if ts[j]==',':
    yield start,j-1
    start=j # separator belongs to following construct (rule 20)
   j+=1
  if start<=hi:yield start,hi

 clauses=[];start=0
 for i,t in enumerate(ts):
  if t=='.':clauses.append((start,i));start=i+1
 assert start==n
 for lo,hi in clauses:
  fun=ts[lo]; clause_text=' '.join(ts[lo:hi+1])
  # A whole clause is a definition case, except where nested constructs have another role.
  default='P';rule='METRICS rules 1, 3, 7 and 10: transcription of the stated relation, stage collection, case or stage information.'
  title=f'{fun}: definition case or stage information'
  if fun==':-':
   if ts[lo+1]=='dynamic':
    title='dynamic holder/queue declarations for the explicitly replacing named quantities'
    rule='METRICS rules 1 and 2; P15d explicitly permits replacements. Rule 11 does not apply: these predicates have initial facts and this declaration is not choosing undefined-relation failure.'
   else:
    default='C';title='table declaration' if ts[lo+1]=='table' else 'load the external clpfd mechanism'
    rule='METRICS C, rules 1 and 12: select an evaluation mechanism; external library/directive is counted as its call tokens.'
  if path.startswith('plain/P16') and fun in ['successor','sum']:
   default='R';title=f'{fun}: separately written arithmetic evaluator for available-value directions'
   rule='METRICS rules 8 and 14: evaluated arithmetic cannot transcribe the all-unknown relation these queries require; the direction evaluator is R throughout, including dispatch. Rule 10 keeps H counters separate.'
  if fun in ['unknowns','query'] and ':-' not in ts[lo:hi+1]:
   default='H';title=f'{fun}: fixed harness declaration/fact';rule='Harness SWI README sections 2.1 and 12.'
  mark(lo,hi,default,title,rule)
  if fun in ['stage','query','spawned'] and ':-' in ts[lo:hi+1]:
   cut=ts.index(':-',lo,hi+1)
   mark(lo,cut,'H',f'{fun}: fixed harness interface head','Harness SWI README section 12, including :-; METRICS rule 10.')
   for a,b in goals(cut+1,hi-1):
    st=a+1 if ts[a]==',' else a
    mark(a,b,'P','stage/query goal: '+' '.join(ts[st:b+1]),'METRICS rules 1, 3, 7, 9 and 20: query, constants lookup, or required indexed collection; fixed order is the problem’s order.')
   # The clause terminator closes the last body construct.
   marks[hi]=marks[hi-1]
  elif default=='P' and ':-' in ts[lo:hi+1]:
   cut=ts.index(':-',lo,hi+1)
   mark(lo,cut,'P',f'{fun}: clause head','METRICS rules 1, 3 and 10: problem case or collection/evaluator head.')
   for a,b in goals(cut+1,hi-1):
    st=a+1 if ts[a]==',' else a
    mark(a,b,'P',f'{fun}: '+' '.join(ts[st:b+1]),'METRICS rules 1, 2, 3, 7, 8 and 10: case body, arithmetic primitive, or required stage collection.')
   marks[hi]=marks[hi-1]
  # Nested built-in control, with the delayed/committed relation kept P (rule 10).
  for i in range(lo,hi+1):
   if ts[i] in ['when','freeze','once'] and i+1<=hi and ts[i+1]=='(':
    end=matching(i+1);aa=args(i+1,end)
    body=aa[-1];a,b=body
    wrapper_start=i-1 if i>lo and ts[i-1]==',' else i
    nested_start=a-1 if len(aa)>1 else a
    mark(wrapper_start,nested_start-1,'C',f'{ts[i]}: synchronisation/commitment wrapper','METRICS C and rules 1, 2, 10 and 20; synchronisation/commitment exceeds the case head test.')
    mark(nested_start,b,'P',f'{ts[i]}: nested relation application','METRICS rules 1, 8 and 10; delayed or committed problem relation, distinct from wrapper.')
    mark(end,end,'C',f'{ts[i]}: wrapper close','METRICS rule 10.')
    if end+1==hi:mark(hi,hi,'C',f'{ts[i]}: clause terminator','METRICS rule 10.')
  for i in range(lo,hi+1):
   if ts[i] in ['h_param','h_count','h_held','h_wait','h_commitment','h_candidate','emit']:
    end=matching(i+1) if i+1<=hi and ts[i+1]=='(' else i
    begin=i-1 if i>lo and ts[i-1]==',' else i
    mark(begin,end,'H',f'{ts[i]}: fixed harness call','Harness SWI README sections 2.3 and 12; METRICS rules 10 and 20.')
    if end+1==hi:mark(hi,hi,'H',f'{ts[i]}: clause terminator','METRICS rule 10.')
   if ts[i]=='nonvar' and marks[i][0]!='R':
    # when's tests are already part of its wrapper, so do not split the wrapper.
    if marks[i][0]!='C':
     end=matching(i+1);begin=i-1 if i>lo and ts[i-1]==',' else i
     mark(begin,end,'C','available-value dispatch test','METRICS rules 1 and 2: decides which evaluation can run; not a condition of the stated succ/+ case.')
   if ts[i]=='!' and marks[i][0]!='R':
    begin=i-1 if i>lo and ts[i-1]==',' else i
    mark(begin,i,'C','cut committing to the available-value branch','METRICS C and rules 1, 2 and 20.')
  if fun=='contribution':
   for i in range(lo,hi-2):
    if ts[i:i+3]==['Rest','=','Xs']:
     mark(i,i+2,'R','contribution: return the extra continuation suffix','METRICS rules 5 and 10: computation introduced solely for the extra carried output argument.')
  # Efficiency arguments in collection traversal: they carry previous value / remaining suffix.
  # The non-extra stage vocabulary and nested successor relation remain P.
  for i in range(lo,hi):
   if ts[i] not in ['pairs','succ_chain','contribution'] or ts[i+1]!='(':continue
   end=matching(i+1);aa=args(i+1,end)
   extra=None
   if ts[i]=='pairs' and len(aa)==3:extra=1
   if ts[i]=='succ_chain' and len(aa)==2:extra=1
   if ts[i]=='contribution' and len(aa)==3:extra=2
   if extra is not None:
    a,b=aa[extra]
    mark(a-1,b,'R',f'{ts[i]}: extra carried traversal argument','METRICS rules 5, 10 and 20: extra previous-element/continuation-suffix argument for efficient traversal; surrounding required collection is classed independently.')
 assert all(v is not None for v in marks)
 spans=[];start=0
 for i in range(1,n+1):
  if i==n or marks[i]!=marks[start]:
   cls,title,rule=marks[start];spans.append(dict(**{'from':start,'to':i-1,'class':cls},construct=title,rule=rule));start=i
 # Ensure no gaps, overlaps, or retokenization.
 assert [i for s in spans for i in range(s['from'],s['to']+1)]==list(range(n))
 return spans

def main():
 result={p:classify(p) for p,aliases in TEXTS}
 # Validate every listed alias against supplied token texts, without lexing source code.
 for p,aliases in TEXTS:
  a=[r['token'] for r in load_tokens(p)]
  for alias in aliases:assert a==[r['token'] for r in load_tokens(alias)],(p,alias)
 counts=collections.Counter()
 for spans in result.values():
  for s in spans:counts[s['class']]+=s['to']-s['from']+1
 print('Frozen texts:',len(result),'tokens:',sum(counts.values()),'spans:',sum(map(len,result.values())),'classes:',dict(counts))
 return result
if __name__=='__main__':main()
