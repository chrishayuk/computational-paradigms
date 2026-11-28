"""Builds algol-60.json from tokens.json (classify_tokens.py), check_outcomes.*.json
(check_outcomes.py) and mode_metrics.json."""
import json, os, re
D = '~/cp-roles/classes-1D-A/algol-60-P16'
ROOT = '~/cp-roles/classifier-1D-A'
tokens = json.load(open(f'{D}/tokens.json'))
beh = json.load(open(f'{D}/check_outcomes.behaviour.json'))
mm = json.load(open(f'{D}/mode_metrics.json'))

def recpath(conf, fname):
    return f'results/algol-60/{conf}/P16/raw/{fname}'

def delta(ops, prev):
    if not ops: return None
    return {k: v - (prev or {}).get(k, 0) for k, v in ops.items()}

prev_ops = {}
outcomes = []
for r in beh:
    conf, inst, stage = r['conf'], r['inst'], r['stage']
    sub = inst.split('.')[0]; n = int(re.search(r'\.n(\d+)', inst).group(1))
    prog = sub + ('.alg' if conf == 'report' else '.a60')
    invalid = 'INVALID' in r['file']
    key = (conf, inst)
    pops = prev_ops.get(key)
    dops = delta(r['ops'], pops)
    if r['ops']: prev_ops[key] = r['ops']
    m = mm.get(f'{conf}|{inst}|{stage}', {})
    cost = ''
    if m.get('steps_stage') is not None:
        cost = f" Cost run: {m['steps_stage']} steps this stage ({m['steps_restated']} restated), name_repeat_evaluations {m['repeat']}; the steps include the output adapters that print the answer and the observe block."
    e = dict(configuration=conf, instance=inst, program=prog, record=recpath(conf, r['file']), stage=stage)
    if invalid: e['harness_fault'] = True
    common_obs = ("Unknowns: each is a Boolean known-flag and an integer slot (kn, val), printed by name when known; the unknowns not yet known are not printed as values. "
                  "Alternatives: none held (held_as none). No manual action; no intervention. ")
    recreated = (" Posed incrementally into a computation re-created for its budget (harness README 3.1, QUESTIONS A2): the earlier stages' messages were sent again to a fresh process and their output checked identical; not a reposing, no restart cost, not an intervention." if conf != 'x1sim' and stage > 1 and r['posed'].startswith('incremental') else '')
    if conf == 'x1sim' and stage > 1 and r['posed'].startswith('incremental'):
        recreated = " Received into x1sim's one live process (harness README 3.2)."
    if r['check'] == 'error':
        if stage == 1:
            e.update(reached=True, semantic='none reported', representation=None, simplification=None, identical_to_posed=None,
                     residual_size=None, execution_state=['error'],
                     residual_equivalence=None,
                     observations=f"x1sim stopped during stage 1 with the run-time error, verbatim: '{r['stderr']}' (exit status 1), before printing anything or [end]. Nothing was printed and no observe block exists. The same program completes at n = 1000 in x1sim and at n = 10000 in x1 (same text) and report; the record does not establish the cause (plausibly the X1's store or address range with arrays of about 15 x n words, but that is not shown).",
                     rule='SPECIFICATION Outcomes 1 (none reported), 3 (error, recorded verbatim)')
        else:
            e.update(reached=False, semantic='not reached', representation=None, simplification=None, identical_to_posed=None,
                     residual_size=None, execution_state=['not reached'], residual_equivalence=None,
                     rule='AMENDMENTS 3.2 (never reached because the run stopped at an earlier stage); brief, harness faults')
            if r['posed'].startswith('reposed'):
                e['observations'] = f"Posed by reposing after stage {stage-1}'s error (replayed {[1] if stage==2 else ''} ); the record's note says 'the process ended during the replay of the earlier stages (exit status 1)', with stage 1's error again ('{r['stderr']}'). The replay did not reach this stage: not reached, stopped by stage 1's error, not a failure of its own."
            else:
                e['observations'] = ("The harness recorded this stage as received incrementally 'into x1sim's live process, which holds the earlier stages', but that process had already ended during stage 2's replay; the record shows error with no error text and nothing printed. This is the fault that made the record INVALID (validate.py: after an error the next stage must be reposed). The program never received the stage: not reached, the run having stopped at stage 1's error.")
        outcomes.append(e); continue
    assert r['check'] == 'OK', r
    nb, nh = r['n_bind'], r['n_held']
    ops_txt = f" Problem operations, cumulative {r['ops']}; this stage {dops}; most examinations of one succ relation so far: {r['mostx']}."
    susp = f" Suspended: {nh} held relations ([suspended held-relations {nh}])." if nh else " Suspended: none (no relation held)."
    # per sub-problem classification
    if sub == 'P16a':
        j = (n + 1) // 2
        if stage == 1:
            e.update(semantic='complete', representation='residual', simplification='reduced', identical_to_posed=True,
                     residual_size=f'{n-1} succ relations with {2*(n-1)} occurrences of unknowns, beside the input of the same {n-1} relations ({2*(n-1)} occurrences)',
                     execution_state=['suspended'],
                     residual_equivalence=f"Equivalent: the answer and the observe block hold exactly succ(x_i, x_i+1) for i = 1..{n-1} (check_outcomes.py compares the parsed set with the posed set), which denotes x_i = x_1 + i - 1 for every integer x_1. Reduced: {n} unknowns with one free need at least {n-1} relations, and a primitive relation with fewer than two occurrences of unknowns would fix a value, so no smaller equivalent exists (x_i = x_1 + i - 1 has the same size).",
                     rule='SPECIFICATION Outcomes 1, 2 (residual; simplification reduced, cf. P07c), 3 (suspended)')
            obs = common_obs + susp + ops_txt + " Each succ relation was examined once, on arrival, and waited; nothing was eliminated between waiting relations. The arrival order changes only the order of the held list in the store (printed in arrival order); counts are identical across the three orders." + cost
        else:
            e.update(semantic='complete', representation='explicit', simplification=None, identical_to_posed=None, residual_size=None,
                     execution_state=['finished'],
                     residual_equivalence=f"Not a residual. All {n} bindings checked: x_i = i - {j} for i = 1..{n} (j = ceil(n/2) = {j}, k = 0), and no relation left held.",
                     rule='SPECIFICATION Outcomes 1, 2 (explicit), 3 (finished)')
            obs = common_obs + susp + ops_txt + f" This stage: one examination of x_{j} = 0, then each of the {n-1} succ relations examined once more, after one of its places got a value, and decided (propagation outward from x_{j}); no relation examined twice without new information." + cost
        e['observations'] = obs + recreated + ' No earlier conclusion withdrawn.'
    elif sub == 'P16b':
        mq = n // 4
        if stage == 1:
            e.update(semantic='complete', representation='residual', simplification='reduced', identical_to_posed=True,
                     residual_size=f'{n} succ relations, {2*n} occurrences of unknowns, over {n+1} unknowns, beside the input of the same {n} relations',
                     execution_state=['suspended'],
                     residual_equivalence=f"Equivalent: exactly the four contributions' succ(x_i, x_i+1), i = 1..{n}, are held (checked), which denote x_i = x_1 + i - 1. Reduced, as P16a stage 1.",
                     rule='SPECIFICATION Outcomes 1, 2 (residual, reduced), 3 (suspended)')
            obs = common_obs + susp + ops_txt + " The four contributors were posed as one conjunction in one computation (spawn_fallback, harness QUESTIONS A3), as the program's observe block also says; no separate computations exist in ALGOL 60." + cost
        elif stage == 2:
            e.update(semantic='complete', representation='residual', simplification='reducible', identical_to_posed=True,
                     residual_size=f'{n} succ relations and total = x1 + x{mq+1} + x{2*mq+1} + x{3*mq+1} + x{4*mq+1} (on the primitive decomposition 4 additions with fresh unknowns), beside the input of the same relations',
                     execution_state=['suspended'],
                     residual_equivalence=f"Equivalent: the held set is exactly the posed set (checked), so it denotes x_i = x_1 + i - 1 with total = 5x_1 + 10m (m = {mq}). Reducible: total = 5x_1 + {10*mq} is an equivalent representation with fewer occurrences of unknowns than the five-place sum, and the program did not reach it (nothing combines waiting relations).",
                     rule='SPECIFICATION Outcomes 1, 2 (residual; reducible, cf. P07b), 3 (suspended)')
            obs = common_obs + susp + ops_txt + " The total relation was examined once on arrival and waited (no place known); no succ relation was examined at this stage." + cost
        else:
            e.update(semantic='complete', representation='explicit', simplification=None, identical_to_posed=None, residual_size=None,
                     execution_state=['finished'],
                     residual_equivalence=f"Not a residual. All {n+1} bindings x_i = i - 1 and total = {10*mq} (= 10m) checked; nothing held.",
                     rule='SPECIFICATION Outcomes 1, 2 (explicit), 3 (finished)')
            obs = common_obs + susp + ops_txt + f" Stage 3 x1 = 0 propagated along the chain; each succ decided once; the total relation was examined 5 more times, once as each of its five places became known, and gave total at the last." + cost
        e['observations'] = obs + recreated + ' No earlier conclusion withdrawn.'
    elif sub in ('P16c', 'P16d') and stage < 3 or sub == 'P16d2' and stage == 1:
        if stage == 1:
            e.update(semantic='complete', representation='residual', simplification='reduced', identical_to_posed=True,
                     residual_size=f'{2*(n-1)} succ relations ({n-1} per chain), {4*(n-1)} occurrences of unknowns, beside the input of the same relations',
                     execution_state=['suspended'],
                     residual_equivalence="Equivalent: exactly the posed succ relations of both chains are held (checked), which denote each chain determined up to its first element. Reduced, as P16a stage 1, per chain.",
                     rule='SPECIFICATION Outcomes 1, 2 (residual, reduced), 3 (suspended)')
            obs = common_obs + susp + ops_txt + " Each relation examined once on arrival and waited." + cost
        else:
            e.update(semantic='complete', representation='residual', simplification='reduced', identical_to_posed=False,
                     residual_size=f'{n-1} succ relations of the y chain held, and {n} bindings x_i = i - 1; beside the input of {2*(n-1)} succ relations and x1 = 0',
                     execution_state=['suspended'],
                     residual_equivalence=f"Equivalent: bindings x_i = i - 1 for i = 1..{n} and exactly the y chain's succ relations held (checked); denotes the valid outcome (x determined, y up to y_1). Reduced: the y residual is minimal (as P16a stage 1) and the x part is values. Not identical to the posed information: the x chain was decided.",
                     rule='SPECIFICATION Outcomes 1, 2 (residual: relations remain; the explicit x part is the more explicit form of what is decided), 3 (suspended)')
            obs = common_obs + susp + ops_txt + f" Uninvolved chain: the y relations were examined 0 times at this stage (succ-y-examined unchanged at {r['ops'].get('succ-y-examined')}); each x relation examined once more and decided." + cost
        e['observations'] = obs + recreated + ' No earlier conclusion withdrawn.'
    elif sub == 'P16c':
        e.update(semantic='complete', representation='explicit', simplification=None, identical_to_posed=None, residual_size=None,
                 execution_state=['finished'],
                 residual_equivalence=f"Not a residual. All {2*n} bindings checked: x_i = i - 1 and y_i = i + 4 for i = 1..{n}; nothing held.",
                 rule='SPECIFICATION Outcomes 1, 2 (explicit), 3 (finished)')
        e['observations'] = common_obs + susp + ops_txt + f" Uninvolved chain: the x relations were examined 0 times at stage 3 (succ-x-examined unchanged at {r['ops'].get('succ-x-examined')}); each y relation examined once more and decided." + cost + recreated + ' No earlier conclusion withdrawn.'
    elif sub == 'P16d':
        e.update(semantic='complete', representation='explicit', simplification=None, identical_to_posed=None, residual_size=None,
                 execution_state=['suspended'],
                 residual_equivalence="The valid outcomes are none (x_n = n - 1 /= 0). The program printed no [answer] and its observe block says 'no solution: a relation was found not to hold, and nothing held was withdrawn or changed': the empty set reported as such (answer completeness: reported none, yes). Representation taken as explicit (no solution given as values); it is not a residual.",
                 rule='SPECIFICATION Outcomes 1 (complete: none reported as none), 3 (suspended: held work remains, read from [suspended])')
        e['observations'] = (common_obs + susp + ops_txt +
            f" Contradiction detected at stage 3, by one examination of x_{n} = 0 against the known x_{n} = {n-1} (equation-examined +1, no succ examined), with no step count of its own (the cost stage figure includes printing the observe block). The y chain: its {n-1} succ relations are still held and reported as suspended, untouched (0 examinations), and the x bindings x_i = i - 1 are still printed as [bind] in the observe block, although the conjunction has no solution; the suspended state is held work that can no longer lead to a solution. Withdrawn: stage 2's answer (x_i = i - 1, y held) is withdrawn by this stage; the program showed it by printing no answer and 'no solution', while keeping the bindings in its store and observe block." + cost + recreated)
    elif sub == 'P16d2':
        e.update(semantic='complete', representation='residual', simplification='inconsistency undetected', identical_to_posed=True,
                 residual_size=f'{2*(n-1)} succ relations and x{n} = x1, {4*(n-1)+2} occurrences of unknowns, beside the input of the same relations',
                 execution_state=['suspended'],
                 residual_equivalence=f"The held set is exactly the posed set (checked): the x chain gives x_{n} = x_1 + {n-1}, and with x_{n} = x_1 this needs {n-1} = 0, false, so the residual denotes the empty set, which is the valid outcome (none). Equivalent, so complete; the program has not reported that there are none (it printed the held relations as its answer, with no 'no solution'): inconsistency undetected, as P07f.",
                 rule='SPECIFICATION Outcomes 1, 2 (residual; inconsistency undetected, cf. P07f), 3 (suspended)')
        e['observations'] = (common_obs + susp + ops_txt + f" Contradiction not detected: x{n} = x1 was examined once on arrival and waited (no place known); nothing combines waiting relations (no elimination is written). The y chain is held unchanged, 0 examinations." + cost + recreated + ' No earlier conclusion withdrawn.')
    e['reached'] = True
    # order keys
    order = ['configuration', 'instance', 'program', 'record', 'stage', 'reached', 'semantic', 'representation', 'simplification',
             'identical_to_posed', 'residual_size', 'execution_state', 'residual_equivalence', 'observations', 'rule', 'harness_fault']
    outcomes.append({k: e[k] for k in order if k in e})
# fix key order for error entries too
order = ['configuration', 'instance', 'program', 'record', 'stage', 'reached', 'semantic', 'representation', 'simplification',
         'identical_to_posed', 'residual_size', 'execution_state', 'residual_equivalence', 'observations', 'rule', 'harness_fault']
outcomes = [{k: e[k] for k in order if k in e} for e in outcomes]

expr = []
for conf in ['report', 'x1', 'x1sim']:
    base = ("ALGOL 60 has no unknowns or relations of its own; each relation is held in a store written for this problem's own relations "
            "(rule 19: R, core configuration), and its evaluator computes every place from the others and tests a fully known relation (P). "
            "The holding (known-place tests, wait verdicts, the store, occurrence lists and queue) is R. It keeps the relations' meaning on every input "
            "the problem and its variants use: the constants are read at their stages and every place of each relation can be computed, so other k give correct values.")
    if conf == 'x1sim':
        base += " x1sim runs the same text as x1; its error at n = 10000 is an execution result (stage 1 error), not a matter of expressibility."
    expr.append(dict(configuration=conf, subproblem='P16a', direction='succ(a, b): b from a', expressibility='expressible with reformulation',
                     reason=base + " Used forward (x_i+1 from x_i, from x_j upward) at stage 2."))
    expr.append(dict(configuration=conf, subproblem='P16a', direction='succ(a, b): a from b', expressibility='expressible with reformulation',
                     reason=base + " Used backward (x_i from x_i+1, from x_j downward) at stage 2; the same evaluator serves both directions."))
    expr.append(dict(configuration=conf, subproblem='P16b', direction=None, expressibility='expressible with reformulation',
                     reason=base + " The four contributors cannot be separate computations sharing unknowns, so they are posed as one conjunction (spawn_fallback, harness QUESTIONS A3), which the problem allows and which is recorded; the six-place total relation is held the same way."))
    expr.append(dict(configuration=conf, subproblem='P16c', direction=None, expressibility='expressible with reformulation',
                     reason=base + " Both chains are in one computation, one store, as the problem requires; nothing in the program separates them."))
    expr.append(dict(configuration=conf, subproblem='P16d', direction=None, expressibility='expressible with reformulation',
                     reason=base + " The contradiction x_n = 0 is found by the evaluator's test of a fully known relation (P)."))
    expr.append(dict(configuration=conf, subproblem='P16d2', direction=None, expressibility='expressible with reformulation',
                     reason=base + " The held residual keeps the meaning (it denotes the empty set); what is not written is elimination between waiting relations, so the contradiction is left undetected. That is a simplification result (inconsistency undetected), not a change of meaning, so no meaning-changing reformulation or supporting code is involved."))

smech = []
for conf, ext in [('report', '.alg'), ('x1', '.a60'), ('x1sim', '.a60')]:
    for p in ['P16a', 'P16b', 'P16c', 'P16d', 'P16d2']:
        smech.append(dict(configuration=conf, program=p + ext, mechanism='none', listed_at_phase_4=None, tokens=0,
                          note="No S tokens. harnesses/algol-60/S-mechanisms.md lists none for any configuration, and the program supplies none: its holding layer (occur, give, decide, examine's holding part, propagate, pose and their store) is written for this problem's relations (succ, x = k, and the sum or equality of the sub-problem) and is R by METRICS rule 19." + (" Same text as x1." if conf == 'x1sim' else '')))

out = dict(tokens={k: v for k, v in tokens.items()}, outcomes=outcomes, mode_differences=[], expressibility=expr, late_definition=[], s_mechanisms=smech)
json.dump(out, open(f'{D}/algol-60.json', 'w'), ensure_ascii=False, indent=1)
print(len(outcomes), sum(1 for o in outcomes if o.get('harness_fault')))
