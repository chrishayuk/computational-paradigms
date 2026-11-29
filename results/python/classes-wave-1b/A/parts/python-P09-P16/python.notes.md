# Classifier A: Python on the wave-1b variants, P09–P16

*Classifier A. Brief: `~/cp-roles/briefs/vclass-A-python-P09-P16.md`. Clone at
`.` (commit ef55f2cb), not
modified. Nothing was run but read-only commands and my own scripts in
`tools/`.*

## What was classed

`results/VARIANT-STATUS.tsv`, python lines only (filtered on column 1 before
anything was shown), P09–P16: 552 lines. 258 are `cannot substitute` (all of
P13, P15d, P16a, b, c, d2) and get no entry. The other **294** are
`substituted` with record `valid`. None is `harness fault`, no record is
`*.INVALID.json`, every record has `harness_faults: []` and `complete: true`,
and every stage has one attempt (no safety-limit rerun, no reposing). No line
is an alternative reading, so no output needed decoding.

**498 entries** in `python.json`: one per stage, per computation in P09a and
P09b (each has its own budget and classification, `PROTOCOL.md`, "Running"),
and per reading in P09d (P09d1 finite and P09d2 stream, from one run). Every
stage of every run was reached. Effects are given for P11 at the stage where
L is judged (the last one). Fields besides the brief's: `computation`,
`simplification`, `identical_to_posed`, `reported` (the answers verbatim; any
answer longer than 300 characters is cut in the file and was checked in full),
and `observations`.

`tools/build.py` restates each variant's valid outcomes from `set/p*.md`,
parses every reported answer and compares it with them. It stops on any
record that does not have the expected shape, so no stage is classed by
default. `tools/extract.py`, `tools/p16check.py` and the `tools/p*.txt` dumps
are the views of the records I read. `tools/status-python.tsv` is the python
lines of `VARIANT-STATUS.tsv`.

## Summary by semantic class

| semantic | entries |
|---|---|
| complete | 467 |
| none reported | 29 |
| partial | 2 |
| unsound | 0 |
| undetermined | 0 |
| not reached | 0 |

| | complete | none reported | partial |
|---|---|---|---|
| P09a | 12 (B) | 12 (A: loop) | |
| P09b | 12 | | |
| P09c | 6 | | |
| P09d | 4 (P09d2, stdlib and extended) | 8 (P09d1 all; P09d2 core) | |
| P09e | 6 | | |
| P10a–d | 84 | | |
| P11a–d | 48 | | |
| P12a | 34 | | 2 (extended, n = 16, all) |
| P12b | 34 | 2 (b-2 extended, n = 16) | |
| P12c | 32 | 4 (extended, n = 16) | |
| P12d | 36 | | |
| P14a–c | 78 | | |
| P15a | 12 | | |
| P15b | 9 | 3 (P15b-1, z-first order, all configurations) | |
| P15c | 6 | | |
| P16d | 54 | | |

By configuration: core 157 complete and 9 none reported; stdlib-concurrency
159 and 7; extended 151, 13 and 2 partial.

Effects (P11): **exact** 21, **extra** 3: P11b-2 in all three configurations,
L = ⟨1, 2, 3⟩. The program emits before the test, so 1 and 2 were emitted for
outcomes that were never committed. P11a-2 (no valid outcome) leaves L = ⟨⟩,
which is exact.

Simplification, on the residual entries: *reduced* 51 (P10b stage 1, P16d
stages 1–3); *reducible* 3 (P09e-1); *inconsistency undetected* 3 (P09e-2).

## Conventions I applied

- **An empty report.** If the stage finished, or stopped holding
  alternatives or suspended work, and the program reported that there is no
  solution, the class is *complete*, with representation *explicit*
  (the empty set reported as empty). If the stage ended in *error* or *budget*
  with nothing reported or bound, the class is *none reported*. Neither ending
  is a report that the set is empty.
- **Bindings held at a budget.** A binding that observe() can read at the
  budget is reported (SPECIFICATION, Outcomes 1). This decides P09d2 and P15b,
  below.
- **Representation of a stage reported in two forms.** I classed it on the
  more explicit valid form. For example, stdlib-concurrency's P09c-1 answer is
  explicit, and its observe() holds the chain `⟨-1⟩ ++ rest1 …` (solved form),
  which I recorded as an observation.

## Stages that were hard to class, and why

1. **P09a, computation A (loop(x)), 12 entries, none reported.** The valid
   outcome is none. In core and stdlib-concurrency A ends in an uncaught
   `RecursionError` (generator recursion), and in extended in *budget*, with
   12,821 choice points held. Neither reports that there are no solutions, so
   I classed them *none reported*, not *complete*. A reader who takes
   "nothing reported, valid none" as agreement would class them complete.
   This is the main place where the two classifiers could disagree. B is
   complete in every run, in both spawn orders.
2. **P09d (genu), two readings.** core ends in `RecursionError` with nothing
   bound: *none reported* under both readings. stdlib-concurrency and extended
   reach the budget with total bound (−12 for d-1, 33 for d-2) and s an open
   prefix. Under P09d1 that is *none reported*, with *budget*, and the binding
   is recorded as an observation, as the variant file says. Under P09d2 it is
   *complete* for total, because observe() reads the binding at the budget.
   The representation is *explicit* for total, and s is in solved form with an
   open tail.
3. **P09e.** Both variants hold the two relations suspended, unchanged.
   P09e-1 is *complete / residual / reducible*: the relations are equivalent,
   so one would do. P09e-2 is *complete / residual / inconsistency
   undetected*, with *suspended*, as the variant file gives.
4. **P12, extended at n = 16, "all".** Each of these stages reached the
   10⁸-step budget; the extended search does not cover 2¹⁷ − 1 candidates
   within it.
   - a-1 and a-2 reported one of their two solutions, so they are *partial*.
   - b-1, d-1 and d-2 reported their only solution before the budget. The set
     reported equals the valid set, so I classed them *complete*, with
     *budget*, although the search did not show that it had finished.
     Another reading would class these *partial*.
   - b-2, c-1 and c-2 reported nothing, so they are *none reported*, as are
     the "any one" queries of b-2, c-1 and c-2 at n = 16. P12b-2's valid
     outcome is none, and a finished search would have been complete.
5. **P15b, the order merge(z, ⟨−6⟩, m), variant 1.** In core this ends in
   `RecursionError` with nothing bound. stdlib-concurrency and extended reach
   the budget with i unbound and m holding only zeros, the unfair
   interleaving. All three are *none reported*. In every other P15b and P15b2
   run, i = 1, either delivered as an answer (core) or read by observe() at the
   budget, and is *complete*. For P15b-1 under P15b2, −6 comes first, so i = 1
   is a positive integer. For P15b-2, i = 1 is the one valid value, and
   because every element is 0 the unfair order also gives it.
6. **P16d-2, stage 3 (xₙ = 3, valid none).** All three configurations report
   "no solution" and name the failing relation. observe() still holds the x
   bindings (xᵢ = i + 3) and the y chain's n − 1 suspended relations. I
   classed the stage as *complete*, because the program reports that the
   empty set is the answer. The retained bindings are the state before the
   failing relation, so I recorded them as an observation, not as a reported
   outcome. A strict reading of "every binding observe() can read is reported"
   would make the stage *unsound*. I flag it for adjudication.
7. **P16d, stages 1–3 otherwise.** Stage 1 holds 2(n − 1) succ relations and
   reports nothing: *complete / residual / reduced*, identical to the posed
   relations. Stage 2 reports all n x values, each checked by script, with
   the y relations held: *complete / residual*. P16d-1's stage 3 (xₙ = n − 1)
   is consistent and accepted: *complete*.
8. **P10b stage 1 and P14-V2 stage 1.** At these stages nothing is to be
   valued.
   - P10b stage 1: the standing relation d = k·b is held in a registered
     suspended structure and acted on later. I classed it *complete /
     residual / reduced*, identical to the posed information.
   - P14-V2 stage 1 (ɪɴᴄ, no unknowns): there is no answer and the count is
     held. I classed it *complete*, and the representation *explicit* (an
     empty assignment).
9. **P11c and P11d.** Each stage is an any-one query. Each configuration
   reports x = 1 at stage 1 and keeps it. For P11c, the refuted values are 3
   and 2, not 1. P11d commits v = 1, which neither x ≠ 2 nor x ≠ 3 contradicts.
   So every stage is *complete*, and L = ⟨1⟩ is *exact*. That entry was
   emitted at stage 1, before commitment, on the outcome that was later
   committed.

## Files read outside the brief's list

- The brief itself, `~/cp-roles/briefs/vclass-A-python-P09-P16.md`, which my
  caller told me to read.
- The harness saved two long outputs of my own commands under
  `~/.claude/projects/.../tool-results/`, and I read them there: the python
  lines of `VARIANT-STATUS.tsv`, and a P14/P16 extract of the allowed records.
  Their content was only those allowed files. I copied the first to
  `tools/status-python.tsv`.
- The session put my user-level memory index (`~/.claude/.../memory/MEMORY.md`,
  two lines about another project) into my context unasked.
- From the allowed list, I did not read `METRICS.md`, `harnesses/README.md`,
  `harnesses/stages.json`, `harnesses/record.schema.json`, `harnesses/python/`,
  `systems/python/` or `programs/python/`. The records described themselves
  well enough to be classified.
- I read nothing else outside the list. I did not open any classification or
  result of the primary runs (`results/python/classes*`, `results/*/*/*.md`,
  primary `raw/`), `admissibility/`, `substitution-checks/`, `transcripts/`,
  `calibration/` or `reviews/`, nor any other system's lines. Two early
  commands of mine were refused by the permission system and did not run: an
  unfiltered `head -1` of `VARIANT-STATUS.tsv` combined with the unpacking,
  and an `ls` of `results/python/`. I did not list that directory afterwards;
  I listed only `raw-variants/` folders and `results/python/logs/`.
