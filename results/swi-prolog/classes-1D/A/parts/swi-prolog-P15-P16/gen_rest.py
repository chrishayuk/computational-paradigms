# continuation of gen.py (exec'd there): tokens, expressibility, late definition, S, output
tokens={t:spans[t] for t in spans}
# coverage check against the token files
for t,sp in tokens.items():
    n=len(open(REPO+'results/swi-prolog/tokens/'+t+'.tokens.tsv').read().splitlines())-1
    cov=[0]*n
    for x in sp:
        for i in range(x['from'],x['to']+1): cov[i]+=1
    assert all(v==1 for v in cov),t

def Rtok(cfg,prog):
    t=text_of[f'{cfg}/{prog}']
    return sum(x['to']-x['from']+1 for x in tokens[t] if x['class']=='R')

EX=[]
def ex(cfg,sub,val,reason):
    EX.append({'configuration':cfg,'subproblem':sub,'direction':None,'expressibility':val,'reason':reason})
for cfg in CFGS:
    ex(cfg,'P15a1','expressible',"merge's four cases transcribed as clauses in the order written (R tokens 0); the guards b /= <> and a /= <> by "+("\\=/2, sound here since both places are always known" if cfg in ('plain','tabling') else 'dif/2')+("; the table directive is C" if cfg=='tabling' else ''))
    ex(cfg,'P15a2','expressible','the same transcription; all six interleavings by backtracking'+(' (from the table)' if cfg=='tabling' else ''))
    if cfg in ('plain','tabling'):
        rz=('plain cannot read zeros as the greatest relation: the clause zeros(<0> ++ s) if zeros(s) is read by SLD resolution and never returns' if cfg=='plain' else 'tabled zeros/1 is evaluated in the least model, which is empty, so the transcription denotes no solution')
        ex(cfg,'P15b','expressible with reformulation',rz+'. A reformulation that keeps the stream reading on this input exists in the configuration (for instance z as the cyclic term Z = [0|Z], or the producer fused into the consumer), and a merge that is fair, which the definition does not give, would be needed as well; the program of record is the plain transcription (R tokens 0), reported as such ('+('budget, none reported' if cfg=='plain' else 'unsound: no solution reported')+')')
        ex(cfg,'P15b2','expressible with reformulation','as P15b: the greatest reading of zeros is not served by the transcription'+(' (zeros(z), called first, never returns)' if cfg=='plain' else ' (least model empty)')+'; with zeros reformulated, the definition\'s merge would take 9 first in this argument order, so no fair merge is needed here')
    else:
        ex(cfg,'P15b','expressible with reformulation','zeros is transcribed under the stream reading with freeze/2 (C), and merge and position as their cases (R tokens 0); but the valid outcomes require fairness, which the problem says the definition alone does not give: the definition\'s merge, depth-first, takes from z for ever. Only a merge other than the definition (a fair interleaving, R, keeping merge\'s meaning on these inputs) would meet it; the program of record is the transcription and ends in budget')
        ex(cfg,'P15b2','expressible','the same transcription; with <9> first, merge\'s clause order takes 9 at once and i = 1 is reported with z held unproduced; fairness is not needed for this argument order')
    ex(cfg,'P15c','expressible','grant\'s two cases as two facts; the choice is SLD\'s first clause'+('; the table directive is C' if cfg=='tabling' else '')+'. Committed choice (not revisited) is not in the transcription: the primary leaves the second case as a choicepoint; the named variant P15c-once.pl commits with once/1 (C, 4 tokens), not R')
    ex(cfg,'P15d','expressible','holder and queue as database facts replaced by retractall/1 and assertz/1, the request and release cases as if-then-else on their conditions: the problem says this is a transcription (R tokens 0); the same text in every configuration')
    for sub in ('P16a','P16b','P16c','P16d','P16d2'):
        rr=Rtok(cfg,sub+'.pl')
        if cfg in ('plain','tabling'):
            ex(cfg,sub,'expressible with reformulation',f"succ(a, b) can be transcribed only as an evaluation (is/2) in a direction where one place is known; the problem needs it held while both are unknown (stage 1), which plain"+(' and tabling' if cfg=='tabling' else '')+" Prolog cannot do: the transcription errs at stage 1. A reformulation written for these relations (holding the succ relations as data and deciding them when a value arrives, rule 19: R in the core configuration) would keep the meaning; none was written. The program's R tokens ({rr}) are the carried-element arguments of its list walks (rule 5), not such a reformulation")
        else:
            mech='when/2 (C) delaying an evaluation in either direction' if cfg=='coroutines' else '#=/2 of library(clpfd) over unbounded integers'
            extra={'P16b':' The four contributors are posed as one conjunction (no configuration lets separate computations share unknowns), as the problem allows and records.','P16d2':' The contradiction x_n = x_1 is expressed; that the system does not detect it is a simplification result (inconsistency undetected), not a matter of expressibility.','P16c':' The two chains are one computation, as the problem requires.','P16d':'','P16a':' The three arrival orders are posed as stated.'}[sub]
            ex(cfg,sub,'expressible',f"each succ relation is transcribed and held with {mech}; the stages' facts are unifications.{extra} R tokens {rr}: only the carried previous element of the list walk (rule 5, efficiency), which does not change the meaning")

LATE=[]  # no P08 in this batch

SM=[]
for cfg in CFGS:
    for prog in ['P15a1.pl','P15a2.pl','P15b.pl','P15b2.pl','P15c.pl','P15c-once.pl','P15d.pl','P16a.pl','P16b.pl','P16c.pl','P16d.pl','P16d2.pl']:
        t=text_of[f'{cfg}/{prog}']
        stoks=sum(x['to']-x['from']+1 for x in tokens[t] if x['class']=='S')
        if cfg=='session':
            SM.append({'configuration':cfg,'program':prog,'mechanism':'wait for an undefined procedure (harnesses/swi-prolog/S/session-wait.pl), the configuration\'s mechanism, loaded by the harness before every session program','listed_at_phase_4':True,'tokens':None,
                       'note':'loaded but not exercised: every procedure this program calls is defined, so the user:exception/3 hook never fires. Its tokens are not among this batch\'s texts and were not classed here (S-mechanisms.md gives 158 by its own count); the program itself has %d S tokens'%stoks})
        else:
            SM.append({'configuration':cfg,'program':prog,'mechanism':None,'listed_at_phase_4':None,'tokens':stoks,
                       'note':'no supporting mechanism: the configuration lists none (S-mechanisms.md) and the program supplies none (0 S tokens)'})

out={'tokens':tokens,'outcomes':outcomes,'mode_differences':mode_diffs,'expressibility':EX,'late_definition':LATE,'s_mechanisms':SM}
json.dump(out,open(os.path.join(HERE,'swi-prolog.json'),'w'),indent=1,ensure_ascii=False)
json.load(open(os.path.join(HERE,'swi-prolog.json')))
print('outcomes',len(outcomes),'mode_differences',len(mode_diffs),'expressibility',len(EX),'s',len(SM))
