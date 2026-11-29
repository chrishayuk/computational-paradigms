# Classifier A: absys, wave-1b, P09–P16: notes

Classes are in `absys.json` (444 entries). They come from the 282 lines of
`results/VARIANT-STATUS.tsv` for absys and P09–P16 whose record is `valid`
(276) or `harness fault` (6, P10d). `lines.tsv` holds those lines. The
script that wrote the entries is `classify.py`; `dump.py`, `peek.py`,
`compact.py` and `p12.py` are the read-only helpers I used to inspect the
records. Every verifier status is `substituted`: there is no
alternative-reading line in this range, so nothing needed decoding. The
`cannot substitute` lines (P11a, P11b, P13, P14, P15d, P16a, b, c and d2)
have no entries.

## Entry layout

- **One entry per stage, per reading, and per spawned computation.** In
  P09a and P09b each computation gets its own entry, with a `computation`
  field (`A` or `B`), because `PROTOCOL.md` gives each spawned computation
  its own classification. P09d gets two entries, `P09d1 finite` and
  `P09d2 stream`.
- **Extra fields.** On residuals I added `simplification` and
  `identical_to_posed`.
- **P11 effects.** P11's effects class goes on the last stage of each run
  only, since L is judged when the problem ends. Earlier P11 stages have
  `effects: null`.
- **Empty outcomes.** Where the valid outcome is none and the system
  reported none, the class is *complete* with representation *explicit*
  (the empty set). This covers P09b-2 A, P12b-2 and P16d-2 stage 3.
- **Not reached.** No stage was *not reached*. Every stage of P10d was
  posed, by reposing, and executed until the safety limit stopped it.

## Stages hard to class, and why

1. **P09a and P09b, primary programs.** Absys has one computation per
   session, so B's text is conjoined into A's derivation.
   - P09a.AB (A first): `loop` uses up the budget before `rev` is
     elaborated, so B is *none reported*.
   - P09b-2: A's contradiction kills the one derivation, so B's `y = 8` is
     lost. I classed B *unsound*: it reports none where `y = 8` is valid.
     This is the clearest case where the variant's constants change the
     outcome. A's failure is not isolated from B.
2. **P09a and P09b, named `or` variants.** The harness gives both
   computations the state of the whole session. In P09a, B's alternative
   hibernates with the correct `b`, but the recorded state is *budget*
   because A's alternative is still elaborating. I kept the recorded
   *budget* as the execution state, said so in the reasoning, and classed
   B *complete*.
   - In absys-depth-first, P09a.AB.or never elaborates B's alternative, so
     B is *none reported*.
3. **P09c.** Both variants: nothing was printed.
   - absys-depth-first (c-1) and every configuration (c-2): the 60 s
     attempt and the 600 s rerun both timed out.
   - absys and absys-wake-back, c-1: the rerun ended in a SIGKILL from the
     kernel (out of memory), which the record gives as *error*.
   - All are *none reported*. For c-2 the valid outcome is none, but
     nothing was reported, so it is not *complete*.
4. **P09d.** `total` never occurs, because `sum3` stays in "to do" behind
   the endless producer. Both readings are *none reported* / *budget*.
   There is not even a binding to record as an observation under P09d1.
5. **P09e-1.** The residual is `y + 3 = x` held twice, which is equivalent
   but *reducible* (one copy suffices). P09e-2 is *inconsistency
   undetected*, as the variant file expects.
6. **P10a–c, representation.** The program encodes each named quantity
   (R) as a list of the values it has taken, with an open tail. I classed
   the stages *explicit*: the current value is bound to a value (`bvk`)
   and is read through the program's encoding.
   - A stricter reading would give *solved form*, since `b` is bound to a
     term with an open tail.
   - P10b stage 1 is *residual* (`dbl` suspended on its key), *reduced*,
     identical to the posed relation.
7. **P10d (harness fault).**
   - Stage 1 is *complete*.
   - Stage 2: `gt` by the `pos` enumeration does not terminate for the
     values below k. The incremental attempt and the reposed rerun both
     timed out: *none reported* / *timeout*.
   - Stage 3 was posed by reposing and timed out in the replay. I classed
     it *reached*, *none reported* / *timeout*, rather than *not reached*,
     because it was posed and executed.
   - Every entry has `harness_fault: true`.
8. **P11c and P11d, commit stages.**
   - Absys cannot select, so semantics are classed against the outcomes
     before the commit, as the problem says. All are *complete*.
   - P11d stage 3: with no selected v, I classed against the pre-commit
     outcomes plus x ≠ k. Taking answers(1)'s first derivation (x = 1) as v
     gives the same class.
   - Effects: L = ⟨1, 2, 3⟩ in every run, all performed at stage 1 before
     commitment: *extra*.
9. **P12, n = 16.**
   - absys and absys-wake-back hit the 600 s limit, which is not raised
     for P12, with nothing printed: *none reported* / *timeout*.
   - absys-depth-first finished every variant at every n.
   - For any-one queries the first derivation printed is a valid one:
     *complete*.
10. **P15b.** zeros is elaborated forever and `i` never occurs: *none
    reported*.
    - Some reruns record *timeout*, although the state they printed says
      the budget ran out (the 600 s limit came while the state was
      printed). I kept the recorded state.
    - P15b-2's "exactly i = 1" makes no difference to the class.
11. **P15c.** answers(1) gives a valid grant, and both derivations stay
    live, so no committed choice is made (an observation, not a class).
    *Complete*.
12. **P16d.**
    - Stage 1 is *residual*: the 2(n − 1) succ relations are held as
      posed, *reduced*.
    - Stage 2 binds every x correctly. I checked this by parsing all n
      values at each size. The y chain stays residual.
    - P16d-1 stage 3 is consistent and leaves the state unchanged:
      *complete* / *residual*.
    - P16d-2 stage 3: "No derivation survives": *complete* (none, reported
      as none), *finished*.

## Summary by semantic class (444 entries)

| semantic | count | where |
|---|---|---|
| complete | 335 | P09 43, P10 72, P11 36, P12 112, P15 18, P16 54 |
| none reported | 106 | P09 50, P10 12 (P10d stages 2–3), P12 32 (n = 16, absys and absys-wake-back), P15 12 (P15b) |
| unsound | 3 | P09b-2, computation B, primary program, all three configurations |
| partial / undetermined | 0 | |

Effects (P11, last stages): 12 *extra*, 0 *exact*, 0 *missing*.
`harness_fault: true`: 18 entries (P10d, 6 records × 3 stages).

## Files read or touched outside the brief's list

- **The brief itself**, `~/cp-roles/briefs/vclass-A-absys-P09-P16.md`,
  which the task named.
- **The auto-memory index.** The environment supplied it at the start of
  the session (two lines naming two entries). I did not open the files it
  points to.
- **Saved tool output.** The tool that ran my commands saved three long
  outputs to files under `~/.claude/projects/…/tool-results/`. I read two
  of them back from there:
  - `harnesses/absys/README.md`;
  - `problems/16-shared-information.md` concatenated with the P16d
    program.

  The third, the filtered absys lines of `VARIANT-STATUS.tsv`, I did not
  read back. All three hold only files on the list.
- **A stray write.** Early on, one command also redirected the filtered
  absys status lines to `/tmp/x`, outside the OUT folder. I deleted it at
  once, and nothing else was written outside OUT.
- **What I did not read:** any primary classification or result
  (`classes*/`, `results/*/*/*.md`, `BATCH-*`, `P13-STATUS.tsv`, `raw/`,
  `raw-rerun-m2/`), `admissibility/`, `substitution-checks/`,
  `transcripts/`, `calibration/`, `reviews/`, other systems, or the web.
- **What I did not run:** the set's `check.py` (its `__pycache__` came
  from the tar), or any program or system.
