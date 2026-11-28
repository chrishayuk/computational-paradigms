# Classifier 1D-A: swi-prolog, P15 and P16. Notes

Output: `swi-prolog.json` in this folder. It holds the token classes of the 32
distinct texts of `TEXTS-1D-P15-P16.tsv`, each classed once under its first
path. It also holds 300 outcome entries (every stage of all 140 behaviour runs
in the logs), 26 mode differences, 55 expressibility judgements and 60 S
entries. `late_definition` is empty because this batch has no P08.

Scripts, all in this folder and all read-only on the repository:

- `classify_tokens.py`: classes the token files by construct.
- `check_p16.py`: parses every P16 answer, solves the held succ relations by
  union-find with offsets, and compares the result with the valid outcomes.
- `gen.py` and `gen_rest.py`: build the JSON.
- `show.py`, `summ.py`, `compact.py`, `c2.py`: readers.

No program or system was run.

## Token classes: constructs that were hard to class

1. **Reading a stage's constant** (`memberchk(x1_value(K), Cs)`) is classed
   **P**, as the stage's information, by rule 1: removing it changes the
   solutions. It could also be read as H, a stand-in for posing (rule 13),
   since it is the program's side of the harness contract. I chose P because
   it is not a fixed harness call and it computes what the report depends on.
2. **Clause terminators.** No rule names the class of `.`. I gave it the
   class of the clause it closes (rule 10): P for definition clauses, R for R
   clauses, and H for `stage/3` and `query/2` clauses, whose head and `:-`
   are H (harness README 12). A classifier who gives `.` to the last body
   goal instead will differ by one token per stage clause.
3. **Mode dispatch in `successor/2`, `successor_known/2` and `sum/3`**
   (`nonvar(A), !`): classed **C**.
   - Rule 1: removing the test and cut changes only errors and choicepoints.
   - Rule 2: it is a guard beyond the case's own head (succ has no cases),
     with a red cut.
   - The evaluations themselves (`B is A + 1`, `A is B - 1`) are P (rules 8
     and 19: every direction of the relation is P).
   - Rule 19 would make the tests of which places are known **R**, but it is
     written for imperative programs that hold undecided relations. I think
     it is ambiguous whether it reaches a Prolog mode dispatch. This is the
     most likely place for a dispute: 6 tokens per plain/tabling P16 text,
     23 in P16b.
4. **`pairs/3` and `succ_chain/2`**, the list walks that carry the previous
   element: classed **R** by rule 5, an extra argument added for efficiency.
   - The program's own provenance says why the argument is there: "carrying
     the previous element as an argument so that first-argument indexing
     keeps it deterministic".
   - The entry clauses `pairs/2` and `succ_chain/1` are P, except for their
     call of the 3-ary or 2-ary version, which is R.
   - The `successor(A, B)` goal inside `succ_chain/2` is P (rule 10).
   - These are all the R tokens of the batch: 47 per P16a text and 33 per
     P16c, P16d and P16d2 text.
   - A classifier who treats the whole walk as stating the stage's
     information will class them P.
5. **Code that poses a stage's relations in their stated order** is classed
   **P**, as the information of the stage. That covers `pairs/2`,
   `arrival/3`, `odd_even/3`, `post/1`, `contribution/3`, `length/2` and
   the index arithmetic of P16b stage 2. The problem states the relations
   and the three arrival orders, so this is not an enumeration the problem
   does not state (rule 6). An R reading ("definitions the problem does not
   give") is possible.
6. **`:- use_module(library(clpfd))`** is classed **P** (rule 12): the
   library outside the core gives `#=` its meaning, and is listed under
   external mechanisms. No rule names the class of an import directive. C
   or H are both arguable.
7. **`:- dynamic holder/1, queue/1`** (P15d) is classed **P**. Rule 11 does
   not apply, since both relations are defined and the declaration does not
   change how an undefined relation behaves. It makes the problem's named
   quantities replaceable. The systems file says it is control only where it
   changes undefined behaviour.
8. **The other directives and control calls:**
   - `dif/2` is P: it is the problem's disequality.
   - `freeze/2`, `when/2` and `once/1` are C. The goal inside each is
     classed on its own (rule 10), and the comma before that goal goes with
     it (rule 20).
   - `:- table` is C.
   - The plain `\=` guards of merge are P (rules 2 and 9): both places are
     always known there.
9. **Session.** The session texts are shared with constraints. The session
   S mechanism (`S/session-wait.pl`) is not in their text, so no token's
   class differs, and no text is classed separately.

## Outcomes: what was hard

1. **P15b2 in coroutines, constraints and session** (`I = 1, M = [9|Z],
   freeze(Z, zeros(Z)), dif(Z, [])`):
   - Semantic: complete. i is a positive integer, and the problem says this
     is complete for i whatever m holds.
   - Representation: **residual**, because the answer carries held goals,
     although i itself is explicit.
   - Simplification: **reducible**, since `dif(Z, [])` is implied by
     `zeros(Z)` under the greatest reading. Not identical to the posed
     information.
2. **P15b in tabling** fails with no answer. I classed it **unsound**: it
   reports none where valid outcomes exist under the stream reading.
   Representation explicit (the empty set).
3. **P15b in plain, coroutines, constraints and session** ends in budget
   with i unbound. That is **none reported**, as the problem file itself
   says.
   - Representation is null.
   - The prefix of zeros held at the budget is an observation, not a report
     of i.
4. **"Not reached"** is given as `semantic: "not reached"` and
   `execution_state: ["not reached"]`, with `reached: false` (AMENDMENTS
   3.2). Neither is a class of the specification's tables. In every plain
   and tabling P16 run, stages 2 and 3 are not reached: the replay of stage
   1 raises is/2's instantiation error.
   - The record's `restart_cost_source` says the replay was "stopped by
     budget".
   - It was in fact the error; the budget was not exhausted. This is a
     wording fault of the harness.
5. **identical_to_posed** is set true where the relations are held as posed
   and nothing else was done. That covers clpfd too: the propagators are
   rendered back as the posed `A+1#=B`, with unbounded domains. A classifier
   could argue that a clpfd store is always a transformation.
   - P16c and P16d stage 2 are false: the x chain was decided, and the y
     chain is held unchanged.
   - P16d2 stage 2 is true: x_n is identified with x_1 by unification.
6. **P16b stage 2** is **reducible**. `total = 5x_1 + 10m` is smaller than
   the 4 primitive sums (coroutines) or the one compound `#=` with 6
   occurrences (constraints).
7. **P16d stage 3 and P16d2 stage 2:**
   - P16d stage 3 fails: complete (the empty set, reported as none),
     representation explicit, simplification null. The stage-2 conclusion is
     withdrawn, shown by failure, and the y bindings are undone.
   - P16d2 stage 2 holds the inconsistent cycle: complete, residual,
     **inconsistency undetected**, as in P07f.
8. **Storage-mode faults** (in `mode_differences`):
   - **Coroutines P16 storage runs (21 stages).** In 16 of 21 storage
     records, a stage that the behaviour and cost runs answer fails with no
     answer (P16a stage 2 at 8 of 9 instances, P16b stage 3, P16c stage 2,
     P16d n = 1000 and 10000 stage 2). The later stage is then not reached.
     - The storage steps differ from the behaviour steps (for example 794
       against 1404).
     - So the instrumentation changed the computation, although the harness
       says storage steps equal behaviour steps. I have classed them as
       recorded (unsound or not reached) and noted them as a fault of the
       instrumentation (PROTOCOL, Modes).
   - **Constraints P16c n = 100, storage, stage 3** fails in the same way
     (225 steps against 5572).
   - **The P15b storage runs** of coroutines, constraints and session record
     `error` with a harness fault: the event at the budget was unreadable.
     The event itself says budget, so the semantic class agrees. These are
     flagged `harness_fault: true`.
   - **The `.INVALID.json` record** (session P15a2 storage) has impossible
     step figures (restated −42, a between-answers figure of −93). It is
     classed the same as behaviour, and listed with `harness_fault: true`.
   - **Plain P15b storage** has null steps and an empty observation. The
     class is the same as behaviour; the steps are unavailable, not 0.
9. **No cost record differs** from behaviour on any axis. There are no
   `raw-rerun-m2/` records and no `rerun-m2-log.tsv`, and P13's rule does not
   arise in this batch.
10. **P15c primary.** G = a is complete, with alternatives pending: the
    second case stays as a choicepoint, so the choice is not committed. The
    `once/1` variant is finished. Commitment is recorded as an observation,
    since the any-one outcome is the same.

## Rules I think ambiguous

- **Rule 19** (see token note 3): whether it reaches a Prolog mode dispatch.
- **Rule 5 against idiom:** an argument added "for determinism" is efficiency
  by rule 1, but it is a standard Prolog idiom (see token note 4).
- **Clause terminators and import directives** have no rule (token notes 2
  and 6).
- **Fairness and expressibility:**
  - P15b adds a requirement, fairness, that is not in any definition. I
    judged P15b *expressible with reformulation* in every configuration,
    since a fair merge would be needed, and P15b2 *expressible* where
    zeros can wait.
  - plain and tabling cannot read zeros as the greatest relation, so P15b2
    is *expressible with reformulation* there.
  - plain and tabling P16 are *expressible with reformulation* (a holding
    layer under rule 19), but no such program exists.
  - "The program of record" in the expressibility table presumes the
    reformulation was written. Here it was not.
- **The specification has no representation class for an empty set
  reported as empty, or for none reported.** I used `explicit` and null.

## Files read outside the brief's list

- The brief itself, `~/cp-roles/briefs/classifier-1D-A-swi-prolog-P15-P16.md`,
  as instructed.
- The tool saved its output of `harnesses/swi-prolog/README.md` (an allowed
  file) to a file under `~/.claude/projects/.../tool-results/`, which I then
  read. That file is only a copy of the allowed README.
- Nothing else. The memory index shown at the start of the session was put
  in my context automatically; I did not open it.

Not read:

- `programs/swi-prolog/README.md`, which the program comments cite.
- `calibration/`, `reviews/`, `variants/` and `transcripts/`.
- Any `classes*` folder, `results/*/*/*.md` or `BATCH-*.md`.
- Other systems' folders, `harnesses/QUESTIONS.md` and `harnesses/README.md`.

Listing `results/swi-prolog/` showed the names of the `classes`,
`classes-1B` and `classes-1C` folders. I did not open them.

## Summary

**Tokens.** The 32 distinct texts have 7470 tokens: P 5163, H 1593, R 438,
C 276, S 0.

| configuration | problem | P | C | R | H | S |
|---|---|---|---|---|---|---|
| plain | P15 | 1027 | 4 | 0 | 237 | 0 |
| plain | P16 | 876 | 47 | 146 | 363 | 0 |
| tabling | P15 | 1027 | 56 | 0 | 237 | 0 |
| tabling | P16 | 876 | 47 | 146 | 363 | 0 |
| coroutines | P15 | 1049 | 22 | 0 | 237 | 0 |
| coroutines | P16 | 970 | 151 | 146 | 363 | 0 |
| constraints | P15 | 1049 | 22 | 0 | 237 | 0 |
| constraints | P16 | 781 | 0 | 146 | 318 | 0 |
| session | P15 | 1049 | 22 | 0 | 237 | 0 |
| session | P16 | 781 | 0 | 146 | 318 | 0 |

Each row counts every program of the configuration, shared texts included.

**Outcomes.** There are 300 stage entries from 140 behaviour runs:

| semantic class | stages |
|---|---|
| complete | 191 |
| none reported | 47 |
| not reached | 60 |
| unsound | 2 |

- The 47 none reported are 45 plain and tabling P16 errors at stage 1 and 2
  budgets in P15b.
- The 60 not reached are all in plain and tabling P16.
- The 2 unsound are tabling P15b and P15b2.

By configuration:

- **Coroutines, constraints and session:** complete everywhere except P15b
  (budget). P16d2 is inconsistency undetected at its stage 2. P16d stage 3
  detects the contradiction.
- **Plain and tabling:** P15a, P15c and P15d are complete. P16 errs at stage
  1 and the later stages are not reached.

By representation:

| representation and simplification | stages |
|---|---|
| explicit | 91 |
| residual, reduced | 81 |
| residual, reducible | 12 |
| residual, inconsistency undetected | 9 |
| none (null) | 107 |

**Mode differences.** All 26 are in storage runs, and cost runs agree
everywhere:

- 22 in coroutines: 21 P16 storage stages that fail or are not reached (an
  instrumentation fault), and the P15b harness fault.
- 2 in constraints: P16c n = 100 stage 3 and the P15b harness fault.
- 2 in session: the P15b harness fault and the INVALID P15a2 record.

**Expressibility.**

- Coroutines, constraints and session: every sub-problem expressible except
  P15b (with reformulation).
- Plain and tabling: P15a1, P15a2, P15c and P15d expressible; P15b, P15b2 and
  all of P16 expressible with reformulation.

**S mechanisms.** No program supplies any. In session only, the listed
mechanism "wait for an undefined procedure" is loaded but never exercised.
