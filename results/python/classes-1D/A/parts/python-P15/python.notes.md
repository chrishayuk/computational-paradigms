# Classifier 1D-A, python, P15: notes

Classes are in `python.json` next to this file. The span-start lists for each text are in `spans/`. `build.py` turns them into spans and checks that every token is covered exactly once. `assemble.py` writes `python.json`, and it also checks every answer of every run against the valid outcomes, which it computes from the problem file's cases. `summarize.py` and `compare_modes.py` read the records. `records-summary.txt` is their output.

## Conventions I applied throughout

- **Layout tokens.** NEWLINE ends the statement it closes, and goes with it. INDENT and DEDENT are separators, so they take the class of the construct that follows (rule 20). That includes the INDENT left behind by a removed docstring. DEDENTs at the end of a file have nothing after them, so they take the class of the construct they close, which is the stage loop (H).
- **Constants-block entries** are P: they are the stage's information (harness README 7).
- **`st.constants[...]` reads are H** (harness README 7.3). This splits a call such as `merge(st.constants["FIRST"], ...)` into P, H, P pieces. By rule 20, the comma before a read is H.
- **The bindings dict.** `known = {}` together with `known["m"] = m` is H (rule 13) when its only role is to hand observe() an answer already computed. In stdlib P15c the dict is the channel the request threads use to give g back to `grant`, so it is not an adapter: it is R. In stdlib P15b it is the layer's store, so it is S.
- **Conversion functions** (`stream()`, `cons()`, `sequence()`) are R. They turn the given tuples into the program's representation: a definition the problem does not give. The encoding values themselves are P (vocabulary, rule 15): `NIL = ()`, `Cell`, and tuples `(h, t)`. The Python systems file defines no encoding, so rule 15 applies by analogy only. This is a judgement, and the other classifier may class the conversions as P.
- **Delays and forces in core P15b/b2** are C. These are the `lambda:` around a case's body and the `rest()` calls. Removing them changes only termination (rule 1, delay as in the C list). `zeros` returns `(0, zeros)`: the delay there is just an unevaluated name with no construct of its own, so it stays P.
- **Any-one and all queries.** `next(...)`, `break` after the first solution, and `for x in generator` are all P (the query). A call to S's `search` is C (a search directive). So in ext P15a2 the for-loop header is C even though it also expresses the all query.
- **Posting goals** with `q.wait(...)`, `q.run()`, `pose(...)` and `settle()` is C (explicit scheduling, thread calls). The goal it posts, `Goal(name, rel, args)` or `("merge", args)`, is P: it is the problem's conjunct.
- **Rule 19 split** in the evaluators of ext and stdlib P15b/b2 (merge, position, plus, equal):
  - R: the deref or place reads, the "is it known" tests, and the return of a Var or None meaning "wait".
  - P: the case heads, computing a place, and testing a fully known relation.
- **Guard a ≠ ⟨⟩ in merge's case 4** is left out in every P15b/b2 program. I counted it as one omission per program (rule 4) and gave no tokens R, because the case has no introducing tokens. In all those programs case 4 is unreachable: case 2 returns on b = ⟨⟩ and case 3 on b ≠ ⟨⟩. Omissions: core b, b2; ext b, b2; stdlib b, b2 (6 in all, 1 each).
- **`if m == NIL: return None/False` in position** ("no case holds of ⟨⟩") is R, as a case the problem does not give. Rule 1 could also make it C, since without it an unpack error would replace a failure. This is ambiguous.
- **`if failed:` in `report()`** decides whether a solution or "no solution" is reported. That is not an adapter (rule 13), so I classed it R together with the extra case it serves. The print and `cp.answer` are H.
- **`stack = []`** in ext a1/a2/c exists only so that the search's choice points can be registered, so I classed it H. **`binder = Queue()`** and **`trail = []`** belong to the program's own unifier (S).
- **`differ`** (≠ as a goal, negation as failure on ground terms) in ext P15a is P: it is the problem's connective ≠. Its trail bookkeeping is inside it.
- **Imports.** `from S... import` lines are S; they are the program's use of the listed mechanism. In stdlib P15b/b2, `import threading` is S because it serves the S layer. In stdlib P15c/d it is C. Either way threading is an external mechanism.

## Hard or ambiguous cases

1. **P15b in ext and stdlib.** i is never bound, but observe() reads held relations. In ext these are 1,054 `+(j, 1, j')` goals; in stdlib they are 75 `+` threads. That is state the program would act on later, so by SPECIFICATION it could count as a reported residual. Taken alone, the registered chain denotes every integer i, which would make it *unsound* or *undetermined*. The merge, position and zeros goals on the ready queue are not registered, so they are not reported. I followed the problem file's explicit classing of an unfair merge, "none reported with budget". Another reader could class these as residual / undetermined.
2. **Core P15b** stops with RecursionError at depth about 995, not at the budget the problem file expects. I classed it *error* (systems/python/measurement.md, 5).
3. **P15b2 in ext and stdlib** never calls `cp.answer`, because the scheduler never returns while zeros goes on. i = 1 is in the registered bindings at the budget. SPECIFICATION's "reported" rule names P15b, so I classed these *complete*, with execution state *budget*.
4. **Committed choice in P15c.** Core and ext report the first fact but keep the second: the generator is pending, and two choice points stay on the search's stack. Nothing revisits them, but they are retained, so the state is *alternatives pending*. Stdlib commits for real: a lock that is never released, nothing held. Which thread wins depends on scheduling; 'a won in all three runs.
5. **Merge in the P15b programs** commits to the first applicable case (a `return`, or committed choice). With a depth-first order that is what makes it unfair. I kept the case structure P: for an any-one query it is a valid way to transcribe merge in the direction used. It is not a red cut that I could separate as its own construct.
6. **stdlib P15b/b2's thread layer** (told, hold, pose, settle, place, fresh, RELATION, the stores) is general over relations, so it is S by rule 19. Rule 19 says S code puts a program in *extended*, but this program sits in stdlib-concurrency, whose phase-4 list admits no S. I report this as S, a mechanism not listed at phase 4. The results should note the configuration consequence. By contrast, stdlib P15d's synchronisation is written only for this problem's requests, so it is C.
7. **ext P15b/b2's `Goal` class** is general over relations, so I classed it S (118 tokens with `failed`). The author names only the listed suspension queue as S.
8. **ext P15c's `NIL = ()`** is defined and never used. I classed it R, but by rule 1 it is neither P nor C.
9. **stdlib P15d's `pose(p)` at the stage call sites** is P: it is the stage's information, "p requests". In stdlib P15b the same kind of call site is C, because there the goal tuple carries the P. The difference is deliberate, but it is a judgement.
10. **Expressibility of stdlib P15b/b2 and P15c.** I judged them from the configuration, not from the program of record. Core's approach is available in stdlib-concurrency, so P15b is *expressible with reformulation* and P15c is *expressible*, even though the programs of record use S (P15b) or a reformulation with threads (P15c).

## Texts shared between configurations

- core P15a1/a2 are the same texts as stdlib-concurrency P15a1/a2, and core P15d is the same text as extended P15d.
- No S mechanism differs between them (extended P15d imports nothing), so each was classed once, under its core path.

## Records

- There are 54 records: 3 configurations × 6 instances × 3 modes, every one matching a line of `logs/1D-*-P15.tsv`, with exit 0.
- There are no `*.INVALID.json` records and no `raw-rerun-m2/` folders. `results/python/rerun-m2-log.tsv` does not exist at this commit. P13's rule does not apply.
- Late definition (P08) is not in this batch, so `late_definition` is [].
- The cost and storage runs agree with the behaviour runs on every answer and every execution state.
- The only difference is stdlib P15b, in the number of relation threads waiting at the budget: 75 in behaviour, 74 in cost, 14 in storage. That is thread scheduling. It is listed in `mode_differences` with the same classification on both sides.

## Files read outside the brief's list

- The brief itself, `~/cp-roles/briefs/classifier-1D-A-python-P15.md`, which I was told to read.
- Long command outputs were saved by the tool host under `~/.claude/projects/.../tool-results/`, and I read them back. They held only text from allowed files (`systems/python/README.md` with `measurement.md`, and `harnesses/python/README.md`).
- The session's opening context showed me the contents of a memory index under `~/.claude/projects/...`. I did not open it, and I did not use it.
- Nothing else: no calibration, reviews, variants, transcripts, earlier classes, author notes or other systems' folders were read.
- I did not read the probe sources in `systems/python/probes/`, `harnesses/python/runtime.py`, `run`, `check`, `constants.py`, `S/propagate.py` or `harnesses/QUESTIONS.md`, though the brief allowed them.

## Summary

**Tokens:** 15 texts, 10,247 tokens.

| class | tokens |
|---|---|
| P | 3,632 |
| C | 521 |
| R | 1,193 |
| S | 1,908 |
| H | 2,993 |

Per configuration:

| configuration (texts) | P | C | R | S | H |
|---|---|---|---|---|---|
| core (6) | 807 | 34 | 143 | 0 | 831 |
| extended (5) | 1,568 | 181 | 543 | 1,038 | 1,533 |
| stdlib-concurrency (4) | 1,257 | 306 | 507 | 870 | 629 |

**Outcomes:** 24 behaviour stage entries.

- **complete: 21**
  - all three P15a1, P15a2 and P15c runs, and the nine P15d stages;
  - core P15b2: finished, demand-driven;
  - ext and stdlib P15b2: i = 1 read from the bindings at budget.
- **none reported: 3**, all P15b:
  - core: error, RecursionError;
  - ext: budget, 1,054 goals held;
  - stdlib: budget, 75 relation threads waiting.
- Every reported representation is explicit.
- **Execution states:**
  - *alternatives pending*: P15a1 and P15c in core and ext, and stdlib P15a1;
  - *suspended*: stdlib P15d stage 2 (B's thread), which stage 3 resumes;
  - *budget*: ext and stdlib P15b and P15b2;
  - *error*: core P15b;
  - *finished*: everything else.
- There are no harness faults, no conclusion withdrawn, and no manual action.
