# Classifier A: ALGOL 60, wave-1b variants, P09–P16

Classes are in `algol-60.json` (516 entries, one per stage, per computation in P09a and P09b, and
per reading in P09d). They cover the 300 algol-60 lines of `results/VARIANT-STATUS.tsv` for P09–P16
whose record is `valid` (298) or `harness fault` (2). The 258 `cannot substitute` lines have no
entries. Each run is classed against its own variant's valid outcomes from `set/pNN.md`. I did not
look at, and do not compare with, any classification of the primary runs.

How the classes were made: `build.py` holds the rule for each variant, written by hand from the
variant file. It reads each record and stops if the record's answers, state or log differ from what
the rule expects, so no entry gets a class by default. P12 (the solutions at each n, in depth-first
order) and P16d (every x value and every held succ relation, at n = 100, 1000 and 10000) are checked
in full. X1 `outinteger` padding (`+       5`) is normalised before comparison. Other scripts here
(`show.py`, `dump.py`, `compact.py`, `att.py`, `eff.py`, `p12.py`, `p16.py`, `p16peek.py`) only read
records. `status.tsv` and `run.tsv` hold the filtered algol-60 lines.

Fields beyond the brief's example: `computation` (P09a and P09b, because each computation has its
own classification, per PROTOCOL "Running"), `simplification` and `residual_identical_to_posed` for
residuals, and `verifier_status` on the alternative-reading lines.

## Summary by semantic class

| semantic | entries | where |
|---|---|---|
| complete | 419 | report 158, x1 158, x1sim 103 |
| none reported | 82 | report 12, x1 12, x1sim 58 |
| not reached | 10 | P09a.AB computation B (6, all configurations); P16d n10000 x1sim stages 2–3 (4) |
| partial | 3 | P12a-1 `.all` x1sim, n = 8, 12, 16 |
| unsound | 2 | P15d-2 (alternative reading) x1sim, stages 2 and 3 |

Effects (P11, last stage of each run): exact 21, extra 3 (P11b-2 in all three configurations,
L = ⟨1, 2, 3⟩ against a committed 3).

By problem:
- **P09.** Where something was reported, it was complete: P09a.BA's B, P09b, P09c, and P09e as
  residuals. P09e-1 is reducible. P09e-2 is *inconsistency undetected*, suspended, as its variant
  file says. Computation A of P09a reported nothing (budget; x1sim: error). P09a.AB's B was never
  started (not reached). P09d reported nothing under both readings (none reported; budget, or
  x1sim error "Wrong result type in TIRD").
- **P10, P11, P14.** Every stage complete in all configurations.
- **P12.** report and x1: all 96 complete and finished. x1sim: P12a-1 `.any` complete (the empty
  sequence, the first candidate). P12a-1 `.all` partial (it reported ⟨⟩ and then stopped with
  "Unknown descriptor of formal procedure"). The other 42 x1sim runs are none reported with error,
  P12b-2's 6 included, whose valid outcome is none: the program never reported that.
- **P15.** P15a, P15c and P15d complete in report and x1. x1sim P15a-1: none reported (error).
  P15b (both variants, both argument orders): none reported in every configuration (budget;
  x1sim: error). P15b-2's valid i = 1 was not reached because the producer of z never returns.
- **P16d.** Every stage complete at n = 100 and 1000 in all configurations, and at n = 10000 in
  report and x1. Stage 1 is a residual identical to the posed information. Stage 2 is x explicit
  with the y chain held. P16d-2 stage 3 is "no solution" (complete, suspended). P16d-1 stage 3 is
  consistent and was not reported as a contradiction. x1sim n = 10000 is a harness-fault record:
  stage 1 none reported (error), stages 2 and 3 not reached.

## Stages that were hard to class, and why

1. **P09a.AB, computation B (not reached).** B was never spawned: A's budget, or x1sim's stop,
   ended the one process first. I classed it *not reached* (AMENDMENTS 3.2), not *none reported*.
   It is the order dependence that P09a asks to be recorded.
2. **x1sim runs killed by SIGKILL without the harness's limit firing** (P09a A, P15b). Attempt 1
   timed out at 60 s. The 600 s rerun was killed by SIGKILL after 79–104 s, with no stderr and
   `safety_limit.hit: false`. The harness records *error*. I kept *error*, but it could be read as
   an outside kill (memory, say) of a computation that would otherwise have reached *timeout*. The
   semantic class (none reported) is the same either way.
3. **P11c and P11d execution state.** The program holds the untried facts of pick for a later stage
   (`[held-as backtracking]`, `[problem-alternatives x 3]`). Because no `[alternatives]` or
   `[suspended]` count was printed, the harness records *finished*. I kept *finished*, with a note:
   these are resumed by later information, not by a request for more answers. A reader could say
   *suspended*.
4. **P11 effects on multi-stage runs.** The effects class is put on the last stage only, since L is
   judged when the problem ends. Earlier stages have `effects: null` and say what L held then.
   Every entry of every log was emitted at stage 1, none during a replay. In P11c, 1 was emitted on
   a provisional outcome that stage 2 did not refute and stage 3 committed. So it was emitted before
   commitment and is exact.
5. **P12b-2 x1sim (none reported where the valid outcome is none).** The program stopped with an
   error before saying "no solution". Because nothing was reported, I classed it *none reported*,
   not *complete*.
6. **P15d-2, alternative reading, x1sim stages 2–3 (unsound).** Decoded with C as 3, stage 1 is
   right (holder = 3). At stages 2 and 3 x1sim prints holder = 9 while the queue is right. In the
   program text a request when the holder is set only appends to the queue. report and x1 print 3
   on the same constants. So the 9 comes from x1sim, not from the variant. Still, it is the output,
   and it denotes no valid outcome (9 is not a code), so it is unsound. This finding depends on the
   alternative reading: under the verifier's main reading the variant has no run.
7. **P15c-1, alternative reading.** g = 2 decodes to ʙ, one of the two valid grants, so complete.
   The program's own observe text still says only "A is 1, B is 2".
8. **P16d n10000 x1sim (harness fault).** Stage 1 was posed and errored ("Index 0 is beyond limits
   for array [1:20000]"). Stage 2 was reposed, and the process died during the replay of stage 1,
   before stage 2's constant was read. Stage 3 was "received into x1sim's live process", but none
   existed (0.0 s, no output). The harness records *error* for all three. I class stages 2 and 3 as
   *not reached* (AMENDMENTS 3.2), keep the recorded state in the reasoning, and mark
   `harness_fault: true` on all three entries. The record's own `harness_faults` list is empty. The
   fault is known only from the `.INVALID.json` name and the log line "the record did not validate".
9. **P16d stage 1 simplification.** I classed the held chain of succ relations as *reduced*. A solved
   form xᵢ = x₁ + (i − 1) has the same number of relations and occurrences, so it is not smaller.
10. **P09e-1** is *reducible* (x = y + 3 alone is equivalent). **P10b stage 1** (the standing
    relation held, nothing valued) is *complete / residual / reduced*, suspended.

## Files read outside the brief's list

None. Besides the listed documents, problem files, the variant set and the substitutions, I read:
- the algol-60 lines of `VARIANT-STATUS.tsv` for P09–P16, filtered on the first column before
  viewing;
- the records those lines name;
- the P16 part of `results/algol-60/logs/1b-x1sim-P16.tsv`;
- `harnesses/README.md` (the INVALID rule) and `harnesses/algol-60/README.md`;
- `programs/algol-60/README.md` (the P09–P12 design section);
- the program `programs/algol-60/x1sim/P15d.a60`.

A directory listing of `results/algol-60/` showed the names `classes`, `classes-1B`, `classes-1C`,
`classes-1D` and `tokens`. I did not open them. I ran no program and no system, and nothing in the
clone was modified.
