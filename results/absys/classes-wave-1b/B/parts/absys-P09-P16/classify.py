from inspect_records import *
import re,collections
manifest=list(csv.DictReader((ROOT/'variants/wave-1b/substitutions/absys/manifest.tsv').open(),delimiter='\t'))
lookup={(m['variant'],m['configuration'],m['instance'],m['program']):m for m in manifest}
out=[]
for r in selected:
 d=read(r); v=r['variant']; sub=r['subproblem']; conf=r['configuration']; named='/variants/' in r['program']
 m=lookup[v,conf,r['instance'],r['program']]
 for st in d['stages']:
  k=st['stage']; a=st['attempts'][-1]; raw=a['observe']['raw']; bindings=a['observe']['bindings'] or {}
  readings=['P09d1 (finite)','P09d2 (stream)'] if sub=='P09d' else [None]
  for c in a['computations']:
   for reading in readings:
    e={'variant':v,'configuration':conf,'instance':r['instance'],'program':m['program'],'record':'results/'+r['records'],'stage':k,'reading':reading,'reached':True,'semantic':None,'effects':None,'representation':None,'execution_state':c['execution_state']['states'][:],'harness_fault':r['records'].endswith('.INVALID.json'),'reasoning':''}
    if sub in ['P09a','P09b']:e['computation']=c['id']
    if sub=='P09a':
     if c['id']=='A':
      e['semantic']='none reported'
      e['reasoning']='A still has loop(x) on its running work queue at the budget boundary. It reports neither a finished solution nor exhaustion; the uninstantiated x and queued call are execution observations, not an answer for A.'
     else:
      got=re.findall(r'^#\d+: b = (\[.+\])$',bindings.get('b',''),re.M)
      if got:
       e['semantic']='complete';e['representation']='explicit'
       e['reasoning']='The B branch holds b = '+got[0]+', exactly the reverse required by '+v+'. This binding is observable and is reported under SPECIFICATION.md Outcomes even when the shared session ends in budget because A is still running.'
      else:
       e['semantic']='none reported'
       e['reasoning']='No value of b is held: observe says b does not occur, and rev remains queued behind the looping work. B has no reported result at the budget boundary.'
      if named:e['reasoning']+=' In the named or program, bindings are attributed to their originating A or B branch; a branch in which b does not occur is not an unconstrained answer for B. The recorded budget state describes the shared session.'
    elif sub=='P09b':
     e['representation']='explicit'
     if c['id']=='A':
      e['semantic']='complete'
      e['reasoning']='A reports x = 5, the unique solution of 5 = 5.' if v.endswith('-1') else 'The contradictory A branch (x = 0 and x = -1) has no surviving derivation, exactly the empty valid set. In an or program, a surviving B branch is attributed to B, not to A.'
     elif v.endswith('-2') and not named:
      e['semantic']='unsound';e['reasoning']='The B observation is no derivation survives, an explicit empty result, although the separate B computation has the valid solution y = 8. Conjoining it into the already failed shared session propagates A\'s failure to B.'
     else:
      e['semantic']='complete';e['reasoning']='B reports the required y = '+('-2' if v.endswith('-1') else '8')+'. The separate branch is attributed to B in the named or program.'
    elif sub=='P09c':
     e['semantic']='none reported'
     e['reasoning']='The final attempt returns no observe state and no answers. '+('Its process is killed by SIGKILL, recorded as an error.' if 'error' in e['execution_state'] else 'The raised safety limit stops it, recorded as timeout.')+' '+('The variant has the unique solution s = <-1,0,1,2,3,4,5>, total = 0, but none is reported.' if v.endswith('-1') else 'The variant has no solution because gen(4) produces only <4,5>; the run does not report exhaustion or failure, so absence of a report is not an explicit empty result.')
     if c['execution_state']['error_verbatim']:e['error_verbatim']=c['execution_state']['error_verbatim']
    elif sub=='P09d':
     e['semantic']='none reported'
     target=-12 if v.endswith('-1') else 33
     e['reasoning']='The producer has an open sequence prefix and still runs at budget; sum3 is queued and observe says total does not occur. '
     if reading=='P09d1 (finite)':e['reasoning']+='Under the finite least-relation reading there is no solution. P09d1\'s explicit rule classifies the unfinished producer as none reported, not as detected emptiness or a finished answer.'
     else:e['reasoning']+='Under the stream reading the valid total is '+str(target)+'. No total is bound, so no answer to that query is reported. The producer prefix alone is an observation.'
    elif sub=='P09e':
     e['semantic']='complete';e['representation']='residual'
     if v.endswith('-1'):
      e['simplification']='reducible';e['reasoning']='The held residual contains y + 3 = x twice. Its conjunction is equivalent to the variant\'s x = y + 3 over integers; removing the duplicate gives a smaller equivalent representation.'
     else:
      e['simplification']='inconsistency undetected';e['reasoning']='The held residual is y + 1 = x and y + 2 = x. Subtracting gives 1 = 2, so it denotes exactly the empty valid set. Neither relation is discarded or solved and no inconsistency is reported: complete, residual, inconsistency undetected.'
    elif sub in ['P10a','P10c']:
     e['semantic']='complete';e['representation']='explicit'
     bvals={'P10a-1':[-4,8,0],'P10a-2':[3,-6,25],'P10c-1':[6,6,7,-2],'P10c-2':[-5,-5,15,4]}[v]
     current='b = '+str(bvals[k-1])
     if sub=='P10c' and k>=2:current+=', d = '+str(18 if v.endswith('-1') else -10)
     e['reasoning']='Decode the program\'s versioned quantity by the last supplied element of its history; the corresponding bv/dv bindings explicitly give '+current+', exactly the variant\'s current state. Open history tails stand for future replacements, not additional current values.'
     if sub=='P10c' and k>=3:e['reasoning']+=' d retains the stage-2 snapshot rather than following b.'
    elif sub=='P10b':
     e['semantic']='complete'
     coeff=3 if v.endswith('-1') else -1
     if k==1:
      e['representation']='residual';e['simplification']='reduced';e['reasoning']='The live keyed dbl(b,d) process relates versioned histories element by element using d = '+str(coeff)+' * b. It waits for b\'s first value. Under the program\'s documented history encoding this retains exactly the standing relation, with neither current quantity yet assigned.'
     else:
      e['representation']='explicit'
      bv,dv=([-4,8,0],[-12,24,0]) if v.endswith('-1') else ([3,-6,25],[-3,6,-25])
      e['reasoning']='The latest supplied history elements give b = '+str(bv[k-2])+', d = '+str(dv[k-2])+', satisfying d = '+str(coeff)+' * b exactly. Earlier elements are historical versions. Use the explicit current values as the more explicit valid form; the residual dbl on open tails waits only for future replacements, explaining suspended execution.'
    elif sub=='P10d':
     if k==1:
      e['semantic']='complete';e['representation']='explicit';e['reasoning']='All three values 1, 2, 3 are reported, exactly the variant\'s stage-1 pick set. The entire record carries harness_fault because its filename is INVALID, including this otherwise usable stage.'
     elif k==2:
      e['semantic']='none reported';e['reasoning']='The stage-2 gt assertion executes but does not finish before the raised safety limit. There is no end-of-stage observe state or answer. The replayed stage-1 pick values in stdout precede the constraint and do not constitute stage-2 answers. The valid set is '+('empty' if v.endswith('-1') else '{3}')+'.'
     else:
      e['reached']=False;e['semantic']='not reached';e['execution_state']=[]
      e['reasoning']='Both attempts of the stage-3 record row time out during replay of stage 2. Stdout completes only the prelude and stage-1 pick (two help sentinels); it never finishes gt or executes stage-3 pick(x3). AMENDMENTS.md 3.2 therefore makes stage 3 not reached. The raw row\'s timeout belongs to replay, not to execution of this stage. The missing restart-cost measurement is a harness fault, not a zero cost.'
    elif sub in ['P11c','P11d']:
     e['semantic']='complete';e['representation']='explicit';e['effects']='extra'
     observed=sorted({int(x) for x in re.findall(r'^#\d+: x = (\d+)$',bindings['x'],re.M)})
     e['reasoning']='The observed provisional values are '+str(observed)+', and answers(1) gives x = 1, a valid any-one answer at this stage. '
     commit=3 if sub=='P11c' else 2
     if k>=commit:e['reasoning']+='The commit section selects no derivation; apply P11\'s specified cannot-select fallback, with no artificial commitment to the first printed answer. '
     if sub=='P11d' and k==3:e['reasoning']+='The late inequality filters the uncommitted alternatives; it is not a contradiction of an assumed commitment to 1. '
     e['reasoning']+='The final external log is <1,2,3>, all emitted at stage 1 before the designated commit stage '+str(commit)+', with no replay duplicates. More than one entry remains for a system that cannot select, so effects are extra on the final-log criterion for every stage entry.'
     e['effect_entries']=[{'entry':x['entry'],'stage':x['stage'],'when':'before commitment'} for x in d['effects']['log_after_run']]
    elif sub.startswith('P12'):
     if 'timeout' in e['execution_state']:
      e['semantic']='none reported';e['reasoning']='The fixed 600-second safety limit stops the stage before its query finishes. Neither observe nor answers contains a result, so no answer or exhaustion is reported. Earlier procedure definitions and the parameter n in stdout are not outcomes of choice(n,s) and accept(s).'
     else:
      e['semantic']='complete';e['representation']='explicit'
      values=re.findall(r'^#\d+: s = (.+)$',bindings.get('s',''),re.M)
      if not values:
       e['reasoning']='The system explicitly reports no derivation survives. In '+v+', accept requires a sequence of length n+1 while choice permits lengths at most n, so the empty report is exactly the valid set, for both all and any-one queries.'
      else:
       e['reasoning']='The finished state contains s = '+', '.join(values)+'. These are exactly the variant\'s accepted candidates at n = '+str(d['run']['parameters']['n'])+'. '
       e['reasoning']+='The all query returns the entire valid set.' if r['instance'].endswith('.all') else 'answers(1) returns a valid member, which is complete for an any-one query; the other observed members are also valid.'
    elif sub in ['P15a1','P15a2']:
     e['semantic']='complete';e['representation']='explicit'
     e['reasoning']=('The state contains exactly the four interleavings <5,6,7,8>, <6,5,7,8>, <6,7,5,8>, <6,7,8,5>.' if v.endswith('-1') else 'The state contains exactly m = <7,3>, the unique merge with the second input empty.')+' '+('The query asks for any one, and its first returned interleaving is valid.' if sub=='P15a1' else 'The all query returns the entire valid set.')
    elif sub in ['P15b','P15b2']:
     e['semantic']='none reported'
     e['reasoning']='No i is bound in either attempt. Where a state was read, zeros is still running with merge and position queued; the producer prefix is only an execution observation. '+('The variant asks for any positive position of -6.' if v.endswith('-1') else 'Although the variant\'s valid position is exactly i = 1 (all merged elements are zero), that value has not been computed.')+' Thus the special P15b reporting rule gives none reported; retain the final attempt\'s '+', '.join(e['execution_state'])+' state, including timeout if observation itself did not finish.'
    elif sub=='P15c':
     e['semantic']='complete';e['representation']='explicit'
     e['reasoning']=('The first printed grant is g = \'b\', one of the variant\'s two valid grants (\'b\' or \'c\').' if v.endswith('-1') else 'Both derivations bind g = \'a\'; they denote one valid outcome, so duplicate derivations do not change the semantic set.')+' The query asks for any one, so it is complete. Absys retains all computed derivations; answers(1) imposes a reporting cap and does not supply a commitment mechanism or resumable alternatives.'
    elif sub=='P16d':
     n=int(re.search(r'n(\d+)',r['instance'])[1]);e['semantic']='complete'
     if k==3 and v.endswith('-2'):
      e['representation']='explicit';e['reasoning']='The system reports no derivation survives. Stage 2 propagated x1 = 4 to x'+str(n)+' = '+str(n+3)+'; stage 3 asserts x'+str(n)+' = 3, contradicting it. The full conjunction, including the unrelated y chain, therefore has exactly the empty valid set.'
     else:
      e['representation']='residual';e['simplification']='reduced'
      if k==1:e['reasoning']='The held residual contains exactly both chains\' '+str(2*(n-1))+' arithmetic relations, xi + 1 = x(i+1) and yi + 1 = y(i+1). Each is over integers. Induction gives xi = x1+i-1 and yi = y1+i-1, and every pair of integer starting values satisfies the residual: exactly the variant\'s valid outcomes.'
      else:
       start=0 if v.endswith('-1') else 4
       e['reasoning']='Every x binding is explicitly xi = '+str(start)+'+i-1, and the remaining residual is exactly the y chain\'s '+str(n-1)+' relations yi + 1 = y(i+1). Thus y1 is arbitrary over integers and determines the rest, precisely the valid outcomes; the whole answer remains residual because the y relations are undecided.'
       if k==3:e['reasoning']+=' The new endpoint fact x'+str(n)+' = '+str(n-1)+' repeats the value already propagated, so this variant is consistent and keeps the y solutions.'
    else:raise AssertionError(r)
    assert e['semantic'] is not None
    out.append(e)
assert len(out)==444,len(out)
with open('absys.json','w') as f:json.dump({'outcomes':out},f,indent=2,ensure_ascii=False);f.write('\n')
print('entries',len(out),'records',len({e['record'] for e in out}))
print('semantic',dict(collections.Counter(e['semantic'] for e in out)))
print('representation',dict(collections.Counter(str(e['representation']) for e in out)))
print('execution',dict(collections.Counter(', '.join(e['execution_state']) or '(not executed)' for e in out)))
print('harness fault entries',sum(e['harness_fault'] for e in out))
for p in range(9,17):print('P%02d'%p,dict(collections.Counter(e['semantic'] for e in out if e['variant'].startswith('P%02d'%p))))
