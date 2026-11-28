# Classifier 1D-A, python, P16: notes

Classes are in `python.json`, beside this file. The scripts that produced and checked them are here too. They read only token files and records, and run no program:

- `classify.py`: the token spans, construct by construct. It writes `tokens.json`.
- `verify.py`: checks every stage of every P16 record against the valid outcomes, in all three modes. It covers 459 stage-attempts and found 0 discrepancies.
- `gen.py`: builds `python.json`.
- `modes.py`: compares cost and storage runs with the behaviour runs.
- `summ.py`, `brief.py`, `dump.py`: helpers for reading.

The texts are the 11 of `TEXTS-1D-P16.tsv`. stdlib-concurrency P16a, P16c, P16d and P16d2 are the core texts. No token's class would differ between the two configurations, because those programs use no threading. So they are classed once, under `core/`.

## Constructs that were hard to class

1. **Is the holding code in core and stdlib R or S? (the main judgement, rule 19)**
   - **What the code is.** The functions `place`, `examine`, `propagate` and `post` work with the stores `known`, `held`, `watching`, `news`, `numbered` and `failed`. They name no relation of the problem. `examine` looks up the relation's name in `EVALUATOR`, applies that evaluator to whatever places it is given, and records the result. `propagate` and `post` are a watch-list propagation queue in the style of Waltz and Mackworth, as the program's own provenance says.
   - **Why I classed it S.** Rule 19 names "a propagator" as its example of code that is general over relations and reusable from one problem to another. This code would run unchanged with P02's or P07's evaluators. So I classed it **S**, a mechanism the program supplies itself, which is not listed at phase 4. That is 317 tokens per text.
   - **What I kept as R.** `EVALUATOR`, the table that binds the problem's relation names to their evaluators, is R, because it is written for this problem's relations.
   - **This disagrees with the author.** The program's header says R.
   - **Consequence.** By rule 19 the core and stdlib programs then belong to an extended configuration named by this mechanism. I record this rather than move them.
   - **The alternative reading.** If the code is read as R, then for every core and stdlib text R rises by 317 and S falls to 0. For example, core P16a would be R = 399, S = 0. This is **classification-sensitive**.
2. **Extended's `Relation` class.** It is a goal wrapper over the listed queue: it dereferences the places, calls the evaluator, and then waits, records a failure or binds. It is generic over evaluators, and the same class is in extended P02, P06, P07 and P09e. I found that with `grep`; I read none of those files except core P07b.
   - For the same reason as point 1, it is **S**, program-supplied: 185 tokens, plus 5 for the `failed` list it writes.
   - Its `q.wait` inside is therefore S, not C.
   - `Relation.__repr__` is **H** (an output adapter): it only renders relations for `observe()` and for the printed report.
3. **The call that posts a relation.** In core this is `post(...)`; in extended it is `q.wait(Relation(...))`.
   - The call tokens are **C**. S-mechanisms.md says a freeze call is C. I read core's `post` the same way, as the entry that decides when the relation is examined.
   - The relation inside the call is **P**, because it is the stage's information.
   - Any `st.constants[...]` inside, with the comma before it, is **H** (rule 20).
   - `q.run()` and `q = Queue()` are **C**.
   - Another classifier could reasonably class the whole post statement P, since it states the relation.
4. **The evaluators `succ`, `equal` and `plus`.** These follow rule 19's split.
   - The tests `if a is not None ...` and `return None` are **R**.
   - The returns that compute a place or test the relation, and the `def` headers, are **P**.
5. **`report`.**
   - **`if failed:` is P.** Removing it would change what P16d reports (rule 1), and it decides which result is reported, so rule 13 does not let it be an adapter.
   - **The rest is H.** That covers the header, the `print` of "no solution", `elif any(...)`, `told = ...`, `if told:` and `cp.answer`.
6. **Smaller choices.**
   - **Imports.** `from S.suspend import ...` is S (11 tokens). It is the listed mechanism's interface; the mechanism itself is 537 tokens, counted once per configuration. `import threading` is C, and threading is listed as an external mechanism.
   - **The lock.** `store = threading.Lock()` and the `with store:` headers are **C** (synchronisation). Rule 10 applies to the `with store:` inside `post`: the propagator's body under it stays S.
   - **The unknowns and orders are P.** That covers `x()`, `y()` and `unknown()`, including extended's lazy creation of each Var, and `arrival()`, which is an enumeration the problem states (rule 6).
   - **`unknowns = {}` in extended is R.** It is a name-to-Var table the problem does not give.
   - **The contributors are P.** These are `C1`..`C4` and `contribute`, the problem's four separate computations. The harness README says they are not H.
   - **`sizes` is P where it is m = n/4.** The parts that read `st.params` are H.
   - **The query lists are P.** These are `unknowns = [...]` and `names = [...]`, the unknowns the query asks for.
   - **Layout tokens.** An INDENT goes with the block header before it (rule 10). A DEDENT goes with the statement after it (rule 20).

## Outcomes that were hard to class

- **P16d, stage 3.** I classed it complete / explicit (an empty set reported) / suspended.
  - **What the program does.** It tests x_n = 0 against the known x_n = n−1, records the failure under "relations found not to hold" (registered with `cp.held`, so `observe()` reads it), prints "no solution" and gives no `cp.answer`.
  - **What it leaves.** The bindings x_i = i−1 stay in place. The y chain's n−1 relations stay held, which is why the state is *suspended*.
  - **Why it is classification-sensitive.** If only the readable bindings are taken as the report, the report denotes an invalid outcome and the stage is *unsound*.
- **P16b, stage 2.** I classed it *reducible*. The four `+` relations, with t1..t3 existential, are equivalent to total = 5x_1 + 10m, which is two primitive relations. I flagged it *identical to posed: true*, because the program holds exactly the primitive decomposition it posed.
- **P16c and P16d, stage 2.** The x values are explicit, but the y chain's relations remain to be decided. I classed the stage on the residual: *reduced*, *identical: false*.
- **P16d2.** stages.json numbers the problem file's stage 3 as stage 2. Stage 2 is complete / residual / *inconsistency undetected* / suspended, as P07f.
- **P16b, stage 1.** I classed the stage jointly, as *suspended*. The relations are held in the store that main registered. C1..C4 each finished with no answers.

## Records, modes and rules

- **Records.** I found no `INVALID` records, no `raw-rerun-m2/` folder, no budget, no timeout and no error.
- **P13's rule.** It never applies, because no run was stopped by a limit. I gave no `outside_protocol` entries.
- **`mode_differences` is empty.** No cost or storage stage differs in classification from its behaviour run.
- **One difference that is not a classification.** In stdlib P16b at n = 1000 and n = 10000, the cost and storage runs hold the same set of relations, but under different numbers, because the threads interleave differently.
- **Late definition (P08).** It is not in this batch, so `late_definition` is empty.

## Rules I think are ambiguous

- **Rule 19's test "general over relations".** In an imperative program, almost any holding code can be written table-driven. The rule does not say whether dispatching through a table of the problem's own evaluators is enough to make the code general. That decides about 300 tokens per program, and whether the configuration is core or extended.
- **Rule 13 against SPECIFICATION's "reported".** Rule 13 allows a printed contradiction to be an adapter, while SPECIFICATION's "reported" is defined only through `observe()` and `cp.answer`. Together they leave P16d's stage 3 open.

## Files read outside the brief's list

- **The brief itself.** It is in `~/cp-roles/briefs/`, and the caller gave it to me.
- **A copy of an allowed file, under `~/.claude`.** The tool saved its own output of `harnesses/python/README.md`, which was too long to display, at `~/.claude/projects/.../tool-results/bqb5v7kpw.txt`, and I read it there. It is a copy of an allowed file, but its path is under `~/.claude`.
- **The auto-memory index.** The session context showed `~/.claude/.../memory/MEMORY.md` without my asking. I did not open it.
- **Other programs.** I read `programs/python/core/P07b.py`, and grepped the program folders for `def propagate` and `class Relation`. I did this to judge rule 19's "reusable"; the brief allows the programs.
- Nothing else outside the list was read: not calibration, reviews, variants, transcripts, earlier classes, or the author's notes.

## Summary

**Tokens.** Over the 11 distinct texts there are 10,576 tokens:

| class | tokens |
|---|---|
| P | 3,877 |
| S | 2,907 |
| H | 2,454 |
| R | 1,031 |
| C | 307 |

Per configuration, over its five programs, with shared texts counted in each:

| configuration | P | C | R | S | H | total |
|---|---|---|---|---|---|---|
| core | 1,582 | 76 | 466 | 1,585 | 995 | 4,704 |
| stdlib-concurrency | 1,584 | 97 | 466 | 1,585 | 995 | 4,727 |
| extended | 1,899 | 186 | 427 | 1,005 | 1,224 | 4,741 |

In extended, 55 of the S tokens are the listed queue's import lines; the remaining 950 are the program-supplied Relation wrapper.

**Outcomes.** There are 153 stage entries over 63 behaviour runs (21 per configuration). Every one is semantically *complete*:

| count | representation | simplification | execution state | stages |
|---|---|---|---|---|
| 81 | residual | reduced | suspended | stage 1 of every sub-problem; stage 2 of P16c and P16d |
| 9 | residual | reducible | suspended | P16b stage 2 |
| 9 | residual | inconsistency undetected | suspended | P16d2 stage 2 |
| 45 | explicit | — | finished | P16a stage 2, P16b stage 3, P16c stage 3 |
| 9 | explicit (empty set reported) | — | suspended | P16d stage 3: contradiction detected, y chain still held |

**Other observations.**
- The uninvolved chain is never examined, at stage 2 or stage 3.
- Each relation is examined once at arrival and once when its first value is known. The exception is the `+` relations of P16b, examined twice at stage 3.
- No budget, timeout or error occurred, and no conclusion was withdrawn except stage 2's x values in P16d.
- **Expressibility.** I judged every configuration and sub-problem *expressible with reformulation*.
- **S mechanisms.**
  - core and stdlib: one program-supplied propagator, 317 tokens.
  - extended: the listed suspension queue (11 tokens in each program, 537 tokens in the mechanism itself) and the program-supplied Relation wrapper (190 tokens).
