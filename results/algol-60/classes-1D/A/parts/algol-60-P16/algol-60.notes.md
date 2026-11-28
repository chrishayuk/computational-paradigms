# Classifier 1D-A: ALGOL 60, P16. Notes

Output: `algol-60.json`, beside this file. The scripts that produced it are here too:
`load.py` (reads the token files), `classify_tokens.py` (the token classes), `summarize.py`,
`check_outcomes.py` (parses each answer and observe block and compares it with the valid
outcomes) and `build_output.py`. Intermediate files: `tokens.json`,
`check_outcomes.{behaviour,cost,storage}.json`, `mode_metrics.json`, `beh_summary.txt`.
None of them ran any program or the system. They read only the token files and the records.

## Texts

There are ten distinct texts (`TEXTS-1D-P16.tsv`): five report `.alg` files and five x1 `.a60`
files. Each x1sim program is byte-identical to its x1 program (checked with `cmp`), and no
token's class differs between x1 and x1sim, because neither has an S mechanism. So each x1 text
is classed once, under `x1/`, and those classes stand for x1sim as well.

Every token of every text is covered exactly once. The script asserts this.

## Constructs that were hard to class, and why

1. **The holding layer is R, not S (rule 19).** The procedures `occur`, `give`, `decide`,
   `propagate` and `pose`, the holding part of `examine`, and their store (`rk ra rb rc`,
   `held`, `kn`, the occurrence lists `ohd otl orel onext`, the queue `qu qh qt`) together
   form an occurrence-list propagator.
   - **Why R.** Its shape is that of a general propagator. But its store is fixed to this
     problem's relation kinds and arities: succ, x = k, the five-place sum of P16b and the
     equality of P16d2. `examine` dispatches on exactly those kinds. The program's own comment
     says it was written for the problem. I judged it "written for the problem's own
     relations", so it is R in the core configuration.
   - **If it were S.** Every P16 program would then belong to an extended configuration.
     Since `S-mechanisms.md` lists none, P16 would be *not expressible* in report, x1 and
     x1sim. This is the most consequential judgement in the batch.
   - **Size.** The R spans that make up these procedures, headings included, come to 336
     tokens (P16a, P16c, P16d), 365 (P16b) and 331 (P16d2).
2. **The evaluator split (rule 19).** Inside `examine`:
   - **P:** every computation of a place (`give(b, val[a] + 1)`, `give(a, val[b] - 1)`,
     `give(a, rc[r])`, the sum and its missing place in P16b, the equality in P16d2) and every
     test of a fully known relation (`if val[b] ≠ val[a] + 1 then inconsistent := true`, and
     so on);
   - **R:** the `kn[...]` tests, the `else` that is the verdict to wait, `decide(r)`, the
     `unk`/`miss` scan, and the kind dispatch `if rk[r] = 1`;
   - **H:** the counters interleaved with them (`sx sd sw fx tx sxx sxy`, `ex[r]`, `mostx`),
     by harness README 2.7.4.
   - **In `give`:** I classed `val[u] := v` as P (the unknown takes the value computed for it)
     and the rest of `give` as R. Another reader could put all of `give` in R.
   - **The P16b sum loop:** its header `for t := 1 step 1 until 5 do` serves both the sum (P)
     and the known-place scan (R). I classed the header P and the scan's `if kn[sp[t]]` R.
3. **The program block and the inner block.** I classed the outer `begin … end` and the inner
   block, whose arrays are sized from n, as P by rule 10: the program as a whole, and the block
   the encoding of the unknowns needs. It could also be argued H or R. The inner block exists
   only because the array bounds depend on n.
4. **Declarations split per identifier.** One declaration statement declares variables of
   every class. I gave each identifier its own class:
   - **H:** harness words (`cap m i code k`) and counters;
   - **P:** `n`, `order`, `nu`, `nx`, `q`, `kval`, `j`, `c`, `tot`, `inconsistent` and `val`;
   - **R:** the store.

   Bound pairs shared by identifiers of different classes go with the last identifier before
   them. So `[1:nu]` is R, although it also bounds `val` (P).
5. **`nu := if n < 1 then 1 else n` (and `nx`).** I classed it P as the encoding's size, the
   unknowns x1..xn. The clamp to 1 is a case the problem does not give and has no effect at
   these n, but it is part of the same assignment.
6. **`order := 1`.** This default, used when no code is given, is R (a case the problem does
   not give). `order := code` is P: the arrival order as the program uses it, which harness
   README 2.7 says is not H. The code-reading loop around it is H.
7. **The initialisation statement.** `nr := nheld := nknown := no := sx := … := 0` zeroes both
   the store and the counters in one assignment. I kept it as one construct, R. README 2.7.4
   makes counters' declarations and increments H, but says nothing of a multiple assignment
   shared with the store.
8. **End-comments.** The frozen tokenizer counts the identifier after `end` (`end occur`,
   `end examine`) as a token, although ALGOL 60 reads it as a comment. I gave it the class of
   its `end`.
9. **Separators.** Each `;` takes the class of the construct that follows it (rule 20), and
   so does each `,` between declared identifiers. So `; decide(r)` is R even when it follows a
   P test.
10. **The answer gate.** `if ¬inconsistent then` (print an answer only when no relation failed)
    is H, as part of the output adapter: it prints a verdict already computed and chooses no
    computation (rule 13).
11. **No C tokens.** Propagation order (the queue, list order) could be read as "explicit
    scheduling" (C). Rule 19 places code that holds relations and decides them as their values
    arrive in R, so I classed all of it R.

## Outcomes that were hard to class

- **P16d, stage 3.** The program prints no `[answer]`. Its observe block says "no solution",
  yet it still prints the x bindings (`[bind x_i]i-1`) and reports the y chain's n − 1
  relations as suspended. I classed it *complete* / *explicit* (the empty set reported as
  empty) / *suspended*.
  - **The alternative reading.** SPECIFICATION Outcomes 1 says a binding `observe()` can read
    counts as reported. On that reading the stage reports bindings that are not valid, and is
    *unsound*. The result is **classification-sensitive** on this point.
  - **Withdrawal.** Stage 2's conclusion is withdrawn here. The program shows it only by
    leaving out the answer and printing "no solution".
- **P16d2, stage 2.** The posed residual denotes the empty set. I classed it *complete* /
  *residual* / *inconsistency undetected* / *suspended*, following the P07f example.
- **P16b, stage 2.** I classed it *reducible*: total = 5x1 + 10m is smaller than the
  five-place sum.
- **P16a, b, c stage 1, and P16c, d stage 2 (the y part).** I classed these *reduced*. A chain
  of n − 1 succ relations over n unknowns with one free cannot be smaller.
- **P16c and P16d, stage 2.** I classed these *residual*, not *explicit*: x is given as values
  while the y relations remain, and `identical_to_posed` is false.
- **x1sim at n = 10000 (all five sub-problems).**
  - **Stage 1.** Stage 1 stops with the run-time error "Index 0 is beyond limits for array
    [1:N]". I classed it *none reported* / *error*.
  - **Stage 2.** Stage 2 is reposed after the error, and its replay of stage 1 errs again. I
    classed it *not reached* (AMENDMENTS 3.2).
  - **Cause.** The record does not establish why the error happens. The same text completes in
    x1 at n = 10000, and in x1sim at n = 1000. A limit of the X1 store is plausible but not
    shown.
- **The three INVALID records (x1sim P16b, P16c and P16d at n = 10000).**
  - **What happened at stage 3.** The harness recorded stage 3 as received "into x1sim's live
    process", but that process had already ended during stage 2's replay. Stage 3 shows error
    with no error text.
  - **How I classed it.** I classed stage 3 *not reached*: the program never received the
    stage, and the run had stopped at stage 1's error.
  - **The fault flag.** All nine stage entries of those records carry `harness_fault: true`.
  - **Rule ambiguity.** The brief's wording covers a stage "posed by reposing" whose replay
    did not reach it. Stage 3 was not posed by reposing, so I applied AMENDMENTS 3.2 directly.
- **Re-created prefixes (report and x1).** Each stage after the first ran in a fresh process
  that was sent the earlier messages again (harness README 3.1, A2). This is not reposing, not
  restart cost and not an intervention, and I recorded it in each entry's observations.

## Measurement modes

- **What was compared.** There are 34 cost and 34 storage records, all report and x1, with
  102 stage entries each. Each was compared with the behaviour run of the same configuration,
  instance and program: execution state, the parsed answer and observe block, the bindings
  and held relations, and the problem operations.
- **Result.** No stage differs, so `mode_differences` is empty.
- **Repeated work.** `name_repeat_evaluations` is 0 at every stage.
- **No reruns.** No `raw-rerun-m2/` exists for P16.

## Expressibility, late definition, S

- **Expressibility.** Every configuration and sub-problem is *expressible with reformulation*,
  because of the rule 19 holding layer. For P16a, the two directions of succ each have an
  entry.
- **P16d2.** Its undetected contradiction is a simplification result, not a change of
  meaning. So it is not *not expressible*. That reading is mine.
- **Late definition.** There is no P08 in this batch, so `late_definition` is empty.
- **S mechanisms.** There are none in any program, and none is listed at phase 4.

## Rules I found ambiguous

- **Rule 19, general versus problem-specific.** No threshold separates a store written for one
  problem from a general one. Here the propagation skeleton is general, but the store and
  evaluator are specific.
- **Rule 20 and rule 10 at block ends.** It is unclear what a `;` takes before `end`, and what
  the inner block takes. I applied rule 20 mechanically.
- **Observed bindings after "no solution" (P16d stage 3).** Should bindings that `observe()`
  reads, but that the program has disowned, count as reported? (See above.)
- **The answer cap.** These programs print one `[answer]` per stage, holding every binding and
  relation, so the cap of 20 never applies.

## Files read outside the brief's list

- **Files read.** None from the repository outside the allowed list. I read the brief itself
  (`~/cp-roles/briefs/classifier-1D-A-algol-60-P16.md`), as instructed.
- **Names seen in directory listings.** Listings of the repository root, `results/algol-60/`,
  its `tokens/` folder and `programs/algol-60/` showed the names of folders and files I may
  not read: `calibration`, `reviews`, `variants`, `transcripts`, `results/algol-60/classes*`,
  `programs/algol-60/README.md`, and the other batches' TEXTS files. I opened none of them.
- **Memory injected into my context.** At the start of the session the harness put into my
  context two index lines of the user's memory file under `~/.claude`. I did not open that
  file; they were injected. Neither line bears on this classification.

## Summary of totals

**Tokens by class.** Totals per text (x1 stands also for x1sim):

| text | total | P | C | R | S | H |
|---|---|---|---|---|---|---|
| report/P16a.alg | 1771 | 248 | 0 | 591 | 0 | 932 |
| report/P16b.alg | 2055 | 271 | 0 | 712 | 0 | 1072 |
| report/P16c.alg | 1807 | 198 | 0 | 591 | 0 | 1018 |
| report/P16d.alg | 1805 | 196 | 0 | 591 | 0 | 1018 |
| report/P16d2.alg | 1809 | 181 | 0 | 618 | 0 | 1010 |
| x1/P16a.a60 | 1680 | 245 | 0 | 591 | 0 | 844 |
| x1/P16b.a60 | 1960 | 268 | 0 | 712 | 0 | 980 |
| x1/P16c.a60 | 1711 | 192 | 0 | 591 | 0 | 928 |
| x1/P16d.a60 | 1709 | 190 | 0 | 591 | 0 | 928 |
| x1/P16d2.a60 | 1719 | 181 | 0 | 618 | 0 | 920 |

- **report:** P 1094, R 3103, H 5050, C 0, S 0.
- **x1 (and x1sim):** P 1076, R 3103, H 4600, C 0, S 0.

**Outcomes.** There are 153 behaviour stage entries: 21 runs in each of 3 configurations, with
2 or 3 stages each.

| semantic / representation / simplification / execution state | entries |
|---|---|
| complete / residual / reduced / suspended | 72 |
| complete / explicit / — / finished | 40 |
| complete / residual / reducible / suspended (P16b stage 2) | 8 |
| complete / residual / inconsistency undetected / suspended (P16d2 stage 2) | 8 |
| complete / explicit / — / suspended (P16d stage 3: none reported as none, y chain still held) | 8 |
| none reported / error (x1sim stage 1 at n = 10000) | 7 |
| not reached (x1sim later stages at n = 10000) | 10 |

- **Harness faults.** 9 entries carry `harness_fault: true`.
- **Correctness of reached stages.** Every reached stage that did not err matches the valid
  outcomes exactly, by script.
- **Contradictions.** P16d's contradiction is detected at stage 3, in one examination. P16d2's
  is not detected.
- **P16c.** The uninvolved chain is examined 0 times at each stage.
- **Repeated work.** Each succ relation is examined at most twice: on arrival, and once after a
  place gets a value. No relation is examined again without new information.
