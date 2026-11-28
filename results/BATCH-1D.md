# Batch 1D (P13–P16): what was done, and where the classifiers differ

Wave 1, batch 1D, on `spec-1.0.1`. Figures only. No ranking is computed,
and interpretation is kept out of `results/` (`PROTOCOL.md`, "Guarding
against bias"). The results are `results/<system>/<configuration>/P{13..16}.md`,
assembled by `tools/write-results.py --classes classes-1D` from the
records and both classifiers' files. With this batch every primary result
of wave 1 is committed.

## Chronology

| step | commit |
|---|---|
| implementation authors, from `1cf7c13`; audited (`programs/AUDIT-1D.md`) | merges `084634d`, `2169297`, `da59c02`, `57cdc57`; audit and tokens `026a682` |
| runs, from a read-only checkout at `026a682`, one log per job | first record 28 November, 10:30 UTC (log time) |
| driver: P13's rule (first version, with a cache defect) | `d97377f` |
| driver: P13's rule corrected, qualified by `tools/qualify-stop-rule.py` | `bb1f449` |
| driver: `--subproblems` (scheduling only) | `b71a28a` |
| records; `results/P13-STATUS.tsv` (`tools/p13-status.py`) | `23cd850` |
| classifier brief: P13's rule; text lists per range; classifications A (Claude) and B (Codex) from clones at `f1afa41` | `de3baaf`, `f1afa41`; this commit |

No program was changed after any run.

## Runs

| system | runs | records that validate | harness faults (`*.INVALID.json`) |
|---|---|---|---|
| Absys | 486 | 486 | 0 |
| SWI-Prolog | 831 | 830 | 1 |
| Python | 484 | 483 | 1 |
| ALGOL 60 | 378 | 375 | 3 |

No measurement rerun was made. Six Absys P15b and P15b2 cost records (89 MB
each, 7 MB compressed) are committed as `.json.gz`.

## P13's rule

P13 says that after a run stopped by either limit (10⁸ steps, 600 s, fixed),
the larger values of n are not run (`problems/13-deterministic-scale.md`,
Budget; `harnesses/QUESTIONS.md` Q10: applied by whoever runs the batch,
per configuration, task and mode). The batch's first driver did not apply
it. It was implemented during the batch (`d97377f`); that version had a
defect, a cache keyed by the record alone that held whether the record
belonged to the program being checked, so the first program checked
decided for both a primary and its named variant. The corrected version
(`bb1f449`) also stops on `steps.budget_exhausted` and on execution states,
and does not let a harness-fault record trigger the rule. It was qualified
on every P13 case of this batch, evaluated primaries-first and
variants-first against an oracle: 988 cases, 0 disagreements (the first
version: 72, and a harness-fault record triggered it). The Absys and Python
*extended* P13 jobs were stopped and resumed on the corrected driver; runs
a stopped job was in the middle of wrote no record and were run again.

Every P13 run's status, by the corrected rule (`results/P13-STATUS.tsv`):

| status | runs | meaning |
|---|---|---|
| primary result | 878 | run as the protocol says |
| not run (rule) | 146 | skipped under the rule |
| executed outside protocol | 79 | run although the rule says it is not; the record is kept, with its provenance, and is excluded from the primary scaling analysis |
| harness fault | 1 | Python *extended* P13d, n = 10⁵, storage |

Outside protocol, by configuration: Absys 24, 18 and 24 (*absys*,
*absys-depth-first*, *absys-wake-back*), ALGOL 60 *report* 3, Python
*extended* 4, SWI-Prolog *plain* 2, *session* 2, *constraints* 1,
*coroutines* 1. Each result file of P13 lists them by instance, program and
mode, beside the runs not run. The classifiers classed these records and
flagged them `outside_protocol: true`.

## Tokens by class, per classifier

Over every distinct program text of the configuration, each shared text
counted once in each configuration that runs it.

| system | configuration | tokens | A: P C R S H | B: P C R S H | agreement |
|---|---|---|---|---|---|
| absys | absys | 669113 | 668504 10 599 0 0 | 668396 10 707 0 0 | 100.0% |
| absys | absys-depth-first | 669113 | 668504 10 599 0 0 | 668396 10 707 0 0 | 100.0% |
| absys | absys-wake-back | 669113 | 668504 10 599 0 0 | 668396 10 707 0 0 | 100.0% |
| swi-prolog | plain | 4191 | 2868 63 146 0 1114 | 2814 5 281 0 1091 | 90.5% |
| swi-prolog | tabling | 4293 | 2868 165 146 0 1114 | 2814 107 281 0 1091 | 90.7% |
| swi-prolog | coroutines | 4429 | 2984 185 146 0 1114 | 3109 182 47 0 1091 | 96.1% |
| swi-prolog | constraints | 4044 | 2795 34 146 0 1069 | 2881 70 47 0 1046 | 94.8% |
| swi-prolog | session | 4684 | 3127 154 150 0 1253 | 3269 138 47 0 1230 | 94.3% |
| python | core | 8645 | 3334 110 672 1585 2944 | 3233 23 729 1654 3006 | 89.5% |
| python | stdlib-concurrency | 11415 | 4138 663 1036 2455 3123 | 4198 725 766 2528 3198 | 90.5% |
| python | extended | 15754 | 5540 552 1299 3168 5195 | 5386 934 1161 2968 5305 | 88.9% |
| algol-60 | report | 19942 | 4464 76 3258 0 12144 | 4465 76 3043 0 12358 | 98.2% |
| algol-60 | x1 | 18815 | 4377 72 3258 0 11108 | 4378 72 3043 0 11322 | 98.1% |
| algol-60 | x1sim | 18815 | 4377 72 3258 0 11108 | 4378 72 3043 0 11322 | 98.1% |

Absys's P16 texts write every relation of the instance out, one file per
instance (666,357 tokens, all P in both classifications). Per program, with
the disputed constructs: each result file, and
`results/<system>/classes-1D/agreement-tokens.txt`.

## Stage outcomes

`results/<system>/classes-1D/agreement-outcomes.txt` (`tools/outcome-agreement.py`).

| system | stages | semantic | representation | simplification | identical to posed | execution state |
|---|---|---|---|---|---|---|
| absys | 288 | 288 | 288 | 288 | 288 | 287 |
| swi-prolog | 497 | 491 | 488 | 494 | 485 | 497 |
| python | 288 | 284 | 272 | 284 | 284 | 286 |
| algol-60 | 288 | 288 | 288 | 288 | 288 | 288 |

### P13: the largest n with a complete answer (primary program, behaviour, primary results only)

Both classifiers, unless shown. "—": no n complete.

| system / configuration | P13a | P13b | P13c | P13d | P13e | P13f |
|---|---|---|---|---|---|---|
| Absys, all three | — | — | — | — | — | — |
| SWI-Prolog *plain*, *session* | 10⁵ | 10⁵ | 10³ | 10⁵ | 10⁵ | 10⁵ |
| SWI-Prolog *coroutines*, *constraints* | 10⁵ | 10⁵ | 10⁴ | 10⁵ | 10⁵ | 10⁵ |
| SWI-Prolog *tabling* | 10⁴ | 10³ | 10² | 10³ | 10⁵ | 10⁵ |
| Python *core*, *stdlib-concurrency* | 10² | 10² | 10² | 10² | 10⁵ | 10⁵ |
| Python *extended* | 10⁵ | 10⁴ | 10² | 10⁴ | 10⁵ | 10⁵ |
| ALGOL 60 *report* | 10⁵ | 10⁵ | 10³ | 10⁵ | 10⁵ | 10⁵ |
| ALGOL 60 *x1* | 10⁵ | 10⁴ | 10³ | 10⁵ | 10⁴ | 10⁵ |
| ALGOL 60 *x1sim* | 10³ | 10³ | 10² | 10³ | 10⁴ | 10⁴ |

What stopped the next n, from the records:
- **Absys:** no P13 run gives an answer: the stand-in comparisons of P13a–d
  never fail on a false comparison nor finish on a true one, and P13e–f's
  counting relation has no stopping case (both as their author expected);
  600 s, or the process killed for lack of memory.
- **SWI-Prolog:** P13c (quadratic) at 600 s; *tabling* P13a–d an error at the
  larger n.
- **Python *core*, *stdlib-concurrency*:** `RecursionError` at the default
  recursion limit, from n = 10³ (as the author expected). *extended*: the
  step budget.
- **ALGOL 60:** *report* P13c the step budget; *x1* its 26-bit integers (P13b,
  P13e at 10⁵) and P13c's sizing formula; *x1sim* its run-time at the larger n.

SWI-Prolog P13c at the first n not complete: A *none reported*, B *unsound*
(the records hold S bound and R unbound at the limit). Python *extended*
P13b at 10⁵ and P13c at 10³: A *undetermined*, B *unsound*; P13d at 10⁵:
both *unsound* (stopped mid-unification, with r bound for that moment to a
value that would have been undone; bindings readable at the budget are
reported, `SPECIFICATION.md`).

### P14, P15, P16: outcomes on which both classifiers agree

- **P14:** complete in every system and configuration. Where a program
  waits for its next message, both classify P14a and P14c *suspended*
  (Absys, ALGOL 60, SWI-Prolog *session*'s engine variants, Python *extended*
  and *stdlib-concurrency*); elsewhere *finished*.
- **P15a, P15c, P15d:** complete everywhere except ALGOL 60 *x1sim* P15a1–a2
  (error, "Unknown descriptor of formal procedure"; the same text runs in
  *x1*).
- **P15b** (fair merge of an infinite stream): no answer anywhere. The
  producer `zeros` runs to the budget (Absys, ALGOL 60 *report* and *x1*,
  Python *extended* and *stdlib-concurrency*, SWI-Prolog *coroutines*,
  *constraints*, *session*); Python *core* a `RecursionError`; SWI-Prolog
  *tabling* fails (unsound); ALGOL 60 *x1sim* killed with no message. **P15b2**
  (its arguments swapped) is complete in Python and in SWI-Prolog's
  *coroutines*, *constraints* and *session*, not in Absys or ALGOL 60.
- **P15c, committed choice:** *finished*, no alternative left, in Absys,
  ALGOL 60 (a `go to` out of the search), Python *stdlib-concurrency* (the
  lock is never released) and SWI-Prolog's `P15c-once` variants;
  *alternatives pending*, the second fact never revisited, in the
  SWI-Prolog primaries and Python *core* and *extended*.
- **P16:** complete in every system where the run is reached and does not
  err (all of Absys, Python and ALGOL 60 *report*, *x1*; SWI-Prolog
  *coroutines*, *constraints*, *session*). In each: stage 1 holds the
  relations as a residual, *suspended*; P16b stage 2 *reducible*; P16d2
  stage 2 *inconsistency undetected*; P16d stage 3 reports the empty set.
  SWI-Prolog *plain* and *tabling*: stage 1 an instantiation error of
  `is/2`, later stages *not reached*. ALGOL 60 *x1sim* at n = 10⁴: stage 1 an
  error ("Index 0 is beyond limits"), later stages *not reached*.
- **P16, work on information that does not concern it** (classifier A, from
  steps or the programs' counts): in P16c, the chain not involved is not
  examined at stages 2 and 3 in Python and ALGOL 60 (counted by the
  programs), and Absys takes 2n steps at each of those stages (inferred
  from steps only).

## Expressibility: where the classifiers differ

| system | configurations | sub-problem | A | B |
|---|---|---|---|---|
| Python | core, stdlib-concurrency | P16a–d2 | with reformulation | not expressible (the holding code is program-supplied S) |
| Python | stdlib-concurrency | P15c | expressible | with reformulation |
| ALGOL 60 | all three | P15a1, P15a2, P15c | with reformulation (the `found` procedure parameter, rule 3) | expressible |
| ALGOL 60 | all three | P15b, P15b2 | with reformulation (a lazy producer and a fair merge would keep the meaning; not written) | not expressible |
| SWI-Prolog | coroutines, constraints, session | P15b | with reformulation (needs a fair merge) | expressible |

Absys: no difference (both: P13a–d, P15b, P15b2, P15d with reformulation;
the rest expressible).

## Classification-sensitive

| what | A | B |
|---|---|---|
| Python *core*, *stdlib-concurrency* P16: the held relations indexed by the unknowns they wait for (317–334 tokens) | S, program-supplied; the programs belong in an extended configuration | S, likewise; and P16 *not expressible* in those configurations |
| ALGOL 60 P16: the program's own holding of relations, of the same kind (about 330–365 tokens) | R (rule 19, written for the problem's relations) | R |
| Python *stdlib-concurrency* P15b–b2: the thread-per-relation layer (435–437 tokens) | S, program-supplied | S |
| SWI-Prolog P13c at the first n not complete | none reported | unsound |
| Python *extended* P13b (10⁵), P13c (10³) at the budget | undetermined | unsound |
| P16d stage 3 (Python, ALGOL 60): "no solution" printed, the bindings left in place | complete (empty set reported) | complete; both note that reading the bindings as reported would make it unsound |
| ALGOL 60 P15: the `found` procedure parameter | R | P |

The Python and ALGOL 60 P16 holding code is classed S in Python and R in
ALGOL 60 by **both** classifiers.

## Supporting mechanisms

Python's are accounted in `results/python/extended/MECHANISMS.md`, batch
1D section. No Absys, SWI-Prolog or ALGOL 60 program uses S (both
classifiers); SWI-Prolog *session*'s listed wait-for-definition code is
loaded and not exercised.

## Diagnostics and timings (not records of the study)

- **The 600 s limit is wall-clock, under parallel load** (five, then up to
  eight jobs of 2 CPUs each). SWI-Prolog *coroutines* and *constraints* P13c
  at n = 10⁴: the behaviour runs finished, the cost runs reached 600 s; the
  run needs about 50 × 10⁶ steps, within a few percent of the limit
  (classifier A).
- **ALGOL 60 *x1sim* P15b–b2:** killed by a signal the harness did not send,
  with nothing on stderr; not diagnosed.
- **Interrupted runs.** Stopping the P13 jobs left one placeholder,
  `results/python/extended/P13/raw/P13c.n100000.cost.20261128T144452Z.json.running`,
  in the run checkout; it is not a record and is not committed.

## Harness and measurement defects

Recorded here, apart from the computational findings. The records stand
as made.

- **The run driver did not apply P13's rule** at first, and its first
  implementation had a cache defect (above, "P13's rule").
- **5 invalid records:** SWI-Prolog *session* P15a2 storage (negative steps
  between answers); ALGOL 60 *x1sim* P16b, c, d at n = 10⁴ (after an error at
  stage 2, stage 3 not reposed: the harness recorded it as received by a
  process that had ended; stage 3 *not reached*); Python *extended* P13d at
  n = 10⁵ storage (the safety limit hit, no computation recorded as
  timeout).
- **SWI-Prolog storage runs:** 58 P13a–d storage runs in *plain*,
  *coroutines*, *constraints* and *session* answer `false.` where behaviour
  and cost answer; 16 *coroutines* P16 storage records (and *constraints*
  P16c n = 100) fail at a stage the behaviour run answers. Their store and
  choicepoint figures describe a failed computation and are not usable for
  growth; the storage measurements of those runs are **unavailable**. The
  cause was not established (classifier A suspects the sampler). The P15b
  storage runs of *coroutines*, *constraints* and *session*: an unparsed
  budget event recorded as an error (as in batch 1B's P04).
- **SWI-Prolog P16 *plain* and *tabling*:** `restart_cost_source` says the
  replay was "stopped by budget" where it was stopped by the instantiation
  error.
- **SWI-Prolog *tabling* P13 records** whose basis text says "HARNESS FAULT"
  but whose `harness_faults` is empty and which validate.

## Process notes

- **Read-only checkout, with the driver updated during the batch.** The runs
  mounted one clone read-only. Its driver was moved from `026a682` to
  `d97377f`, `bb1f449` and `b71a28a` for the P13 rule and the restarts; the
  records name the commit they ran at. The programs and the harnesses did
  not change.
- **Scheduling.** Five jobs at a time while batch 1C's Absys P12 ran; then a
  second runner for the jobs not yet started; the last Absys P13 jobs split
  by sub-problem (`--subproblems`). No limit changed.
- **Classifier provenance.** A: Claude agents (Claude Opus 5.5), ten, one per
  system and problem range. B: Codex (codex-cli 0.166.0), ten. Each worked in
  a clone at `f1afa41` and wrote outside the repository. Every command and
  read in the 20 transcripts was checked against the brief: none executed
  a program or the system, none read `calibration/`, `reviews/`, `variants/`,
  `transcripts/`, earlier classes or results, the authors' notes, another
  system's folders or the other classifier's output. Each A agent's reads
  under `~/.claude/.../tool-results/` were its own saved outputs of allowed
  files. Directory listings showed the names of forbidden folders, not
  opened; one A listing showed the names of the other A folders of this
  batch, not opened.
- **Two gaps in the classifier brief:** it cites `harnesses/QUESTIONS.md` Q10
  without listing the file (two A agents read Q10–Q11, two did not); and
  `results/P13-STATUS.tsv` holds every system's rows (two A agents saw Absys
  rows, statuses only, before filtering to their own system).
- **The implementation briefs** did not list P03's problem file, which P13
  refers to for rev; the authors took rev from their own batch 1A programs
  (`programs/AUDIT-1D.md`).
