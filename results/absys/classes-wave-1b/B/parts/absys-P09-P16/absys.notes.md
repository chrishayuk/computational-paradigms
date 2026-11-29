# Absys wave-1b, P09–P16: classifier B notes

This is an independent outcome classification by Codex (OpenAI). It compares each recorded variant run with that variant's valid outcomes. It makes no pass/fail judgment and uses no primary-run classification or other classifier's classes.

The source clone was `.`. All writes, including unpacking the supplied tar into `set/` and writing inspection/checking scripts, were confined to `results/absys/classes-wave-1b/B/parts/absys-P09-P16`. No Absys program, system binary, harness, substitution script, or archive checking program was executed. Only read-only commands and my own data-inspection/classification scripts were run.

## Coverage and conventions

The status file was filtered on its first column for `absys` before inspecting its data rows, then restricted to P09–P16. Of 666 relevant lines, 282 name a `valid` or `harness fault` record; the other 384 are `cannot substitute` and receive no entry. All 282 selected records are behaviour runs. Every selected record was read and its program SHA-256 matched to the substituted source named by the Absys manifest.

`absys.json` has 444 entries: one per declared stage, and separately per A/B computation in P09a/b and per finite/stream reading in P09d. The `computation` extension identifies A/B; omission means `main`. The `program` field is the manifest's original program path, including a named `variants/` path where applicable. `record` is relative to the source repository, including `results/`.

`representation: null` means no outcome representation was reported, or the stage never executed. It does not classify an uncomputed answer as an unconstrained solved form. An explicit report that no derivation survives is an `explicit` representation of the empty set. A running work queue and an unbounded producer's prefix are recorded as observations in the reasoning; they are not treated as a delivered answer to an unexecuted consumer. Suspended logical conditions that the computation holds for later information are classified as residuals and checked for equivalence.

Execution states otherwise follow the final behaviour attempt. In the P09 named `or` programs, the harness reports a shared-session `budget` state for both computations; that state is retained even when the B branch has completed and its binding is observable. This scope is stated in the entries. `cap` does not imply `alternatives pending`: Absys has already computed the held derivations and has no request-for-more execution mechanism.

Every entry belonging to a `.INVALID.json` record has `harness_fault: true`: six P10d records, 18 entries in total. The missing restart-cost measurements are unavailable, not zero. The six unexecuted stage-3 entries have `reached: false`, `semantic: "not reached"`, and `execution_state: []`; the timeout that prevented execution is explained in the reasoning.

There are no selected Absys lines whose verifier status says `alternative reading: C coded 3`; no atom recoding is applied. The two P09d readings are independent of that verifier-status convention. P13 and P14 have no selected run records, and therefore no entries. The same exclusion applies to the unsubstitutable P11a/b, P15d, and P16a/b/c/d2 lines.

## Decisions requiring care

- **P09a: computation versus shared session.** In the ordinary AB program, B's reverse is still queued and no b occurs; in BA, B has already reported the correct reverse before A loops. The named `or` programs let B complete in both orders with the default and wake-back schedulers. Depth-first AB still has B queued. A's loop yields no answer. In the named alternatives I attribute x-only/loop branches to A and b-only/reverse branches to B; absence of a variable in the other branch is not an unconstrained answer for that computation. This branch attribution is necessary because the harness duplicates the shared state under both query names.
- **P09b: empty output versus no report.** For P09b-2, the ordinary program loses every derivation when A contradicts itself, then explicitly reports emptiness for B too. B independently has y = 8, so that is `unsound`, in all three configurations. The named `or` program preserves B, and absence of its failed A branch correctly denotes A's empty set. P09b-1 is consistent and reports x = 5 and y = -2.
- **P09c and P09d: no consumer result.** P09c-1's final attempts give two SIGKILL errors and one timeout; P09c-2 gives three timeouts. None reports a query state. P09c-2's mathematically empty valid set does not turn a timeout with no report into detected failure. In every P09d record `total does not occur` and sum3 is still queued, so both readings receive `none reported`. The finite reading additionally has the explicit P09d1 exception for an unfinished producer. The stream targets would be -12 and 33; neither is computed.
- **P09e: denotation versus simplification.** P09e-1 retains two copies of y + 3 = x, hence is complete/residual/reducible. P09e-2 retains y + 1 = x and y + 2 = x. Their conjunction is empty, exactly its variant's valid set, so it is complete/residual/inconsistency undetected, rather than unsound.
- **P10a–c: decoding versioned quantities.** The substituted program explicitly defines each named quantity as a history whose last supplied element is its current value. The bv/dv bindings and the history heads agree with every required value, including negative coefficients and increments. I classify those explicit current values, with the histories as their reformulated encoding. Future open tails do not create extra current values. P10b stage 1 retains the standing relation in a keyed map process; after each update the current b,d values are explicit while the process remains suspended on future tails. This applies the specification's rule to use the more explicit valid form.
- **P10d stage 3: never executed.** Both stage-3 attempts in every configuration show only two completed `.help` replies: prelude and replayed stage-1 pick. Replay then blocks inside stage-2 gt. Neither the stage-2 completion nor stage-3 pick(x3) is executed before timeout. The harness nevertheless emits a stage-3 row and sets `run.complete: true`; those mechanical fields do not override AMENDMENTS.md 3.2. Stage 2 itself executes and times out, with no end-of-stage report. Its replayed stage-1 values are not stage-2 answers. Thus stage 2 is `none reported`/`timeout`, but stage 3 is `not reached`.
- **P11: reporting cap is not commitment.** Each state contains exactly the valid provisional alternatives, and the any-one answer is x = 1. The commit sections select no derivation. I apply the problem's explicit cannot-select fallback, without inventing a commitment to the first printed answer. Every final classification log is exactly ⟨1,2,3⟩, all emitted at stage 1 before the designated commit stage (3 for c, 2 for d), with no replay duplication. Therefore all 36 entries have effects `extra`, judged on the final log. Semantic classification remains separate. Each entry also records the timing of all three effects.
- **P12: any-one versus all, and the empty variant.** All finished runs have exactly the variant's valid candidate set. For any-one, a returned valid member is complete even when a second valid member remains visible. P12b-2 explicitly reports no surviving derivation, correctly detecting the empty set because its accept sequence is longer than n. At n = 16, the default and wake-back runs reach the fixed safety limit with neither observe state nor answers; those 32 entries are `none reported`/`timeout`, including the mathematically empty variant. Procedure definitions and parameters printed earlier are not query answers.
- **P15: duplicate grants and unbounded production.** P15c-2's two derivations both give atom A and therefore denote one valid outcome. An any-one grant is semantically complete; keeping both computed derivations is recorded as a lack of selection in the reasoning, not recast as a semantic error. In P15b-2 the valid i is exactly 1, but no run binds i. The zero producer still occupies the computation; neither the stream prefix nor the fact that i can be inferred mathematically counts as a computed position. The final timeout is retained where even observation fails to finish, including the depth-first P15b-1 run that had printed a budget state before the safety limit interrupted further observation.
- **P16d: all residual relations checked.** I checked every x binding and every suspended relation at all three sizes, rather than relying on the truncated view in an inspection printout. Stage 1 has exactly 2(n−1) independent successor relations, equivalent by induction to two arbitrary integer starts. At stage 2, every x is propagated and exactly n−1 y relations remain. P16d-1 stage 3 repeats the already known endpoint and remains consistent; its full answer remains residual because y is still constrained. P16d-2 asserts x_n = 3 after propagation from x_1 = 4 gave x_n = n+3, and explicitly reports the correct empty set. The independent successor chains have no redundant primitive relations, so the retained chain residuals are reduced under the specification's size convention.

## Summary by semantic class

Counts are stage/computation/reading entries, not unique runs.

| Problem | complete | partial | unsound | undetermined | none reported | not reached | total |
|---|---:|---:|---:|---:|---:|---:|---:|
| P09 | 43 | 0 | 3 | 0 | 50 | 0 | 96 |
| P10 | 72 | 0 | 0 | 0 | 6 | 6 | 84 |
| P11 | 36 | 0 | 0 | 0 | 0 | 0 | 36 |
| P12 | 112 | 0 | 0 | 0 | 32 | 0 | 144 |
| P13 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P15 | 18 | 0 | 0 | 0 | 12 | 0 | 30 |
| P16 | 54 | 0 | 0 | 0 | 0 | 0 | 54 |
| **Total** | **335** | **0** | **3** | **0** | **100** | **6** | **444** |

Representation totals: explicit 281; residual 57; null 106. Execution totals: finished 253; suspended 75; budget 61; timeout 47; error 2; not executed (empty state array) 6. All 36 P11 entries have effects `extra`; every other entry has effects null.

The independent data checks are retained as `check_outputs.py` and `check_p09.py`. `validate_output.py` verifies exact status/manifest coverage against the declared stages, both A/B computations and both P09d readings, uniqueness, required fields, effects scope, and INVALID flags. These checks passed. The scripts inspect recorded data; they do not execute the programs or system.

## Access accounting

No file outside the permitted source categories or this output directory was read. In particular, no primary record, primary result/classification, other classifier's output, other system's status data, admissibility ruling file, substitution-check file, transcript, calibration, review, private directory, memory file, or web source was opened.

One line-scope exception: the initial inventory command used `head -n 1 results/VARIANT-STATUS.tsv` to read its column header. The brief allowed only its Absys lines. This read the header only, not another system's data; I did not continue into unfiltered data. Subsequent scripts filter `line.split('\t', 1)[0] == 'absys'` before parsing or inspecting any status row. The tar's member names were listed before extraction, including check.py and its cached bytecode; neither file's contents were read or executed.

Source content consulted was the permitted top-level rules; variants/README.md; extracted p09–p16 outcome files; problems/README.md and P09, P10, P11, P12, P15, P16; the Absys substitution manifest, verifier notes and substituted program bytes; filtered Absys status rows; the 282 selected raw-variants records; harnesses/README.md, stages.json, record.schema.json, absys/README.md and the relevant absys_harness.py behaviour/observation/replay code; and systems/absys/README.md. No linked external or prohibited file was followed. The clone was not modified.
