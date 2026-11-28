# Classifier 1D-A: swi-prolog, P13 and P14. Notes

Output: `swi-prolog.json` (beside this file). Scripts, all read-only over the
records, in this folder: `summarise.py` and `check_answers.py` (answers and
problem operations checked against the valid outcomes; outputs `summary.txt`,
`check_answers.out`), `build_tokens.py` (spans, with a check that every token
of every text is covered exactly once; writes `tokens.json`),
`build_outcomes.py` (writes `swi-prolog.json`), `showtok.py` (token dump).
No program and no system was run.

## Files read outside the brief's list

- The brief, `~/cp-roles/briefs/classifier-1D-A-swi-prolog-P13-P14.md`. It was given to me as the task.
- `harnesses/QUESTIONS.md` (the common one): only Q10 and Q11. The brief cites Q10 itself.
- **Under `~/.claude`.** When a command's output was too long, the tool
  runner saved it to
  `~/.claude/projects/-HOME-chris-source-esoteric-absys/<session>/tool-results/*.txt`,
  and I read three of those files back: `harnesses/swi-prolog/README.md` and
  two dumps of the P14 records. The content was my own command output from
  allowed files, but the path is in the forbidden `~/.claude`, so I am
  reporting it. A memory index from `~/.claude` (two lines, unrelated to the
  study) was also put into my context by the system. I did not open it.
- **Seen by accident, only as names or rows:**
  - `ls` showed the folder names `results/swi-prolog/classes`, `classes-1B`
    and `classes-1C`, and `harnesses/absys`, `algol-60` and `python`. I opened
    none of them.
  - `results/P13-STATUS.tsv` is an allowed file, but its first lines are
    absys rows. I saw about 80 of them before I filtered to swi-prolog.

## Tokens: the conventions I used

- **Clause punctuation.** A clause's neck `:-` and its final `.` take the
  class of the clause's head. That makes them P in definition clauses (even
  `sum([], 0) :- h_count('sum/1').`, whose `:-` is there only for the H
  call), and H in `stage/3` clauses (harness README s.12 puts `:-` with the
  stage head; I treat the full stop the same way). Commas follow rule 20.
- **Reading a constant.** `memberchk(range_start(K), Cs)` and
  `memberchk(message(K, M), Cs)` are P by rule 1: they give the query its
  information, and removing them changes the solutions. memberchk/2 is listed
  as an external mechanism. The CONSTANTS facts are P (stage information).
- **The P14a/P14c count.** The count is held in the database (`count/1`
  replaced by retractall/assertz). It is P, because the problem says outright
  that a process holding its count is a transcription. `:- dynamic count/1`
  is C: removing it only changes errors (rule 1), and it is listed under rule
  11, though count/1 has a clause, so rule 11's "undefined relation" reading
  barely applies. retractall/1 is outside the systems file's core and is
  listed as external.
- **Engine variants (session P14a-engine, P14c-engine).** The process loop
  `counter/1`, `take/4` and the `receive/1` heads are P. These are C:
  `engine_fetch`, `engine_yield`, `engine_post`, `engine_create`, the
  handle's `dynamic` declaration and its `assertz`, the `counter_engine(E)`
  look-ups and `start_counter`.
  - `engine_post(E, read, R)` also gives r its value, so it changes both
    meaning and operation. Rule 2 makes that C.
  - `counter(0)` inside `engine_create/3` is P (rule 10).
  - `, C1`, the reply argument of `take(inc, ...)`, is **R** (2 tokens): an
    argument the problem does not give, since INC has no answer, needed only
    because every `engine_post/3` takes one. Another classifier might put it
    in P or C. It is the only R in the batch.
- **Same text in several configurations.** These texts are classed once. No
  token's class differs between configurations: *session* loads
  `S/session-wait.pl`, but no P13 or P14 program calls an undefined
  procedure, so there are no S tokens and no class changes. Tabling texts are
  the constraints texts plus one `:- table` directive, which is C.
  `build_tokens.py` checks that the tabling token streams match the
  constraints streams outside the directive.

## Outcomes I found hard to class

1. **P13c timeouts (6 behaviour entries) with S bound.** At the 600 s limit,
   observe() read S = <1..n>, correct, with R unbound. SPECIFICATION
   ("reported") counts held bindings as reported, and read literally (R free,
   so any r) that would make the stage *unsound*. No class fits a correct but
   incomplete binding of one unknown. I classed these *none reported* /
   *timeout*, with the binding of s as an observation.
   - Another classifier could defensibly choose *partial* or *unsound*. These
     entries are likely to be disputed.
   - The record's `observe.method` says "nothing could be read", yet its
     `raw` holds S. A harness inconsistency.
2. **Tabling records ended by SIGKILL (5 behaviour entries).** The process
   was killed at about 4 GB RSS with no SWI-Prolog message, and
   `execution_state.basis` says "HARNESS FAULT: no end event". But
   `harness_faults` is empty and the record is not `*.INVALID.json`.
   - I classed them *error* (none reported) and set `harness_fault: false`,
     since the brief ties that flag to INVALID records. The basis text is
     quoted in each entry.
   - The kill is most likely the container's out-of-memory limit, not a
     system error. The other tabling errors are SWI's own
     `resource_error(private_table_space)`.
3. **Storage mode fails P13a-d (58 mode differences).** In plain, coroutines,
   constraints and session, the storage runs of P13a-d end `false.` after a
   few dozen to a few thousand steps (range/2 counted 6, 38, 42, 424 or 619
   times). The only exceptions are P13b and P13d at n = 100 in the three
   reposed configurations. In session, all 16 fail.
   - Tabling, which has no sampler (S17), and P13e/P13f, which make no
     h_count/1 calls, are unaffected.
   - I classed these *unsound* (reports none where one exists) in that mode
     and treated them as a fault of the instrumentation (PROTOCOL, Modes of
     running). It looks like the heartbeat sampler interacting with the paused
     H calls, but I did not establish the cause.
   - The store, choicepoint and suspended figures of these 58 records describe
     a failed computation, not the stage, and should not be used for growth.
4. **P13c n = 10^4 depends on time near the limit.** It needs 50,045,010
   steps. In constraints and coroutines, behaviour finished (541 s and 621 s
   CPU) and cost timed out. In plain and session, both modes timed out at
   about 42-50 M steps.
   - So which configuration "stops scaling" at 10^4 is decided by wall time
     within a few percent of 600 s, not by the model.
   - Any cross-configuration conclusion about P13c at 10^4 is fragile.
5. **Engine variants: execution state.** I classed every stage *suspended*,
   not the harness's *finished*. The program's own counter engine is stopped
   in `engine_yield/1`, holding the count, and the next stage's message
   resumes it. That matches SPECIFICATION 3, *suspended*. The primary session
   programs hold the count as a database fact and no pending work, so they
   are *finished* (the session engine simply receives the next stage).
6. **Stages with no unknowns** (P14a/c stages 1, 2, 4 and 6, answer `true.`)
   are classed *explicit* / *complete*. Nothing in the specification names
   this case.

## Rules I think ambiguous

- **P13's rule names "a run stopped by either limit".** A resource error or
  an out-of-memory kill is not one of the two limits, so P13-STATUS runs
  larger n after tabling errors (all recorded as primary results). I agree
  with that reading, but a resource-exhaustion stop is close in spirit to a
  limit.
- **No class for partial bindings at a limit** (item 1 above). The
  semantic-class table has no case for a correct binding of some unknowns
  with the others unbound.
- **Rule 11 versus rule 1** for `dynamic` on a predicate that has clauses.
  It is not about undefined relations, but it still decides whether
  retractall errors.
- **Rule 20 versus the neck/terminator.** Rule 20 alone would give the `:-`
  of `sum([], 0) :- h_count(...)` to H, since the next construct is the H
  call. I followed harness README s.12's head-with-neck convention instead.
  Each such case is 1 token: sum/1, conc/1, rev/1, racc/2, revacc/1 and
  sum/2, so 5-6 tokens per text at most.

## P13-STATUS

There is no `not run (rule)` row for swi-prolog. Six records are *executed
outside protocol*, all P13c at n = 10^5:
- behaviour: plain and session (outcome entries with `outside_protocol`);
- cost: constraints, coroutines, plain and session (mode-difference entries
  with `outside_protocol`). Their classification equals behaviour, and they
  are listed only to carry the flag.

There are no `raw-rerun-m2/` folders, no `*.INVALID.json` and no `.gz`
records for these problems.

## Summary

**Tokens.** 16 distinct texts, 3,042 tokens: P 1,898, H 958, C 182, R 4,
S 0.

| configuration | P | H | C | R | total |
|---|---|---|---|---|---|
| plain, coroutines, constraints (each) | 965 | 514 | 12 | 0 | 1,491 |
| tabling | 965 | 514 | 62 | 0 | 1,541 |
| session, with the two engine variants | 1,297 | 698 | 132 | 4 | 2,131 |

- In P13, C comes only from the table directives. In P14, C comes from the
  `dynamic` declarations and the engine variants' engine calls. The 4 R
  tokens are the engine variants' INC reply arguments.
- Expressibility: every configuration and sub-problem is *expressible*.
- There is no P08 in this batch, so no late-definition entries.
- No program uses an S mechanism. Session loads session-wait but none of
  these programs invokes it.

**Outcomes.** 197 behaviour stage entries:

| result | count | which |
|---|---|---|
| complete / explicit / finished | 171 | |
| complete / explicit / suspended | 12 | the session engine variants |
| none reported / timeout | 6 | P13c: plain and session at n = 10^4; plain, coroutines, constraints and session at n = 10^5 |
| none reported / error | 8 | tabling: P13a 10^5; P13b 10^4 and 10^5; P13c 10^3, 10^4 and 10^5; P13d 10^4 and 10^5 |

- Every answer given equals the valid outcome.
- Every completed prescribed run's problem operations equal the problem's
  counts. For example, rev makes n(n+1)/2 applications of conc's cases.

**Mode differences.** 64 entries:

| entries | what |
|---|---|
| 58 | storage *unsound* (the instrumentation fault above) |
| 2 | cost *timeout* where behaviour finished (constraints and coroutines, P13c n = 10^4) |
| 4 | outside-protocol cost records with no difference |

There are no differences in P14.
