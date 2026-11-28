# Classifier A, python, batch 1D, P13 and P14: notes

Output: `python.json` beside this file. Scripts I wrote, all here, all read-only on the
repository: `showtok.py` and `lines.py` (show token files by line), `classify_tokens.py` (the
token classes, construct by construct, from the frozen token files; never re-tokenizes),
`summarize.py`, `table.py`, `compare.py` (read the records, check answers against the valid
outcomes, compare cost and storage runs with behaviour runs), `check_budget_bindings.py` (the
bindings observe() read at the budget, against the valid outcomes), `build.py` (writes
`python.json`) and `check_output.py` (valid JSON; every token of every text covered exactly once:
passes for all 19 texts). No program of the study and no harness was run.

## Texts

The 19 distinct texts of `TEXTS-1D-P13-P14.tsv` are classed once each, under their first path.
The core P13 texts are also stdlib-concurrency's, and core P13e/P13f also extended's. No token's
class differs between those configurations (no S mechanism, thread or import in any of them), so
none is classed twice.

## Constructs that were hard to class, and why

- **`known = {}` in P13** (H) but **in P14** (P). In P13 the dict only collects the answers for
  `cp.bindings` (rule 13). In P14 the program tests it (`if r not in known`) and binds r in it: it
  is the representation of the unknowns r, so P.
- **`if r not in known:`** (core and stdlib P14): R by rule 19 (a test of which places of r = c
  are known). The two branches under it are P (computing r from c; testing the fully known
  relation). For the problem's inputs every READ names a fresh r, so the test never decides
  anything; it could be read as a defensive transcription of r = c (P). Classification-sensitive
  for 9 tokens per program (with its INDENT and DEDENT).
- **The explicit "no case of run holds" branch** (`else: failed.append(message)` in core/stdlib,
  the final `return False` in extended): R, as a case the problem does not give (rule 3). Under the
  least-relation reading no case means failure, which a Prolog program writes with no tokens; a
  classifier could also call it P. 12 tokens (core/stdlib) and 3 (extended).
- **`failed`** and the appends that record that r = c fails: P (rule 1: removing them changes the
  values reported on inputs where run fails, which a hidden variant with a repeated r could make).
- **stdlib P14's process.** The problem says a counter implemented as a process holding its count
  is P. I classed the process's own structure as P (`def counter`, `while True`, the END test,
  `return`, `run(message)`) and every thread or queue call as C (`inbox.get`, `task_done`, `put`,
  `join`, `threading.Thread`, `start`, the imports, `def send`). So the stage's message reaches
  the counter through C (`send(...)`). `processes` and its `clear`/`append` are H (their only
  effect is what observe() reads). `END = None` is P (the encoding of the end of the sequence,
  case 1), though only P14b ever sends it.
- **extended P14.** `q.wait(Run(rest, c + 1))`: the call is C (a freeze call, S-mechanisms.md),
  its argument `Run(rest, c + 1)` is P (the body run(s, c + 1)), rule 10. The `isinstance(t, Var)`
  test and its `return t` are R (rule 19: the verdict to wait and what it waits on). The class
  `Run` (goal wrapper written for this problem's relation) is R by rule 19, except the freeze call
  inside it (C), the failure record (P) and `__repr__` (H, output adapter for observe()).
  `end = [stream]` and `end[0] = rest` are R (an auxiliary pointer to the open tail). `term`,
  `send`'s binding of the tail, `reads`, the stream Var and P14b's construction of the sequence are
  P (rule 15: construction of the encoded stage information). `q = Queue()` is C (the scheduler
  instance); `q.run()` C.
- **extended P13.** `unify` (with `binder = Queue()` and `trail = []`) is the program's own S
  mechanism "unify" (rule 15 names a unifier as S); `children` and `done` its own S mechanism
  "resolution" (rule 19, general over relations). The imports of S are S (the program's access to
  the listed mechanism; the mechanisms' own tokens are counted once in S-mechanisms.md). The
  `for _ in search(...)` header is C (search directive), except `, stack`, H, since the stack is
  passed only so it can be registered with `cp.pending` (rule 13; `stack = []` H likewise).
  `m, n = deref(m), deref(n)` is P (rule 15: reading the encoded arguments in the direction the
  query uses). `plus` (k = h + j evaluated one way) is P by rule 8.
- **`START = 1`.** The constants block's entry is the stage's information (P), although the
  program never executes it.
- **Separators.** A comma before `st.params["n"]` is H when that argument is only the read
  (rule 20), and P in `st.params["n"] + 1` (P13e/P13f), where the argument is the P expression.
- **INDENT/DEDENT** take the class of the compound statement they open or close (rule 10);
  NEWLINE the class of its statement.

## Outcomes that were hard to class, and why

- **Extended P13 at the budget (P13b n=10^5; P13c n=10^3, 10^4, 10^5).** observe() read s bound to
  exactly <1..n> and k or r unbound; the undecided goals are on the registered search stack, which
  observe() renders only as opaque iterator objects. I classed these *undetermined* / *residual* /
  *reducible*: the residual cannot be read, so its equivalence cannot be established from the
  report. Two other readings are defensible: *none reported* (no answer for the query, k or r
  never bound), or *unsound* (a free r, read as a solved form, denotes invalid outcomes). The rule
  on bindings "reported at the moment a budget runs out" does not say how an unbound unknown with
  unreadable pending goals is read. **I think this rule is ambiguous.**
- **Extended P13d n=10^5 at the budget.** observe() read r bound to <73963..1>, which is not the
  valid r. The binding is transient. The budget paused the thread inside `unify()` while it was
  trying racc's case 2 (racc(<>, b, b)) on a nonempty a. unify takes the pair (c, b) off its stack
  first, binding r to the accumulator, and only then fails on (a, <>) and undoes the binding. By
  the letter of the "reported" paragraph this is *unsound*, and I classed it so. That is a
  property of the instant the budget fell, not of the program's logic. The cost run reproduces it
  exactly (the budget is an exact instruction count). The storage run is the harness fault below.
- **P14 stages with no unknowns (stages 1, 2 and 4 of P14a/P14c, before r1 or after).** No answer is
  given and no failure is registered. I classed these *complete* / *explicit*, since the valid
  outcome is "no unknowns", i.e. the one empty solution. A classifier could instead read them as
  *none reported*.
- **Core P14 execution state** is *finished* at every stage, as the harness reads it. The count is
  held as a value (a dict entry replaced), and the process is not restarted: it waits in
  `cp.stage()`. Extended and stdlib-concurrency are *suspended* (a goal waiting on the unbound
  stream tail; a thread blocked on its inbox), except P14b, *finished*.
- **Core and stdlib P13a–P13d at n ≥ 10^3**: *error*, `RecursionError: maximum recursion depth
  exceeded` in range_ (the first relation called), *none reported*. The stage was reached and
  executed, so it failed on its own account (AMENDMENTS 3.2). An error is neither the budget nor
  the safety limit, so P13's rule did not stop the larger n; P13-STATUS agrees (primary results).

## Harness fault, outside-protocol runs, measurement reruns

- `extended/P13/raw/P13d.n100000.storage.20261128T145910Z.INVALID.json`: the computation reached
  its budget (10^8, state budget). The fixed 600 s safety limit then ran out before observe() and
  the storage measurement were recorded. The process was killed, and observe() recorded nothing.
  I classed it *budget* (the budget ran out first, so not *timeout*) and *none reported*, with
  `harness_fault: true`. It differs from the behaviour run on the semantic axis only (behaviour:
  unsound transient binding). That is an instrumentation disagreement, which I report under
  `mode_differences`.
- Executed outside protocol: extended P13c n=10^4 and 10^5 behaviour, and n=10^4 cost and storage
  (P13c n=10^3 was stopped by the budget). The behaviour entries carry `outside_protocol: true`.
  The cost and storage runs classify the same as their behaviour run, so they have no
  `mode_differences` entry. The n=10^5 cost and storage runs are *not run (rule)* and have no entry.
- There are no `raw-rerun-m2/` records for P13 or P14, and no P13/P14 line in a rerun-m2 log
  (`results/python/rerun-m2-log.tsv` does not exist).
- Every other cost and storage run classifies exactly as its behaviour run, so `mode_differences`
  has the one entry.

## Expressibility, late definition, S

- Every configuration and sub-problem is *expressible* (P13a–d by forward transcription or by
  relations under S's search; P13e/f native, rule 18; P14 by the process or stream reading the
  problem allows). The R tokens of P14 are small defensive extras (core, stdlib) or the holding
  that Python lacks natively (extended). None of them is forced in order to transcribe the
  definitions.
- Late definition (P08) is not in this batch: `late_definition` is empty.
- S: extended P13a–d use the backtracking search (listed; 9 import tokens) and the suspension
  queue (listed; 11), plus two of their own: unify (183 tokens) and resolution (70). Extended P14
  uses the suspension queue only (11). Every other program uses none (threading and queue are
  external mechanisms of stdlib-concurrency, classed C, not S).

## Rules I think ambiguous

1. The reading of bindings at the budget when unknowns are unbound and the remaining goals are
   unreadable (above). The same rule turns a transient binding inside a unifier into an *unsound*
   report.
2. Rule 19 for a known-test that the problem's inputs never exercise (P14's `r not in known`).
3. Whether an explicit "no case holds" branch is R (a case not given) or P (the least relation's
   failure, written out).
4. Whether imports of S mechanisms are S, or C as "the code around them".

## Files read outside the brief's list

- `harnesses/QUESTIONS.md` (the common one, not `harnesses/python/QUESTIONS.md`): only Q10 and the
  start of Q11, which `grep -A 25` printed. The brief cites Q10.
- No file was read in `calibration/`, `reviews/`, `variants/`, `transcripts/`, the earlier
  classes, or the author's notes. Directory listings showed the names of
  `results/python/classes*`, `calibration/` and so on, but I opened none of them.
  `results/P13-STATUS.tsv` (allowed) also holds other systems' rows. I saw some absys rows in its
  first 100 lines before filtering to python.

## Summary

**Tokens** (19 texts, 9,025 tokens): P 3,345; H 3,691; C 445; R 419; S 1,125.

| text | total | P | C | R | S | H |
|---|---|---|---|---|---|---|
| core/P13a | 191 | 58 | 0 | 0 | 0 | 133 |
| core/P13b | 252 | 108 | 0 | 0 | 0 | 144 |
| core/P13c | 307 | 156 | 0 | 0 | 0 | 151 |
| core/P13d | 279 | 128 | 0 | 0 | 0 | 151 |
| core/P13e | 98 | 26 | 0 | 0 | 0 | 72 |
| core/P13f | 111 | 29 | 0 | 0 | 0 | 82 |
| core/P14a | 288 | 142 | 0 | 21 | 0 | 125 |
| core/P14b | 300 | 144 | 0 | 21 | 0 | 135 |
| core/P14c | 300 | 154 | 0 | 21 | 0 | 125 |
| extended/P13a | 683 | 122 | 17 | 0 | 273 | 271 |
| extended/P13b | 855 | 272 | 17 | 0 | 273 | 293 |
| extended/P13c | 923 | 340 | 17 | 0 | 273 | 293 |
| extended/P13d | 836 | 253 | 17 | 0 | 273 | 293 |
| extended/P14a | 766 | 295 | 39 | 102 | 11 | 319 |
| extended/P14b | 742 | 284 | 39 | 89 | 11 | 319 |
| extended/P14c | 778 | 307 | 39 | 102 | 11 | 319 |
| stdlib-concurrency/P14a | 429 | 171 | 85 | 21 | 0 | 152 |
| stdlib-concurrency/P14b | 446 | 173 | 90 | 21 | 0 | 162 |
| stdlib-concurrency/P14c | 441 | 183 | 85 | 21 | 0 | 152 |

**Outcomes**: 111 behaviour entries (P13: 72 runs of 1 stage; P14: 3 configurations × 13 stages).

- 58 *complete* / *finished*.
- 24 *complete* / *suspended* (extended and stdlib P14a, P14c).
- 24 *none reported* / *error*: the RecursionError of core and stdlib P13a–d at n ≥ 10^3.
- 4 *undetermined* / *residual* / *budget*: extended P13b n=10^5 and P13c n=10^3–10^5; two of
  them, P13c n=10^4 and 10^5, are outside protocol.
- 1 *unsound* / *budget*: extended P13d n=10^5, a transient binding.

Every P14 stage of every configuration is *complete*. One mode difference: the harness-fault
storage run of extended P13d n=10^5 (*none reported* against behaviour's *unsound*; both
*budget*).
