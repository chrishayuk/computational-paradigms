# ALGOL 60, batch 1D, P16 — independent classifier B

I did not write these programs and did not consult another classifier's work. I used the frozen token TSVs, not a new tokenization. No ALGOL program, interpreter, harness, or syntax checker was executed. All writes were in this output directory. No web source was consulted.

`algol-60.json` is the classification. `classify.py` reproduces it and checks token coverage, log accounting, reported relations, every individual binding, operation counters, and measurement-mode agreement. `validation.json` contains the resulting counts. The checker reads records and tokens only; its assertions do not run the classified programs.

## Scope and accounting

The text manifest has ten first paths: five Report texts and five X1 texts. Each X1 source is byte-identical to its x1sim counterpart. Their constructs have the same classes in both configurations, so there are no separate x1sim token entries. Configuration-specific expressibility and outcomes are still reported separately. The frozen Report and X1 token sequences differ in dialect spelling and input/output; the checker transfers classes only across equal frozen subsequences and individually checks the classes of the changed input/output hunks. It does not tokenize source.

There are 147 records: 63 report, 63 x1, and 21 x1sim. All match jobs in the three permitted `1D-*-P16.tsv` logs. There are 63 behaviour runs, with 153 stage entries. The 84 cost/storage runs supply 204 stage comparisons. There are no P16 `raw-rerun-m2` records. All records are primary programs, with no additional named program variant in these logs. P13's outside-protocol statuses do not apply to these P16 records. P08 is absent, hence `late_definition` is empty.

## Token decisions and their difficult boundaries

**Problem-specific holding is R, not S.** The programs hold only P16's explicitly coded successor, equality, and (P16b) five-place-sum relations. They maintain known/value arrays, relation records, occurrence lists, and a queue of newly known unknowns. There is no evaluator supplied as an argument, open relation vocabulary, general unifier, general search, or independently usable scheduling interface. I apply rule 19's specific allowance for the problem's own relations. The queue and occurrence indexing decide when to revisit those relations, but are part of this problem-specific holding reformulation under rule 19. I do not count the same machinery again as C or S. This boundary is somewhat ambiguous: similar data-structure code could be extracted into a general propagator. I judge the mechanism actually written, including its fixed evaluator, rather than that hypothetical extraction.

The `occur`, `give`, `decide`, `propagate`, and `pose` definitions are R, except nested observation counters. They do not themselves express a new mathematical solution algorithm: they preserve and revisit P16's conditions. Within `examine`, rule 19's evaluator exception applies in every direction. In Report P16a, for example, the fully known successor check is P at 428–444, the two successor computations at 464–475 and 495–506, and the equality check/computation at 535–548 and 551–559. The tests of `kn`, relation-record lookups, relation-kind dispatch, and decisions to keep/remove work are R. The computational `give(...)` calls are P at these sites; the separately defined storage-and-queue helper is R. This avoids classing an arithmetic evaluator as holding merely because a run happens not to enter one direction.

In P16b the sum arithmetic and aggregation over the five stated operands are P under rules 7 and 19. Finding/counting unknown operands and remembering the missing place are R. The actual sum check and inverse computation are P. Computing this problem's fixed sum by a loop is not an extra search or a direction-specific R function.

**Harness adapters are H even when long.** `num`, `uname`, `place`, `values`, `relations`, and `binds` only render state already held. Decimal conversion, traversal, line breaking, and tests selecting which held values/relations to display remain H under rule 13. The final test of the inconsistency flag chooses how to render an already computed result; it does not derive another answer. I also apply harness README 2.7 to message decoding/dispatch, message loops, and observation-only counters. Stage-constant reads are P. The loops constructing the problem's prescribed relation collections, including its specified arrival orders, are P under rule 7, rather than optional C scheduling.

Declarations are split by role. The Boolean failed-relation flag and problem size/indices are P; the holding structures are R; message-only words and pure counters are H. P16d2's unused `kval` declaration is part of its copied holding template (R), since that subproblem has no constant value fact to read. `nheld` and `nknown` are used for reporting, not deciding relation truth, so their declarations/updates are H. `nr` is an essential store index and remains R. The `ex` declarator is H, while bounds shared with the other relation arrays remain R. In a chained initialization the counter declarators and assignment links are H, but the final zero is shared with essential store initializations and is R. This shared-literal attribution is a small genuine ambiguity that cannot be represented by overlapping token spans.

Rule 10 separates nested constructs. Rule 20 assigns a semicolon between statements to the following construct and a comma in mixed declarations to the following declarator. Thus an otherwise P arithmetic span can begin with its separating semicolon; its own following semicolon can belong to R `decide`. Structural delimiters follow the enclosing construct's role.

There are no optional reset-for-reuse constructs under rule 16; the store initialization establishes the initial unknown state. There are no C tokens after applying the specific holding rule and the fixed H contract. This does not mean that execution has no order: the occurrence-list and queue order is represented by the R machinery.

## Equivalence, representation, and simplification

The checker validates the entire normalized answer grammar, all displayed successor edges in arrival order, the extra sum/equality where present, every printed and observed binding, the held counts, and all cumulative operation counters. This is an exact check at every recorded size, including measurement runs, not sampling of integer assignments. The following hand arguments establish equivalence over the problem's full integer domain.

For an unanchored chain, induction on `b=a+1` gives `x_i=x_1+i-1`, and any integer first element satisfies every edge by that formula. The two-chain conjunction is the independent product of these families. The unchanged chains are therefore complete residuals, identical to the posed information. I call them **reduced**: replacing successive edges by offsets from the first unknown still requires one primitive arithmetic relation per dependent unknown, with the same two unknown occurrences. Arithmetic expressions containing an unknown remain relations under the specification's restricted solved-form vocabulary; I do not silently treat them as solved-form terms. If symbolic arithmetic terms were allowed as solved-form bindings, this judgement would change. The specification's primitive decomposition and solved-form definition decide the present reading.

P16a's midpoint fact uniquely gives `x_i=i-ceil(n/2)`. P16b's four contributions form one chain over `n+1` unknowns; total is free at stage 1. At stage 2, summing its five boundary values gives `total=5*x_1+10m`. The displayed residual is complete and identical to the posed information, but **reducible**. In fact, using the chain, `total=5*x_(2m+1)` replaces the four primitive additions by one multiplication. At stage 3 the unique explicit result is `x_i=i-1`, `total=10m`.

P16c stage 2 reports all x values and only the y successor residual, so it is complete/residual/reduced, no longer identical to the posed information. Its final stage is the unique explicit solution `x_i=i-1`, `y_i=i+4`. The cumulative counters, differenced by the checker, show zero y examinations at stage 2 and zero x examinations at stage 3, within the stage computation. Re-creation of earlier messages by the Report/x1 harness is separately disclosed in those records; these locality observations do not claim that such re-creation cost vanishes.

P16d stage 3 explicitly reports no solution: its new `x_n=0` contradicts the held `x_n=n-1`. I use **complete/explicit** for the empty outcome set. The program retains the x values and all `n-1` waiting y relations without changing them. Those stale bindings are observations of retained state, not an alternative solution of the failed conjunction. I keep **suspended** on the execution axis because the y relations remain held as work in the program's own mechanism and are reported by its suspension tag. There are no new successor examinations at the contradiction stage, only the new equality examination. This separates the correct empty result from unfinished retained state. The raw cost stage includes reporting work, so its full stage tick count is not labelled a precise detection latency.

P16d2's final stage is **complete/residual/inconsistency undetected**, identical to the posed information. Its x chain implies `x_n=x_1+n-1`; the additional equality implies `n-1=0`, impossible for 100, 1000, or 10000. The held conjunction therefore denotes exactly the empty valid outcome set despite no failure being detected. The independent y chain remains held and does not rescue the conjunction. This is the P07f distinction between equivalence and simplification, applied to the scaled chain.

Residual sizes count primitive relations left to decide and occurrences of unknowns, with known value bindings separately recorded. Each successor contributes one relation/two unknown occurrences. The five-operand sum contributes four additions/twelve occurrences, including the introduced intermediate unknowns; equality to a constant contributes one/one, and equality between two unknowns one/two. Input sizes describe all stage information through that stage before reduction. Explicit answers and stages with no report have null residual sizes. I do not mistake the program's single held sum record for one primitive relation.

## Errors, unavailable observations, and mode comparisons

At n=10000 all seven x1sim instances stop with `Error: Index 0 is beyond limits for array [...]` before any answer or observe block. I classify the first attempted stage as error/none reported. The diagnostic has no program counter: it cannot establish whether the failing instruction was in setup or processing that first stage. I do not infer a memory limit, overflow cause, or a mathematical failure from it. Later stages are not reached: stage 2 explicitly stops while replaying stage 1; in P16b/c/d the purported incremental stage 3 addresses an already failed process. Those stages have `reached: false`, `execution_state: ["not reached"]`, and the original stopping error, rather than a new semantic failure. This is amendment 3.2.

The P16b/c/d n=10000 files are named `INVALID`; all nine entries from them have `harness_fault: true`, even though the raw `harness_faults` arrays are empty. The log records the invalid after-error posing. The other x1sim n=10000 records are validly shaped records of an error and a failed replay. I do not promote their missing answers, bindings, alternative counts, suspension counts, or measurements to zero.

For completed stages, the literal raw counters and source-based observations are distinguished. No alternative-holding structure exists in these programs. A completed observe block reporting no held relation supports a zero held-work observation even when no `[suspended ...]` tag was emitted and the raw count is null. At error, no such observation is available. Store peaks, step counts, and other null measurements remain unavailable. x1sim has behaviour only and no enforced step budget or store measurement.

All 204 measurement-stage comparisons match behaviour exactly on answer text, observe state, execution states, alternatives, suspended state, and operation counts. `mode_differences` is consequently empty. Measurements are not substituted for the behaviour results.

## Expressibility and supporting mechanisms

All five subproblems are **expressible with reformulation** in all three configurations: the R holding representation preserves their integer conditions, including the undetected empty conjunction, and P16b expressly permits its one-conjunction fallback. An operational array-index failure at a particular size is not itself proof of inexpressibility.

For each of `report/P16a.alg`, `report/P16b.alg`, `report/P16c.alg`, `report/P16d.alg`, `report/P16d2.alg`, and the corresponding five `.a60` files in each of x1 and x1sim: **no S mechanism is used; S=0**. Phase 4 lists no S mechanism for any of these configurations. The supplied holding code is R by rule 19, as discussed above; there is no unlisted S mechanism. Accordingly `s_mechanisms` is empty rather than populated with fictitious zero-sized mechanisms. Report's IFIP input/output procedures are the external procedures listed in the systems file; the X1 texts use `read`, `PRINTTEXT`, and `NLCR`. These fixed input/output calls/adapters are counted by their H or stage-information P role.

## Reading-boundary incident

No prohibited file contents were read. My initial `rg --files` inventory was too broad and returned names outside the allowed list. I stopped that inventory and used only explicitly allowed paths afterward. The following out-of-scope paths were encountered as names only, never opened:

- `reviews/README.md`
- `systems/absys/README.md`, `systems/swi-prolog/README.md`, `systems/python/README.md`
- `sources/README.md`, `sandbox/README.md`
- `calibration/README.md`, `calibration/held-out/README.md`
- `calibration/programs/README.md`, `calibration/held-out/programs/README.md`
- `variants/README.md`, `transcripts/README.md`
- `harnesses/absys/README.md`, `harnesses/python/README.md`
- `harnesses/swi-prolog/README.md`, `harnesses/swi-prolog/qualification/README.md`
- `programs/absys/README.md`, `programs/python/README.md`
- `programs/swi-prolog/README.md`, `programs/algol-60/README.md`
- `results/README.md`

The permitted top-level files themselves contain references to excluded paths; none of those references was followed. No other classifier's classes, author's notes/audits, private folders, system installation sources, or external skills were read. The only files read outside the permitted input repository were this task's own scripts and generated output files in the authorized output directory.

## Totals

Counts below include each distinct text once. The x1 rows also apply to x1sim, with no class differences.

| First path | P | C | R | S | H | Total |
|---|---:|---:|---:|---:|---:|---:|
| report/P16a.alg | 233 | 0 | 561 | 0 | 977 | 1771 |
| report/P16b.alg | 260 | 0 | 684 | 0 | 1111 | 2055 |
| report/P16c.alg | 187 | 0 | 561 | 0 | 1059 | 1807 |
| report/P16d.alg | 185 | 0 | 561 | 0 | 1059 | 1805 |
| report/P16d2.alg | 168 | 0 | 590 | 0 | 1051 | 1809 |
| x1/P16a.a60 | 230 | 0 | 561 | 0 | 889 | 1680 |
| x1/P16b.a60 | 257 | 0 | 684 | 0 | 1019 | 1960 |
| x1/P16c.a60 | 181 | 0 | 561 | 0 | 969 | 1711 |
| x1/P16d.a60 | 179 | 0 | 561 | 0 | 969 | 1709 |
| x1/P16d2.a60 | 168 | 0 | 590 | 0 | 961 | 1719 |
| **Distinct-text total** | **2048** | **0** | **5914** | **0** | **10064** | **18026** |

Every frozen index is covered exactly once. The 153 behaviour stages comprise 136 complete reports, seven first-stage errors with none reported, and ten later stages not reached. Representations are 88 residual and 48 explicit (40 unique solutions, eight empty sets); the remaining 17 have no representation. Residuals comprise 72 reduced, eight reducible, and eight with inconsistency undetected. Execution states are 96 suspended, 40 finished, seven error, and ten not reached. Nine entries carry the INVALID-record harness-fault flag. There are no classification differences in 204 cost/storage stage comparisons.
