# Classifier 1D-A, absys, P16: notes

Inputs: the 21 texts of `results/absys/tokens/TEXTS-1D-P16.tsv`, and the 189 raw
records of `results/absys/{absys,absys-depth-first,absys-wake-back}/P16/raw/`
(63 behaviour, 63 cost and 63 storage). They match the 189 lines of
`results/absys/logs/1D-*-P16.tsv`, every one `exit 0`. There is no `*.INVALID.json`,
no `raw-rerun-m2/` for P16, and no P16 line in `batch-log.tsv`, `rerun-m2-log.tsv` or
`results/P13-STATUS.tsv`. No stage hit the budget or the safety limit, so P13's rule
removes no n and no entry has `outside_protocol`.

Scripts, all here, read only the records and token files:
`check_tokens.py` (checks each text against the problem file and writes `spans.json`),
`check_outcomes.py` (parses each stage's printed state, solves bindings and held
relations as an affine system over Z, compares with the valid outcomes, and writes
`outcomes-raw.json`), `verify_posed.py` (held relations against the posed ones),
`verify_extra.py` (mode agreement, steps and store, `steps.json`), and `build.py`
(writes `absys.json` and checks that every token is covered exactly once).

## Tokens

The three configurations use byte-identical programs and token files, and no S
mechanism is present in any of them. So each text is classed once, under `absys/`.

Every token is **P**. `check_tokens.py` confirms that each text has exactly these parts:

- the constants block (`xjk = 0`, `bk = 0`, `ck2 = 0`, `ck3 = 5`, `dk2 = 0`, `dk3 = 0`);
- the definition `succ'=lambda a, b begin b = a + 1 end`;
- the stage-1 relations, exactly those P16 states, in the instance's arrival order:
  - P16a: ascending, descending or interleaved, with j = ⌈n/2⌉;
  - P16b: four SPAWN blocks, i = (c−1)m+1 … cm;
  - P16c, P16d, P16d2: the x chain, then the y chain;
- each later stage's single equation. P16b's stage 2 is the compound sum over x1, x_{m+1}, …, x_{4m+1}.

Nothing is left out or moved, and no argument or case is added. None of the texts has a
PARAMETERS line.

Hard or debatable points:

1. **`begin … end` around a stage's relations.** It makes the conjunction into one
   assertion, so the repl elaborates it as a unit rather than relation by relation.
   That could be read as control (C): it decides how the relations are taken up.
   I classed it as P, as the conjunction connective (METRICS "the connectives that
   express them (conjunction …)", with rule 10 for the tokens that introduce and close
   it). Removing it changes no solution set, but writing the relations as separate
   assertions is not a no-op either. I see this as the main token-level risk of
   disagreement: 2 tokens per block, 2 to 8 per text.
2. **The constants block.** The harness never gives it to the system as a block, but
   it substitutes each value into its stage. Without the entry, the stage's equation
   would reach the system with a fresh unknown, which changes the meaning. So it is P
   by rule 1, as the stage's information. It is not H: README 3.12 says the constants
   block is classed by the METRICS rules.
3. **`succ` as `b = a + 1`.** Absys arithmetic is a relation usable in every direction
   (systems file, The core), so no direction is chosen (rule 8). It is P.
4. **Spans are at construct level.** Each constants entry, the definition, each
   `begin…end` conjunction (one per SPAWN in P16b) and each later equation is one span,
   whose inner applications are all P. A finer split, one span per `succ(…)`
   application, would give the same classes token for token.

**Totals:** 21 texts, 666,357 tokens: **P 666,357**, C 0, R 0, S 0, H 0.

## Outcomes

There are 153 behaviour stage entries (51 per configuration), and every one is
*complete*. All three configurations print the same states and take the same steps.
For every residual stage, `check_outcomes.py` shows that the affine solution set of
the bindings and held relations equals the valid outcomes, unknown by unknown.
`verify_posed.py` shows that the held relations are exactly the posed ones, with succ
unfolded to `x_i + 1 = x_{i+1}`.

| sub-problem | stage | semantic / representation / simplification | execution state |
|---|---|---|---|
| P16a | 1 | complete / residual / reduced (identical to posed) | suspended |
| P16a | 2 | complete / explicit | finished |
| P16b | 1 | complete / residual / reduced (identical) | suspended |
| P16b | 2 | complete / residual / **reducible** (identical) | suspended |
| P16b | 3 | complete / explicit | finished |
| P16c | 1 | complete / residual / reduced (identical) | suspended |
| P16c | 2 | complete / residual / reduced (not identical; the y part as posed) | suspended |
| P16c | 3 | complete / explicit | finished |
| P16d | 1, 2 | as P16c | suspended |
| P16d | 3 | complete: no derivation survives, detected 1 step after x_n = 0 arrives | finished |
| P16d2 | 1 | complete / residual / reduced (identical) | suspended |
| P16d2 | 2 | complete / residual / **inconsistency undetected** | suspended |

Hard or debatable points:

- **"Identical to the posed information" for an unfolded succ.** The system holds
  `x_i + 1 = x_{i+1}`, which is succ's body applied and nothing more. I set the flag
  to true. A stricter reading, that the posed information is `succ(x_i, x_{i+1})`,
  would set it to false everywhere.
- **P16b stage 2: reducible.** The sum is held as four primitive additions with three
  fresh unknowns. total = 5·x1 + 10m needs two (x1·5 = t, t + 10m = total). Under
  SPECIFICATION's "fewer relations left to decide", that makes it reducible. The other
  residual stages are *reduced*: a chain with one free unknown needs k−1
  two-occurrence relations, and a solved form cannot state an offset.
- **P16d stage 3: representation.** An empty set reported as empty ("No derivation
  survives: the assertions are unsatisfiable.") is recorded as *explicit* (no
  solutions to give), with simplification null. Others may write null.
- **P16d2.** x_n = x_1 is held as a suspended equation identifying x1 with x100, beside
  2(n−1) waiting arithmetic relations. Following P07f, this is complete / residual /
  inconsistency undetected / suspended. The y chain stays held, unchanged.
- **P16b's contributors.** The harness accepts them one after another into the one
  computation (QUESTIONS A5), which the problem allows as the fallback, and that is
  recorded. Stage 1 is classed on the joint state after C4. The per-spawn states (all
  *suspended*, with 25/50/75/100 held at n = 100) are in observations.
- **`? total` at P16b stage 2 reads `total = total`,** while the state prints
  `total uninstantiated`. I took it as a readout artefact of an unknown that only
  suspended relations constrain, not a binding.
- **P16c localisation.** Each of stages 2 and 3 takes 2n steps, the same as P16a's
  whole-chain propagation, and the other chain is printed unchanged. That suggests
  neither stage examines the other chain. This is inferred from steps only: repeated
  work is not measured (no trace) under the 10⁸ budget.
- **Store against printer.** The storage record's `susp_relations` stays at the
  stage-1 figure after values arrive (for example, 1998 against 999 printed). Harness
  README 4 explains why. I report both and judge on the printed state.
- **Unavailable measurements.** Problem operations are null in every record and are
  reported as unavailable (AMENDMENTS 3.1).

**Cost and storage runs.** All 306 of their stage entries were classified the same way
as the behaviour runs. Every one agrees with the behaviour run of the same
configuration, instance and program, so `mode_differences` is empty. The only
differences between configurations are in sampled `pending` peaks (wake-back), which
are not classifications.

## Expressibility, late definition, S

- **Expressibility:** *expressible* for every configuration and sub-problem: P16a in
  each of its three orders, P16b, P16c, P16d and P16d2. There are no R tokens.
- **Late definition:** there is no P08 in this batch, so that list is empty.
- **S mechanisms:** none in any program or configuration, consistent with
  `harnesses/absys/S-mechanisms.md` (0 tokens). That list is empty.

## Rules I find ambiguous

- Whether a grouping construct that makes several relations into one assertion
  (`begin…end`) is a P connective or C, when it changes elaboration granularity but no
  solution set.
- Whether "identical to the posed information" compares against the relations as
  written (applications of a defined relation) or as unfolded.
- How to record the representation of a correctly reported empty set.

## Files read outside the brief's list

- The brief itself, `~/cp-roles/briefs/classifier-1D-A-absys-P16.md`.
- The session showed me a user memory index (`~/.claude/projects/.../memory/MEMORY.md`,
  two one-line entries, [redacted by tools/redact-transcripts.py: what the entries are about]) without my asking. I
  did not open it or anything else under `~/.claude`.
- One tool output, `harnesses/absys/README.md` (an allowed file), was too long to
  display. The tool saved it under `~/.claude/projects/.../tool-results/`, and I read
  it from there. Its content is the allowed file and nothing else.
- Directory listings named, without my reading them, `programs/absys/README.md`,
  `results/absys/classes*`, `results/absys/RERUN-M2.md` and other systems' folders.

## Summary

- **Tokens:** 21 texts, 666,357 tokens, all P (C 0, R 0, S 0, H 0).
- **Outcomes:** 153 behaviour stage entries across the 3 configurations, all
  *complete*:
  - 99 residual, *suspended*: 81 reduced, 9 reducible (P16b stage 2), 9 inconsistency
    undetected (P16d2 stage 2);
  - 45 explicit, *finished*: 27 at P16a stage 2, 18 at P16b and P16c stage 3;
  - 9 empty set reported, *finished* (P16d stage 3).
- **Modes:** no cost or storage stage differs from behaviour.
- **Faults:** no harness faults and no runs outside protocol.
