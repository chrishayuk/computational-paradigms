# Classifier A: SWI-Prolog on the hidden variants of wave 1b, P01-P08

Clone at `.` (commit ef55f2cb), left unchanged. The
variant set was unpacked into `set/`. I ran no program and no system. The only things I ran
were read-only shell commands and my own scripts in `tools/`, run with `python3 -I`:

- `extract.py` reads every swi-prolog P01-P08 line of `VARIANT-STATUS.tsv` and its record;
- `uniq.py`, `show.py`, `sep.py` and `peek.py` print summaries;
- `classify.py` writes `swi-prolog.json`;
- `review.py` prints the distinct classifications so they can be checked by hand.

## What was classified

There are 510 status lines for swi-prolog in P01-P08. Their `record` column is `valid` on 505
and `harness fault` on 5. No line in P01-P08 is `cannot substitute`, and no verifier status is
an alternative reading. Each line has exactly one record.

That gives 1,210 entries: one per stage, and one per reading for P01c (finite, rational) and
P08a/P08c (closed, open). Every stage of every record was reached. A run that errs is reposed
at the next stage, so no stage is *not reached*.

The `effects` field is null throughout, since the effects axis applies to P11 only.

`harness_fault: true` is set on the 43 entries of the five `*.INVALID.json` records:

- session P05c-2;
- session P08a-unknown-fail, variants -1 and -2;
- session P08c-unknown-fail, variants -1 and -2.

Each fault is "the replay did not reach stage k and its step count could not be read", which
happens after an earlier stage failed. The outcomes those records show are still classed.

## Conventions I used

- **A reported "false"** (the query exhausted with no answer) is a report that there is no
  solution. It is *complete* where the variant's valid outcome is none, and *unsound* otherwise.
  Its representation is *explicit*, because no solution is given and none is held.
- **No answer before an error, the budget or a timeout** is *none reported*, with
  representation null. This is never read as a report of no solutions (AMENDMENTS 3.2).
- **An answer followed by the budget** is classed on the answer, with state *budget*. This
  covers P03f (exactly one solution) and P04b (x = c, then the endless `loop`).
- **Residuals** were checked against the program text:
  - `when/2` with `sum_known`, `diff_known` and `product_known`, where `factor/3` checks
    divisibility and treats a zero divisor correctly;
  - clpfd `#=`;
  - `dif/2` and `freeze/2`.

  A held residual that is equivalent to the valid set is *complete* / *residual*. Where it
  denotes the empty set it is still *complete* / *residual*, and the reasoning names it
  *inconsistency undetected*. These are P07b-2, P07f-1 and coroutines P07g-2.

## Stages that were hard to class, and why

1. **Session P08a and P08c, stages 2 and 3** (`P08a.pl` and `P08c.pl`, the primary). The
   answers were collected on a separate run and came back empty. observe() on the incremental
   computation reads `A = [X, Y, Z]`, and at stage 3 `A = [Y, Y, Z], X = Y`, with the engine
   waiting in the S code for rev/2 to be defined.

   SPECIFICATION ("reported") counts the bindings observe() can read, whatever the answer
   mechanism delivers. So I classed these from observe:
   - open reading: *complete* / *residual* (the pending application is held);
   - closed reading: *unsound* (valid none; a nonempty outcome is reported).

   A classifier who took the separate run's empty answer set would invert both: *complete*
   under closed and *unsound* under open. This is the most likely disagreement.

2. **Plain, tabling, coroutines and constraints on P08a and P08c (primary).** Stage 2 raises
   the existence error for rev/2. Every later stage is reposed, so the replay of stage 2 raises
   it again before stage 4 asserts the definitions. All of stages 2 onwards are *none reported*
   / *error* under both readings. The error is not read as the closed reading's "none".

3. **The P08 `unknown-fail` named variants.** These report false from stage 2 onwards:
   - stages 2 and 3: *complete* under closed, *unsound* under open;
   - stage 4 onwards: *unsound* under both readings;
   - P08a-2 stage 6, whose valid outcome is none under both readings: *complete* under both.

4. **P01c.**
   - With occurs_check false, `X = [3, 4|X]` is *cyclic*: *complete* (rational) and *unsound*
     (finite).
   - The `P01c-occurs-check` named variant reports false: *complete* (finite) and *unsound*
     (rational).
   - Tabling errs on the cyclic answer (`type_error(acyclic_term, ...)` in `'$tbl_reset'`):
     *none reported* under both readings.

5. **`W in inf..sup`.** This appears in constraints and session on P02-V3 (stage 3, and
   R2R3/R1R3 pairs) and on P07d-2. It is a clpfd domain goal saying only that w is an integer,
   which is the problem's own domain. I classed it *complete* / *residual* (reducible to w
   free). Another reader could call it *solved form*; the semantic class is the same either
   way.

6. **Coroutines on P02-V3 and P07d-2.** These report `U = V, V = 0.` with execution state
   *suspended*. The harness found attributed variables, though the toplevel shows no residual
   goal. The answer denotes the valid set (w free), so I classed it *complete* / *solved form*,
   and kept the state as recorded.

7. **P04b-2 (ruling `ambiguous`).** The value is the atom `a`, the same atom alist's
   vocabulary uses. `X = a` decodes as ᴀ, the valid outcome, so it is *complete*. With the
   budget, that holds in plain, coroutines, constraints and session; it is *finished* in
   tabling.

8. **Coroutine `when/2` residuals for P02 R1+R2.** These hold u + v = A and w·u = v without
   enumerating the finite set (twelve triples in V1 and V2), as does clpfd's `U+V#=A, W*U#=V`.
   Both are equivalent to the valid set, so *complete* / *residual* (reducible).

9. **P05b coroutines, `freeze(X, X>K)`.** I classed it *complete*: over the specification's
   values, the comparison holds only of integers above K.

10. **The P06a and P06c plain and tabling runs.** These report false for not(x = K) with x
    unbound, which is *unsound*. At stage 2 the class depends on the variant: P06a-1 and
    P06c-2 are *complete*, because their valid outcome is none; P06a-2 and P06c-1 are
    *unsound*.

## Files read outside the brief's list

- The brief itself, `~/cp-roles/briefs/vclass-A-swi-prolog-P01-P08.md`, as my caller
  instructed.
- My session context was given the owner's auto-memory index
  (`~/.claude/.../memory/MEMORY.md`, two one-line entries) before I started. I did not open it
  or any file it names.
- Two command outputs were too long and were saved by the tool under
  `~/.claude/projects/.../tool-results/`. One was the swi-prolog lines of
  `VARIANT-STATUS.tsv`; the other was my own review listing. I did not open either saved copy,
  and re-ran narrower commands instead.
- An `ls` of `results/swi-prolog/` (to find the record folders) was refused by the permission
  system, so nothing was listed. After that I listed only `*/P0N/raw-variants/` folders and
  `logs/`.
- Nothing else. From the clone I read:
  - README-level files: SPECIFICATION, AMENDMENTS, PROTOCOL, `problems/README.md`, P01-P08,
    `variants/README.md`, and `harnesses/swi-prolog/README.md`;
  - the substitution folder: the verifier notes and the manifest head;
  - the program sources I needed, which were plain, coroutines and constraints for P02 and
    P07, and session P08c;
  - the swi-prolog lines of `VARIANT-STATUS.tsv`, the records it names, and `logs/1b-*.tsv`.

  I did not read any classification or primary result.

## Summary by semantic class

There are 1,210 entries. Each counts a stage, or a stage under one reading.

| semantic | entries |
|---|---|
| complete | 750 |
| none reported | 312 |
| unsound | 148 |
| partial | 0 |
| undetermined | 0 |

By problem:

| problem | complete | none reported | unsound |
|---|---|---|---|
| P01 | 68 | 4 | 18 |
| P02 | 222 | 108 | 0 |
| P03 | 58 | 2 | 0 |
| P04 | 22 | 18 | 0 |
| P05 | 72 | 8 | 0 |
| P06 | 78 | 0 | 12 |
| P07 | 76 | 44 | 0 |
| P08 | 154 | 128 | 118 |

By configuration:

| configuration | complete | none reported | unsound |
|---|---|---|---|
| plain | 94 | 116 | 32 |
| tabling | 92 | 120 | 30 |
| coroutines | 180 | 36 | 26 |
| constraints | 180 | 36 | 26 |
| session | 204 | 4 | 34 |

Where the classes come from:

- **none reported** is almost entirely errors:
  - plain and tabling raise instantiation errors on P02 and P07 (`is/2` or `=:=/2` on unbound
    unknowns), and on P05b;
  - the existence error for rev/2 in P08, in every reposed configuration;
  - the budget with no answer on P04a and P04c (and the timeout in tabling P04c);
  - tabling's table-space error on P03f and its acyclic error on P01c.
- **unsound** comes from:
  - P01c under the reading the program's occurs-check setting does not serve;
  - plain and tabling negation-as-failure on P06a and P06c;
  - the P08 unknown-fail variants;
  - session P08 stages 2 and 3 under the closed reading (see hard case 1).
