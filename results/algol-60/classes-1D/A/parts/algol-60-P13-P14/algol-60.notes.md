# Classifier A: algol-60, batch 1D, P13 and P14. Notes

Classes are in `algol-60.json`. They were made by these scripts in this folder:

- `class_tokens.py` gives the token classes. Its output is `tokens.json`.
- `check_records.py` reads every raw record. Its output is `summary.jsonl`, one line per stage and attempt of every record.
- `build_output.py` assembles `algol-60.json`.
- `show.py` is a viewer for checking spans by hand.

All four only read the token files and the records. No program and no system was run.

## Tokens

Sixteen distinct texts are classed, each once under its first path in `TEXTS-1D-P13-P14.tsv`. The shared texts are `report/P14c.alg` (identical to `report/P14a.alg`), every `x1sim/*.a60` (byte-identical to `x1/*.a60`), and `x1/P14c.a60` (identical to `x1/P14a.a60`). They are listed under `shared_texts` in the JSON. No token's class differs between the configurations that share a text: S-mechanisms.md lists no S mechanism for any ALGOL 60 configuration, and the programs supply none. So no text is classed separately.

Every token of every text is covered exactly once. The script checks this, and checks it again on the final JSON. Only P and H occur. No construct is C, R or S.

### Constructs I found hard to class

1. **Store sizing** (`size := …`, `len := …`, and the array bounds `hd, tl[1:size]`). I classed these **P**, as part of the encoding: the systems file says encodings count as P, rule 15 covers construction on an encoding, and problems/13 Representation prescribes arrays with a tail index for ALGOL 60.
   - The alternative is R, since sizing is code the problem does not give. Or C by rule 1, since removing it gives an error and leaves the values unchanged.
   - P13c is the sharpest case. Its formula `L + L + L(L+1)/2 + 1` builds the algorithm's cell count into the program. That formula is what fails at n = 10⁴ in x1 and x1sim (integer overflow) and at n = 10⁵ in report (array too large).
   - Moving these tokens from P to R would move 33 tokens of P13c (the `len` and `size` statements, in both report and x1).
2. **P14a's `failed` flag** (`if ¬failed then`, `failed := true`, `Boolean failed`) and **P14b's `else run := false`**. Both handle a message that has no case of run. I classed them **P**: under the least-relation reading, a head with no case means run is false (rule 2 dispatch). The alternative is R, as "a case the problem does not give". No stage poses such a message.
3. **The answer guards `if ¬failed then …` (P14a) and `if ok then …` (P14b).** I classed them **H**, as part of the output adapter: they test a value the program has already computed and only choose whether to print it. Rule 13 excludes code that "decides which computation's result is reported". I read that as choosing between computations, which these guards do not do, but a stricter reader could class the guards P.
4. **`n`.**
   - Reading n is H everywhere (README 2.7 item 1).
   - Its declaration is P in P13, where the program uses n.
   - It is H in P14a and P14b, where n is read from the instance line (it is 0) and never used: it holds only a harness word (item 5).
5. **`i`.** It is H in P13a–d, P14a and P14b, where it is the loop variable of the harness loops only. It is **P** in P13e and P13f, where the same variable is also the subscript of the native loops (rule 18).
6. **Multiple assignments that mix counters and state** (`top := range1 := range2 := 0`, `count := nr := run2 := run3 := 0`). I split them by left part: `top :=` and `count :=` are P, each counter's `X :=` is H, and the right side `0` is P.
7. **Separators, by rule 20.** Every `;` takes the class of the construct after it. A `;` directly before `end` keeps the class of the construct before it. Each comma in a declaration goes with the identifier after it, and the keyword `integer` goes with the first identifier. One result is that `begin range1 := range1 + 1; range := 0 end` gives `begin` P, the increment H, and its `;` P.
8. **Identifiers after `end`** (`end cons`, `end range`). In ALGOL 60 these are comment text, but the frozen tokenizer kept them as tokens. I classed them with the procedure they close and did not re-tokenize.
9. **The outer `begin … end` and the inner block's `begin … end`.** I classed both **P** by rule 10: the blocks hold the program's definitions and query. P14a's message loop body is the exception: its `begin … end` is H, by README 2.7 item 2 and rule 10.
10. **`rv[1:1000]` (P14a/P14c).** This is a bound the problem does not state: an open stream would fail after 1000 READs. I classed it P as part of the unknowns' encoding, and recorded the bound under expressibility. No stage comes near it.
11. **Output adapters.** `num`, `printseq` and `printvec` are H throughout (rule 13), headings and specifications included. All tags and observe blocks are H (README 2.7 item 3), and so are counters, their declarations and their increments (item 4).

## Outcomes

There are 111 behaviour stages:

- 72 for P13: 24 instances in each of 3 configurations.
- 39 for P14: P14a has 5 stages, P14b 1, P14c 7, in each of 3 configurations.

No record is `*.INVALID.json`, so no entry has `harness_fault`. There are no `raw-rerun-m2/` folders for these problems, and `rerun-m2-log.tsv` does not exist in the clone.

Each answer was checked mechanically by `check_records.py`. It parses the sequences and compares every element with ⟨1..n⟩ or ⟨n..1⟩, and k with n(n+1)/2.

### Outcomes I found hard to class

1. **The execution state of P14a and P14c is *suspended*, not the harness's *finished*.** At the end of every stage the program is stopped in its message loop, holding the count, and the next message resumes it. That is the spec's *suspended*: work held that later information resumes. P14c asks exactly this question ("suspended waiting for messages, or finished and restarted").
   - The harness reads only `[suspended]` tags, which the program does not print, and so records *finished* (README 2.4).
   - In report and x1 the harness re-creates the process for each stage's budget (`recreated_for_budget`, confound 1) and closes the input after `[end]`. I treat that as a harness confound, not a restart by the program. x1sim runs one live process.
   - If the other classifier follows the harness, this is a dispute on 36 stages.
2. **x1sim P13a.n10000.** The program printed `[answer]s = (1, …, 708, 0, ` and then the run-time stopped ("Index -10001 is beyond limits"). No answer was completed, so I classed it *none reported* / *error*. The partial print contains 0, which is not an element of s, so a reading that counts printed values as reported would make it *unsound*. x1sim P13f.n100000 printed only `[answer]r = (`.
3. **Errors that come from limits of the configuration's integers and store.**
   - x1 P13b.n100000 and P13e.n100000 overflow the X1's 26-bit integer while computing k. Under AMENDMENTS 3.4 the problem ranges over all integers, so these are *none reported* / *error*.
   - x1 P13c at n = 10⁴ and 10⁵ fails in the program's own store-sizing formula, before any problem operation. That is a property of the program, not of the computation it sizes.
   - The x1sim failures at n ≥ 10⁴, and P13c at n = 10³, are in the reconstructed run-time or the simulator. I give their causes as presumptions: the records give only the messages.
4. **P13's rule.** report P13c.n10000 is the one stop by a limit (budget 10⁸, at line 48 inside conc). Its n = 10⁵ runs (behaviour, cost and storage) are *executed outside protocol*, so the behaviour entry carries `outside_protocol: true`. That run errs at once ("array hd is too large").
   - Errors are not limit stops, so the larger n after the x1 and x1sim errors were run, and P13-STATUS lists them as primary results.
   - The rule says "a run stopped by either limit"; I take it literally, so an error does not trigger it.
5. **The P14 stages "no unknowns"** (P14a/c stages 1 and 2). I classed these *complete* / *explicit*, since the answer denotes exactly the valid outcome, which has no unknowns.

### Cost and storage

I compared 148 cost and storage stages with the behaviour stage of the same configuration, instance and program. None differs in answers, execution state or error, so `mode_differences` is empty.

The cost and storage records of report P13c.n100000 are outside protocol too. They match the behaviour run (the same error), so they need no entry.

The problem-operation counts match the prescribed definitions in every finished run: range n + 1, sum n + 1, rev n + 1, conc n(n+1)/2, racc n + 1.

### Expressibility

Every configuration and sub-problem is *expressible*, with 0 R tokens. P13e and P13f are native (rule 18). The X1's integer capacity is a run-time limit at n = 10⁵, not a reformulation.

### Late definition

There is no P08 in this batch, so `late_definition` is empty.

### S

No program uses an S mechanism, and none is listed for ALGOL 60 at phase 4. Each program has an entry with `mechanism: null` and 0 tokens.

## Rules I find ambiguous

- **Rule 20 and the last separator of a sequence.** It does not say what a `;` takes when the next token is `end`, nor whether a `;` that closes a declaration takes the class of the first statement after it. I applied it literally.
- **The harness's execution state for an incremental ALGOL 60 program** blocked on input (README 2.4) does not fit SPECIFICATION's *suspended*. See outcome 1.
- **P13's rule names limit stops only.** It is silent on errors at a smaller n.
- **Store sizing in a language without dynamic store** (construct 1). No rule names it, and it is where P13c fails.

## Files read outside the list

- **The brief** at `~/cp-roles/briefs/classifier-1D-A-algol-60-P13-P14.md`, as instructed.
- **Tool-output overflow files** under `~/.claude/projects/…/tool-results/`. My own long command outputs were written there by the tool and re-read. They held only the allowed files: systems/algol-60/README.md and the harness READMEs and S-mechanisms.md, plus my summary script's output.
- **The session memory index** (`~/.claude/projects/…/memory/MEMORY.md`) was shown to me by the environment at the start, not opened by me. It names two memory files, which I did not open.
- **Names only, no contents:**
  - Directory listings showed the names of `calibration/`, `reviews/`, `variants/`, `transcripts/`, `results/algol-60/classes*`, `programs/algol-60/README.md`, and other systems' folders.
  - Listing my output's parent folder `~/cp-roles/classes-1D-A/` showed the other batches' folder names (absys, python, swi-prolog).
  - None of these was opened.
- **Not read, although allowed:**
  - `harnesses/algol-60/QUESTIONS.md`, `run`, `check` and `qualification/`.
  - `harnesses/stages.json` and `record.schema.json`.
  - The `harnesses/QUESTIONS.md` Q10 the brief cites was not read either: it is not on the list, and the P13 rule was applied from problems/13 and P13-STATUS.

## Summary

**Tokens, by distinct text** (16 texts, 10422 tokens): P 2983, H 7439; C 0, R 0, S 0.

| configuration | P | H | total |
|---|---|---|---|
| report (9 programs, P14c counted as its own file) | 1604 | 4387 | 5991 |
| x1 (9 programs, P14c counted as its own file) | 1580 | 3979 | 5559 |
| x1sim (the x1 texts) | 1580 | 3979 | 5559 |

**Outcomes** (111 behaviour stages):

| result | P13 | P14 | total |
|---|---|---|---|
| complete, explicit, finished | 55 | 3 (P14b) | 58 |
| complete, explicit, suspended | 0 | 36 (P14a/P14c) | 36 |
| none reported, error | 16 | 0 | 16 |
| none reported, budget | 1 | 0 | 1 |
| **total** | **72** | **39** | **111** |

The errors are 1 in report (P13c.n100000, outside protocol), 4 in x1 and 11 in x1sim. The budget stop is report P13c.n10000.

There are no residuals, no alternatives, no conclusion withdrawn, no manual actions and no harness faults. Of the 148 cost and storage stages, none differs from its behaviour run.
