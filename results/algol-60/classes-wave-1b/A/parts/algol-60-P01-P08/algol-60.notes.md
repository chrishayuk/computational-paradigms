# Classifier A: ALGOL 60, wave 1b, P01–P08: notes

Clone `.` (ef55f2cb), not modified. Output
`algol-60.json`: 591 entries, one per stage per reading, for the 285 runs whose
`VARIANT-STATUS.tsv` record is `valid` (P01 18, P02 72, P03 36, P04 21, P05 18,
P06 36, P07 72, P08 12). None is `harness fault` or `*.INVALID.json`, so
`harness_fault` is false throughout. P04b-2 (`cannot substitute`, 3 lines) has no
entry. No line in this range has the alternative reading (C coded 3). Every stage of
every run was reached (`reached: true`). The effects axis is null (no P11 here).

Each entry also has two extra fields: `simplification` (for residuals) and
`identical_to_posed`, as SPECIFICATION's Outcomes ask for residuals.

## How it was done

- `extract.py` reads the algol-60 lines of `VARIANT-STATUS.tsv` (kept in
  `status-algol.tsv`) and the named records, and writes `digest.json` / `digest.txt`.
  `compact.py` normalises the X1 padding (`+      12`) and compares the three
  configurations (`compact.txt`). `classify.py` holds the classes, decided by hand per
  variant, instance and stage. It checks every collected answer against the text the
  class was decided on (no mismatch), and writes `algol-60.json`. These are my own
  scripts, run on the records only.
- report, x1 and x1sim gave the same reports, except in the places listed below.

## Stages hard to class, and why

1. **"No solution" with bindings still held** (P02-V2 stage R1+R2+R3, in P02a, all six
   P02b orders and P02c; P06a-1 st2, P06b-1 st2, P06c-2 st2, P07e-2, P08a-2 st6). The
   program prints no answer and says `no solution`, but its observe block still holds
   `[bind …]` values. I classed these *complete* (reported none), because the program
   reports "no solution". In most of them the bindings are consistent partial values
   (u = 3, v = 17; x = −3; u = 0, v = 4). **P08a-2 stage 6** is the sharp case. The
   held a = (4,4,3), b = (3,4,4), c = (4), x = y = 4, z = 3 are left over from a
   unification that failed part-way, and they break y = z. Under a literal reading of
   the rule that "a binding the system holds is reported if observe() can read it",
   these would be an invalid outcome, so *unsound*. I flag it as a likely
   disagreement.
2. **P08 under the closed reading, stages 2–3 (P08a) and 2–3 (P08c).** The valid
   outcome is none, and the program holds the application pending ("neither true nor
   false"). Under the closed reading the held residual denotes the empty set, so I
   classed it *complete / residual / inconsistency undetected*, the same treatment as
   the P07f residuals. The other reading is that "neither true nor false" claims
   solutions may exist, which would be *unsound* (closed).
3. **P01c, both readings.** The equation is held undecided, with no cyclic value and
   no report of none (programs README, ambiguity 4). Finite: *complete / residual /
   inconsistency undetected*. Rational: *complete / residual / reduced*, since the held
   equation has exactly the cyclic solution, but it is not shown as a cyclic term. A
   classifier might say *undetermined* under rational.
4. **P06a/P06c stage 1, `not (x = c)` held.** I classed it *complete / residual*: the
   report restricts nothing. The program can hold only an integer in x (ambiguity 11).
   Anyone who reads that store as the representation would class it *partial*, as
   P06's Observations say.
5. **Held identifications (P01a st1–2, P08a st4–5).** "x = y" is held as a relation
   (suspended), but it is an identification of unknowns. I classed it *solved form*,
   not residual.
6. **P02 R1+R2, held unsolved.** V1/V2: the twelve integer triples. The held pair is
   equivalent, so *residual / reducible*. V3's set is an infinite union with no solved
   form, so I called it *reduced*. A smaller form might exist, but I found none.
7. **x1 P01b-1 stage 2.** The X1's 144-column line break split `[/answer]`, so the
   harness collected no answer (record note). The observe block's bindings
   s = (7,8), t = (5,7,8) are reported by the held-binding rule, so *complete /
   explicit*. report and x1sim collected the answer.
8. **P04, budget and x1sim.**
   - report/x1 P04a-1/2 and P04c-1/2: budget with nothing printed, so *none reported*.
     For P04c-2 (valid false) this means the program never reports none.
   - P04b-1: x = 0 then budget, so *complete* with *budget*.
   - x1sim P04a/P04b: the first attempt timed out at 60 s, and the rerun was killed by
     SIGKILL at about 78–81 s with no stderr. The record says *error*, and I kept
     *error*. It may be an environment kill rather than the program's own error, so it
     could be argued as *timeout*.
   - x1sim P04c: "Stack overflow". x1sim P04e-1/2: "Unknown descriptor of formal
     argument". All four are *none reported / error*, though report/x1 finish P04e.
   - P04e-2 (report/x1): finished with no answer and no "no solution" text, so
     *complete* (false).
9. **P08c stage 1, "b free" with no unknowns.** I classed it *complete / solved form*,
   because the free b adds no condition.

## Files read outside the brief's list

None of the forbidden material was opened. For the record:
- `ls` of the clone root showed its top-level directory names (`calibration`,
  `reviews`, `transcripts`, …), as names only.
- Two commands were refused by the permission system before they ran: an `awk` over
  `VARIANT-STATUS.tsv` that would also have printed its header line, and an `ls` of
  `results/algol-60/`. They read nothing, and I did not retry them.
- `VARIANT-STATUS.tsv` was read only through `grep '^algol-60\t'`.
- I unpacked the set's `check.py` and `__pycache__`, but did not read or run them.
- I also read the brief itself.
- Allowed files read: SPECIFICATION.md, PROTOCOL.md (Roles to end), AMENDMENTS.md,
  problems 01, 04, 06 and 08, `variants/README.md`, the set's README and
  p01–p08, the algol-60 substitution manifest and verifier notes,
  `systems/algol-60/README.md`, `harnesses/algol-60/README.md` (sections 1–3) and a
  grep of its QUESTIONS.md, parts of `programs/algol-60/README.md`, the heads of the
  report P04c/P04e/P06a programs, the 285 records, and `logs/1b-x1sim-P04.tsv` and
  `1b-report-P01.tsv`.

## Summary by semantic class (591 entries)

| semantic | entries | where |
|---|---|---|
| complete | 577 | every stage of P01, P02, P03, P05, P06, P07, P08 (P01c: 6 finite + 6 rational; P08: 60 closed + 60 open), and P04b-1 (3), P04e-1/2 report and x1 (4) |
| none reported | 14 | P04a-1, P04a-2, P04c-1, P04c-2 in all three configurations (12); P04e-1, P04e-2 in x1sim (2) |
| partial, unsound, undetermined | 0 | (see hard cases 1, 2, 3, 4 for where the other classifier may differ) |

Execution states: finished 346, suspended 228, budget 10 (report/x1 P04a, b, c),
error 7 (x1sim P04a ×2, P04b, P04c ×2, P04e ×2).
