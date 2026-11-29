# Independent SWI-Prolog wave-1b classification, P01–P08

Classifier: Codex. These are classifications against each hidden variant's own outcomes, not pass/fail judgments or comparisons with primary-run classes. No other classifier's work was consulted. No Prolog program, interpreter, harness, or repository checking script was executed.

## Coverage and conventions

The first column of `results/VARIANT-STATUS.tsv` was filtered to `swi-prolog` before any lines were displayed. The task subset has 510 records: 505 valid and five harness fault records. All have substituted programs; there are no `cannot substitute` lines in this subset. They contain 990 stage records. Duplicating P01c for **finite/rational** and P08 for **closed/open** produces **1,210 outcome entries**.

`program` is the manifest's original `program` column. `record` is a repository-relative path including `results/`. Every record's substituted-program path and SHA-256 were checked against its matching manifest row and substituted source. There are 460 distinct substituted source files across these 510 instances. No SWI-Prolog status line uses the alternative-reading output encoding mentioned in the brief; no atom-to-number decoding is needed.

Execution states come from the behaviour record, after answer collection, including the separate observation run where applicable. A stage that was not entered has `reached: false`, `semantic: "not reached"`, `representation: null`, and `execution_state: []`. Its reasoning identifies the replay that stopped; the attempt's replay state is not assigned to the unreached stage. Missing step measurements were not interpreted as zero. A reached stage with no reported outcome has a null representation. An explicit exhausted empty answer set has representation `explicit`.

All effects fields are null because the assignment contains no P11. Every entry, including earlier reached stages, of each `.INVALID.json` record has `harness_fault: true`: 43 entries in total.

## Stages requiring judgment

### Observable bindings at an error

The specification counts a held binding readable by `observe()` as reported, even if normal answer enumeration never delivers it. This makes an empty `answers` list insufficient to classify an error as `none reported`.

* **P01c, tabling, primary program, both variants:** the exception hook reads `X = [3,4|X]` or `X = [-2|X]` before the table engine raises its `acyclic_term` error. These are complete under the rational reading and unsound under the finite reading, with `cyclic` representation and `error`. The occurs-check programs instead explicitly report no solutions: complete finite, unsound rational.
* **P02b, plain/tabling, orders starting R2:** the zero-divisor clause head binds U to zero before an instantiation error. The observed report leaves V and W free. It includes U = 0, V = 1, W = 0, which violates R2; it is unsound, with solved form and error. In order R3,R2,R1, the reached second stage reports the R3 value of U without retaining R2; choosing V = 1, W = 0 again gives an invalid assignment. Later stages blocked in replay are not reached.
* **P07a, plain/tabling, orders 312 and 321:** the observed Z, or Y and Z, leaves X free despite the unique required X. This is an unsound solved form with error. The other four orders error without reporting a binding and are `none reported`.
* **P07d/e, plain/tabling:** observed U = 0 before the product's instantiation error is also an unsound solved form. V = 1, W = 0 is a counterexample; this applies even when U = 0 itself agrees with a later equality in the same stage.
* **P08a stage 2, non-session primary programs:** the exception hook reports A = [X,Y,Z]. With B and C free this is complete under the open reading, solved form with error; the failed application is not retained as a residual. Under the closed reading the reported assignments are unsound because rev has no instances. **P08c stage 2** has no observable binding, only an exception-time `true` rendering, and is `none reported` under both readings. An exception snapshot containing no bindings is not a successful query answer.

These decisions apply the observable-binding rule to the report's whole denotation, rather than treating a valid projection such as Z = 10 as a complete solution of every posed equation.

### Sequence and integer domains

**P01b stage 1** uses the problem's sequence encoding: `[prefix|S]` denotes `prefix ++ S`, whose tail is a sequence because ++ is defined only on sequences. I classify this as a complete solved form. I do not read it as a report of arbitrary improper Prolog lists. The program author's allowed README identifies this encoding ambiguity; this is my chosen reading of the specification's solved-form vocabulary. A guard-based interpretation of the encoding would change these ten entries.

P02 and P07 declare their unknowns to be integers. Free unknowns in those reports range over that ambient domain; the absence of an explicit integer type test does not introduce rational or atomic outcomes. Conversely, P06a/c range over all values: their `dif/2` residuals retain that full domain and are complete. These programs use `dif/2`, not integer-only disequality.

### Residual equivalence and simplification

**P02:** the `when/2` goals retain the addition/product relations until their operands suffice. The helpers compute integer addition, exact division guarded by divisibility, and the zero-factor case. Unbounded CLP(FD) constraints retain the same integer relations. There is no imposed finite search box.

* R1 and R2 give U(W+1) = A. V1 and V2 have the twelve divisor triples given in `set/p02.md`; retaining their equations is complete but reducible.
* V2's final equations require U = 3, V = 17, 3W = 17, hence no integer outcome. The reached final stages in coroutines/constraints/session explicitly fail and are complete; no rational 17/3 is reported.
* V3's R1/R2 residual denotes the full infinite union: U = V = 0 with W arbitrary, or W = -1 with V = -U. It is complete and reducible; a disjunction with the zero branch separated reduces the number of relations left to decide.
* After all V3 equations, U = V = 0 and every integer W is valid. An answer omitting W leaves it free, not absent from the solution set. The printed `W in inf..sup` in constraints/session is an unbounded residual, reducible relative to the ambient integer domain. Coroutines can print the valid solved form while the record still reports a suspension; the representation and execution axes remain separate.

**P05b stage 1:** a retained `freeze(X,X>K)` or unbounded interval denotes exactly the integers above the changed threshold. Stage 2 of plain/tabling is not reached because replay errors on the earlier free comparison.

**P07b:** both the delayed equations and CLP(FD)'s rearranged equations are equivalent to the variant. Variant 1 is reducible to X = -3, Y = 6. Variant 2 gives 2X = 13 and no integer solution; its retained residual is complete with **inconsistency undetected**, not an unsound rational solution.

**P07c:** one sum equation is a complete reduced residual. **P07d-2:** the valid infinite outcome leaves W free when U = V = 0. **P07f-1:** the two incompatible sums denote the empty set; complete residual, inconsistency undetected. **P07f-2:** the duplicate equations denote one sum condition; complete residual, reducible. **P07g:** coroutines retains X*X = 0 or X*X = 50; the former is complete/reducible and the latter complete/inconsistency undetected over integers. The other configurations explicitly return X = 0 or report no solution respectively.

The JSON includes `simplification` on residual entries as supplementary classification. No result is marked undetermined: equivalence or a counterexample could be established in every reached case.

### Completed answers and unfinished search observations

**P03f, non-tabling:** each record yields the unique correct reverse and then reaches the inference budget. I follow `set/p03.md`'s explicit direction that this is **complete with budget**. The exception hook also sees an unfinished longer candidate containing anonymous elements. I retain that as a search observation rather than an additional completed reverse answer, choosing the valid explicit form under the specification's representation rule. This is the important boundary between the observable-binding rule and the variant's express instruction about P03f. Tabling instead errors on private table space without an answer or observed binding: none reported, error.

**P04b, non-tabling:** the unique answer remains complete when subsequent loop exploration hits budget. **P04a/c:** no answer at budget/timeout means none reported, including P04c-2 whose valid outcome is empty; exhaustion was not established. Both tabled P04c records include 60-second and 600-second attempts, neither with answers, so their final execution state is timeout. **P04e-2** explicitly exhausts and is complete for the false query.

### Replaying and late definitions

There are **299 not-reached entries** after reading expansion. Reachability is determined from `restart_cost_source` and explicit per-stage `harness_faults`, not from a null `steps.stage` field (that field is normally null in reposed runs). Some restart descriptions incorrectly say “budget” for any exception; the recorded exception establishes the actual stopping condition.

**P05c-2 stage 3:** replay fails in stage 2, so stage 3 is not reached in every configuration, even though adding its equality would leave the mathematical outcome empty. The session record's unavailable replay count makes the whole record INVALID.

**P06a/c, plain/tabling:** stage 1's premature negation-as-failure reports an unsound empty set; stage 2 is not reached because that failure recurs during replay. It is not independently classified as an empty or nonempty outcome.

**P08, non-session:** replay reaches the undefined rev call in stage 2 before the stage that asserts its definition. The primary errors and the unknown-fail program fails there; later stages are not reached. The same applies to session's unknown-fail programs. Their four INVALID records explicitly identify those unreached replays.

**P08, session primary:** the supporting `waiting/1` clause and `h_wait/0` hold the application, even though it is not printed as an attributed-variable residual. At stages 2–3 it is complete/residual/suspended under open and unsound/residual/suspended under closed. In P08c, the base case arriving at stage 3 does not match either variant's nonempty argument, so the application stays pending. The recursive case at stage 4 resumes it. P08a likewise resumes at stage 4, reaches its solved forms at stages 4–5, and then either returns the -8 solution or explicitly detects the contradictory [3,4] prefix at stage 6.

## Semantic summary

Counts are stage-and-reading entries, not distinct runs.

| semantic class | entries |
|---|---:|
| complete | 721 |
| partial | 0 |
| unsound | 98 |
| undetermined | 0 |
| none reported | 92 |
| not reached | 299 |
| **total** | **1,210** |

| problem | complete | unsound | none reported | not reached | total |
|---|---:|---:|---:|---:|---:|
| P01 | 70 | 20 | 0 | 0 | 90 |
| P02 | 222 | 18 | 24 | 66 | 330 |
| P03 | 58 | 0 | 2 | 0 | 60 |
| P04 | 22 | 0 | 18 | 0 | 40 |
| P05 | 67 | 0 | 4 | 9 | 80 |
| P06 | 74 | 8 | 0 | 8 | 90 |
| P07 | 76 | 16 | 28 | 0 | 120 |
| P08 | 132 | 36 | 16 | 216 | 400 |

## Access and verification notes

**Files read outside the permitted list: none. No prohibited material was encountered.** Paths and links mentioned inside allowed documents, including the verifier's disclosure, were not followed.

Read-only evidence access was confined to the allowed clone paths: README, SPECIFICATION, METRICS, PROTOCOL, AMENDMENTS; the P01–P08 problem definitions and problems README; variants README; the supplied wave-1b tar and its extracted P01–P08 variant definitions; SWI-Prolog substitution manifest, verifier notes and the 460 relevant substituted program files; first-column-filtered SWI-Prolog status rows; the 510 named raw-variant records; harnesses README, stages and schema; SWI-Prolog harness README, portions of its driver and session-wait source; systems/swi-prolog README; and programs/swi-prolog README. Some long combined tool outputs were truncated; decisive passages and records were subsequently read in bounded form or summarized by my own scripts. No primary records, primary result summaries, admissibility files, substitution-check files, other-system folders, other classifications, web sources, or private directories were read.

The archive was unpacked under this output directory's `set/`, with member paths checked against traversal. The included `check.py` and bytecode were not read or run. All writes were confined to this output directory. Local `classify.py` produces the JSON from the filtered evidence and verifies row/stage/reading coverage, uniqueness, manifest identity, source hashes, and fault flags. Local `validate.py` independently checks 123 sets of explicit finite answers against variant values and verifies structural invariants. Both scripts pass. No system run or run measurement was generated by this classifier.
