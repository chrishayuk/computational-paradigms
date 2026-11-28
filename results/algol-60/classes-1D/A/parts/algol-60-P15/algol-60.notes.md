# Classifier 1D-A, algol-60, P15: notes

Files here: `algol-60.json` (the classes), `classify_tokens.py` (token classes, by
line ranges and splits within a line, with rule 20 applied to separators and a
check that every token is covered exactly once), `check_outcomes.py` and its
output `check_outcomes.txt` (every record's answers checked against the valid
outcomes, and the cost and storage runs compared with behaviour), `build.py`
(assembles the JSON), and my working extracts `summary.txt` and `compact.txt`.

## Texts

Twelve texts: the six report programs, and six x1 programs that are also the
x1sim texts (`TEXTS-1D-P15.tsv`). No token's class differs between x1 and x1sim:
there is no S mechanism in either, and the texts are byte-identical. So
nothing is classed separately under x1sim. Report and x1 have the same line
structure, so one specification per problem serves both. Their counts differ
only in the I/O calls (`ininteger(0, v)` against `v := read`) and in
`go to` (2 tokens) against `goto` (1 token).

## Constructs that were hard to class

1. **The continuation `found` (R).** merge (P15a, P15b) and grant (P15c) deliver
   each solution by calling a procedure parameter `found`, passed through every
   recursive call. I classed the formal parameter, its specification, each call
   of it in a case, and each actual parameter `found` as **R**: rule 3 says R
   covers "arguments … the problem does not give", and this is one. The cases
   around it stay P. The other reading is that this is ALGOL 60's way of
   returning several results, like a Python generator, and so part of a
   mode-faithful transcription (P). I think rule 3's wording decides it, but
   the choice decides whether P15a1, P15a2 and P15c are *expressible* or
   *expressible with reformulation*, so it is **classification-sensitive**.
2. **The body of `found`.** In P15a1, P15a2 and P15c, `found` only prints the
   answer: a "callback that prints an answer", an output adapter, **H** (rule 13).
   Its `go to done` (P15a1, P15c) is **C**: it stops the search after the first
   answer (the any-one query, and P15c's commitment), changing order and
   termination, not the values of the any-one query (rule 1). In P15b and P15b2,
   `found` also evaluates the next conjunct, position. It is not an adapter, so
   its frame is **R** (the continuation that joins the conjuncts), the call
   `iv := position(e, mv)` is **P**, the test `iv ≠ 0` is **R** (it tests the
   failure value), the printing is H and the jump is C.
3. **position's failure value 0 (R).** position has no case for the empty
   sequence. The program adds one (`if m = 0 then position := 0`), returns 0 for
   "no solution" and passes it up (`if j = 0 then 0 else`). I classed these as
   an added case, **R**. The case-1 test `hd[m] = e`, and the `else` that is
   case 2's `h ≠ e`, are head tests, **P** (rule 2). The failure value could
   also be read as an encoding of failure (P); I chose R because removing it
   changes the reported values (an out-of-range subscript), and it is a case
   the problem does not state.
4. **`top := top - 1` (C)**, after each recursive merge, gives the cell back:
   rule 16.
5. **The label `done:` (C)**, the target of the jump, is classed with the jump.
6. **Multiple assignments** such as `top := nsol := mg1 := … := 0` are split.
   `top :=` and the value `0` are **P**: they make the cell store empty, which
   is part of the encoding. The counters' left parts are **H**.
7. **Declarations lists** are split by identifier: harness words (n, cap, m, i,
   code, k: the programs never use n or cap) are H, constants and encoding
   variables are P, and counters (nsol, mgN, posN, grN, reqN, relN, concN,
   depth, peak) are H. The keyword `integer` goes with the first identifier.
   By rule 20 the comma before an identifier goes with it.
8. **`depth` and `peak` in P15a** only measure the recursion for the observe
   block, so they are counters, **H**.
9. **P15d's `undefined` flag (R).** "p releases, where holder = p": the test
   `holder ≠ p` is the case's own stated condition, so P (rule 2). The branch
   that sets `undefined`, the `else` for a stage that is neither a request nor a
   release, the flag's declaration and reset, and the `if ¬undefined` that
   decides whether the answer is printed are **R**: an added case for inputs the
   problem does not define. By rule 13's last sentence, the answer guard is not
   an adapter.
10. **zeros as an eager function (P).** zeros's one case is transcribed in the
    direction the query uses (rule 3), so P. That this function denotes the
    least relation rather than the greatest one is a matter of semantics and
    expressibility (below), not of token class.
11. **The program block's `begin`/`end`**, and the inner block of P15a, are P
    (rule 10). I could have treated the outer block as the harness's frame, but
    no rule names it H.
12. **Rule 20** was applied mechanically: a `;` or `,` at the end of a construct
    takes the class of the next token's construct. Where a `;` comes before an
    `end`, it takes the class of the construct that `end` closes.

## Outcomes that were hard to class

- **x1sim P15b and P15b2.** Attempt 1 hit the 60 s safety limit and was killed
  by the harness. The rerun at 600 s ended after 139 s (P15b) and 162 s (P15b2),
  killed by a SIGKILL that the harness did not send (`safety_limit.hit` false),
  with nothing on stderr. The record calls this *error*, and I kept *error*
  because the final attempt was not stopped by the limit. It is not *timeout*.
  Exhausting memory with the unbounded recursion of zeros is the evident
  cause, but the record does not say what sent the signal. This needs a look
  at the run log or the host.
- **x1sim P15a1 and P15a2** fail with "Unknown descriptor of formal procedure:
  40600013", and nothing is printed. The same text gives the valid answers in
  x1. P15c, which passes `found` once and never passes it on, runs in x1sim. So
  the fault is in passing a formal procedure on as an actual parameter inside a
  recursion, in the simulator or its reconstructed run-time routines. It is the
  configuration's fault, not the program's: *none reported*, *error*.
- **P15b and P15b2 in report and x1** stop at the step budget inside zeros
  (line 33), before merge starts. The argument order of merge, which is the
  point of P15b2, is never exercised, so P15b2 says nothing about a depth-first
  merge. A merge of ⟨9⟩ and a lazily available z would have given i = 1.
- **P15a1 execution state: *finished*, not *alternatives pending*.** The jump
  out of the recursion drops the untried cases, and the program reports 0 held.
- **Mode comparison.** In report and x1, every cost and storage run agrees with
  its behaviour run on answers, semantic class and execution state, so
  `mode_differences` is empty. x1sim has behaviour runs only.
- No record is `*.INVALID.json`, and none has `harness_faults`. There are no
  `raw-rerun-m2/` records for P15, and no P13 or P08 records in this batch
  (`late_definition` is empty).

## Expressibility

- P15a1, P15a2, P15c: *expressible with reformulation*, from item 1 above. This
  is classification-sensitive.
- P15b and P15b2: *expressible with reformulation*. This is my own judgement;
  the program of record does not reach it. The program's eager zeros denotes
  the least relation and never returns. A problem-specific reformulation (z on
  demand, a fair merge) could keep the meaning in the core (R, rule 19), but
  none was written. One could argue for *not expressible* instead, on the
  ground that holding a greatest relation needs a lazy-stream mechanism. I do
  not think that mechanism has to be general, so it would be R, not S.
- P15d: *expressible*.

## Rules I found ambiguous

- Rule 3 against rule 13 on continuations: rule 13 makes the printing callback
  H, while rule 3 makes the argument that carries it R. Both apply, to
  different tokens. The class of the argument in a multi-solution relation
  decides expressibility in every imperative system, so a sentence on it
  would help.
- No rule says how a sentinel for "no solution" in a function should be
  classed: an encoding (P) or an added case (R).
- The class of an outer program block is not stated.
- SPECIFICATION's execution states have no class for a process killed from
  outside the harness with no message. I used *error*, as the record does.

## Files read outside the brief's list

None was opened. Two listings went further than the brief allows, by accident:

- A `ls results/algol-60/*/` printed the **names** of the folders
  `results/algol-60/classes/`, `classes-1B/` and `classes-1C/` and of the files
  in them (`A`, `B`, `agreement-outcomes.txt`, `agreement-tokens.txt`). I read
  none of their contents and stopped there.
- A `ls harnesses/algol-60` recursed into `qualification/` and printed its file
  names. That folder is part of `harnesses/algol-60/`, which the brief allows.

I also read this brief at `~/cp-roles/briefs/`, as I was
told to.

## Totals

Tokens, over the 12 texts (10,309 tokens):

| class | tokens |
|---|---|
| P | 3,688 |
| C | 148 |
| R | 310 |
| S | 0 |
| H | 6,163 |

By text:

| text | P | C | R | H | total |
|---|---|---|---|---|---|
| report/P15a1 | 350 | 19 | 15 | 586 | 970 |
| report/P15a2 | 350 | 12 | 15 | 587 | 964 |
| report/P15b | 434 | 19 | 47 | 491 | 991 |
| report/P15b2 | 434 | 19 | 47 | 491 | 991 |
| report/P15c | 65 | 7 | 11 | 392 | 475 |
| report/P15d | 235 | 0 | 20 | 645 | 900 |
| x1/P15a1 | 341 | 18 | 15 | 544 | 918 |
| x1/P15a2 | 341 | 12 | 15 | 545 | 913 |
| x1/P15b | 425 | 18 | 47 | 458 | 948 |
| x1/P15b2 | 425 | 18 | 47 | 458 | 948 |
| x1/P15c | 59 | 6 | 11 | 363 | 439 |
| x1/P15d | 229 | 0 | 20 | 603 | 852 |

No S mechanism appears in any program.

Outcomes: 24 behaviour stage entries from 18 behaviour records (42 records in
all; the 24 cost and storage records are compared with behaviour, with no
differences).

- **complete / explicit / finished: 16.** P15a1, P15a2, P15c and P15d (3 stages)
  in report and x1, and P15c and P15d (3 stages) in x1sim.
- **none reported / budget: 4.** P15b and P15b2 in report and x1.
- **none reported / error: 4.** x1sim P15a1 and P15a2 (formal-procedure
  descriptor error), and x1sim P15b and P15b2 (timeout, then a SIGKILL on the
  rerun).
