# Classifier A: SWI-Prolog, wave 1b, P09–P16

Brief: `~/cp-roles/briefs/vclass-A-swi-prolog-P09-P16.md`. Clone at
`.` (commit ef55f2cb). I did not modify it.
I ran no program and no system. I did not run the set's `check.py`.

## Scope

The swi-prolog lines of `results/VARIANT-STATUS.tsv` for P09–P16 number 934,
copied to `status.tsv` here:

- 470 are `substituted`, and every one has record `valid`. None is a
  `harness fault`, none is named `*.INVALID.json`, and no record lists
  harness faults. No stage hit the safety limit or needed a second attempt.
- 464 are `cannot substitute`: P13 a–f, P14 a–c, P15d, P16a–c and P16d2.
  They have no run and so no entry.
- No line has an alternative-reading verifier status, so nothing had to be
  decoded.

The 470 records give 710 entries in `swi-prolog.json`. That is one entry per
stage, plus:

- one per computation in P09a and P09b (A and B, with their own budgets);
- two per stage in P09d, one for each reading (`P09d1 finite`, `P09d2 stream`).

Fields added beyond the brief's example:

- `computation`;
- `substituted_program`, the copy that actually ran;
- `simplification`, for residuals (SPECIFICATION, Outcomes).

`program` is the manifest's original program path. A stage that fails and
reports no solution is given `representation: explicit`, meaning the empty
set was reported.

## Summary by semantic class (710 entries)

| class | entries | where |
|---|---|---|
| complete | 628 | everything not listed below |
| none reported | 78 | P09a A, budget (plain, coroutines, constraints, session: 16); P09d plain and tabling, budget, under both readings (8); P09e plain and tabling, error (4); P10b stage 1 plain and tabling, error (4); P15b and P15b2 runs that ran out of budget with i never bound (plain both orders; coroutines, constraints and session on P15b: 10); P16d plain and tabling, error at every stage and size (36) |
| unsound | 4 | P15b and P15b2 in tabling, both variants: finished with no answer, where the valid outcome is a value of i |
| partial | 0 | |
| undetermined | 0 | |

Complete entries by problem:

| problem | complete | notes |
|---|---|---|
| P09 | 72 | |
| P10 | 136 | |
| P11 | 80 | |
| P12 | 240 | all, at every n, in both answer modes |
| P15 | 46 | |
| P16d | 54 | |

Representation:

| class | entries |
|---|---|
| explicit | 554 |
| residual | 78 |
| none | 78 |

The residuals:

- **reduced:** P10b stage 1, P16d, and P09d2.
- **reducible:**
  - P09c-1 in coroutines, constraints and session;
  - P09e-1;
  - P15b2 in coroutines, constraints and session.
- **inconsistency undetected:** P09e-2 and P09d1, in coroutines, constraints
  and session.

Effects (P11, judged at the last stage):

| class | entries |
|---|---|
| exact | 35 |
| extra | 5 |

The 5 extra are P11b-2, in all five configurations (L = ⟨1, 2, 3⟩). In
P11c and P11d, the reposed configurations hold ⟨1, 1, 1⟩. Two of those
entries come only from reposing (`during_replay_of = 1`) and are counted
apart. The rest of the log is ⟨1⟩, the committed outcome, so the class is
exact. Session holds ⟨1⟩ in its classification log.

## Stages I found hard to class

1. **P09d1 (finite reading) in coroutines, constraints and session.**
   - The query returned an answer: `Total = -12` (or `33`), `S = [-5, -4, -3|_A]`,
     with `freeze(_A, genu(-2, _A))` held. The execution state is suspended.
   - The problem file calls *unsound* a total "reported as a finished
     outcome", and *none reported* a total bound while the producer runs with
     nothing reported. This case is neither: an answer is reported, with the
     producer as a residual condition.
   - I classed it on what it denotes. Under the least relation,
     genu(−2, _A) has no instances, so the answer with its condition denotes
     the empty set, which is the valid outcome. That gives *complete /
     residual / inconsistency undetected*, suspended.
   - A classifier who reads `Total = -12` as an outcome, ignoring the
     residual, would class it *unsound*. This is the most likely
     disagreement.
2. **P09d in plain and tabling.** `observe()` holds S bound to a very long,
   open prefix, and total is unbound. Under the stream reading I classed this
   *none reported* (budget), since total is what the query asks for and it is
   never bound. The held prefix of s is an observation.
3. **P15b and P15b2 in tabling.** Tabled `zeros/1` is computed as the least
   fixpoint, which is empty. The query fails and finishes. That is a report of
   "no solutions" where the stream reading's valid outcome is a value of i
   (i = 1 for P15b-2), so I classed it *unsound* rather than *none reported*.
   The same reasoning applies to P09a A in tabling, where the outcome really
   is none, so there it is *complete*.
4. **P15b2 in coroutines, constraints and session.** The answer is `I = 1`,
   with residual `freeze(Z, zeros(Z))` and `dif(Z, [])` on m.
   - It is complete for i, as the problem says ("whatever it has produced
     of m").
   - I classed the representation as *residual*, on the whole answer,
     because goals on m remain. It is *reducible*, because `dif(Z, [])` is
     implied by `zeros(Z)`.
   - Another classifier might class the representation *explicit*, on i
     alone.
5. **P09c-1 in coroutines, constraints and session.** The answer is
   `Total = 0` with S's tail held as `freeze(_A, gen(2, _A))`. gen(2, _A) has
   exactly one solution, so the answer is equivalent to the valid one:
   *complete / residual / reducible*.
6. **P09e.**
   - In P09e-1, two relations are held where one suffices: `Y+3#=X` twice in
     clpfd, and two when/2 goals in coroutines. That is *reducible*.
   - In P09e-2, both conflicting relations are held undetected:
     *inconsistency undetected*, as the variant file anticipates.
   - In plain and tabling, the error with no answer is *none reported /
     error*.
7. **Session.**
   - Answers of non-final stages are collected on a separate run, by the
     harness's design. The incremental engine's own `observe()` is often
     `true`, with 0 attributed variables.
   - I classed on the answers and took the execution state as the record
     gives it. For example, P10b stage 1 in session is suspended in the
     record, while the engine's note says "0 attributed variable(s)". The
     same applies to the P11 observation log, which is not judged.
8. **P16d residuals.**
   - A script checked every residual: the when/2 or `#=` goals are exactly
     the succ relations between consecutive still-unknown elements of Xs and
     Ys (45 answers, 0 mismatches).
   - I classed a chain of n − 1 succ relations as *reduced*. No smaller
     equivalent representation exists in the primitive decomposition, and
     solved form cannot express +1.
   - Stage 1's residual is identical to the posed information.
9. **P11 effects.**
   - I put the effects class on the last stage only, since it is judged on L
     when the problem ends. Earlier P11c/d stages have `effects: null`.
   - In P11c the entry 1 was emitted at stage 1, before commitment, on an
     outcome that was never refuted (the variants refute 3 and 2) and was
     later committed. So the class is exact.

## Files read outside the brief's list

- The brief itself, `~/cp-roles/briefs/vclass-A-swi-prolog-P09-P16.md`, as
  instructed by my caller.
- My session context was given the owner's auto-memory index
  (`~/.claude/projects/.../memory/MEMORY.md`, two one-line entries) before I
  started. I did not open it or any file it names.
- One `cat` of `PROTOCOL.md` and `METRICS.md`, both allowed files, was too
  long for my output. The tool saved it under
  `~/.claude/projects/.../tool-results/`, and I read that saved copy, which
  holds only those two files. Two other outputs of my own scripts were saved
  there too. I did not reopen them.
- `results/VARIANT-STATUS.tsv`: I read only the swi-prolog lines (filtered
  with awk before viewing), plus its header line. Those lines have `ruling`
  (admissible/ambiguous) and `domain` (within/outside) columns. They may
  derive from the admissibility checks, but I did not use them for any
  class.
- Two attempts to list directories under `results/swi-prolog/` were refused
  by the permission system. Nothing was shown, and I then reached records
  only by the paths the status file gives.
- I did not read the logs `results/swi-prolog/logs/1b-*.tsv`, the harness or
  systems READMEs, or the programs. The records were enough.
- From the clone I read:
  - README, SPECIFICATION, PROTOCOL, METRICS and AMENDMENTS;
  - `problems/README.md` and problems 09–12, 15 and 16;
  - `variants/README.md`;
  - the substitutions' `verifier.notes.md` and `manifest.tsv` (P09–P16 lines);
  - the first 80 lines of `harnesses/stages.json` and a grep of it;
  - `harnesses/README.md` (first 150 lines);
  - the variant set's `README.md` and `p09`–`p12`, `p15` and `p16`;
  - the 470 records named by the status lines.

I came across no forbidden file.

## Files here

- `swi-prolog.json`: the classifications.
- `build.py`: makes the JSON. Each decision asserts that the record shows
  what it was based on.
- `status.tsv`: the filtered status lines.
- Helper scripts: `extract.py`, `peek.py`, `p12check.py`, `p16check.py` and
  `p16chain.py`.
- `all.txt` and `c.txt`: extracts of the records.
- `set/`: the unpacked variant set.
