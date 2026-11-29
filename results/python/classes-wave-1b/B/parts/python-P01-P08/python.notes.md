# Python wave-1b P01–P08: independent classifier notes

Classifier: Codex, acting as classifier B in this assignment. I did not write any study program or variant, consult another classifier, or compare these classes with the original-constant classes. The source clone is the one identified in the brief, `.`; it was not modified. All writes are under `results/python/classes-wave-1b/B/parts/python-P01-P08`.

The deliverable is `python.json`. It contains **594 stage/reading entries from 288 records**: 528 recorded stage slots, plus 6 additional finite/rational entries for P01c and 60 additional closed/open entries for P08. All 288 eligible status lines say `valid` and `substituted`. There are no `harness fault`, `*.INVALID.json`, `cannot substitute`, or alternative-encoding-reading lines in this assigned subset. Consequently all `harness_fault` flags are false and all `effects` fields are null (P11 is outside this assignment).

`program` is the manifest's original `program` column, not its `substituted` column. `record` is repository-relative, including `results/`. All 288 original and substituted program paths were reconciled with the manifest. `reading` is null except for `finite`/`rational` in P01c and `closed`/`open` in P08. `representation: null` means that no outcome representation was reported, or the stage was not reached. An unreached stage has an empty execution-state array; the earlier stopping error is described in its reasoning instead of assigned to the unposed stage.

## Decisions requiring care

**Operative residuals versus silence.** P01's waiting equations, P02's arithmetic relations, P05b's initial comparison, P06's initial negations and P07's unsolved conjunctions are registered structures that the program actually evaluates, not printed copies of the inputs. They count as reported residual conditions. I interpret their denotation together with the observed bindings and the problem's own domains. The lack of a printed answer does not make these `none reported`. Conversely, a generator or search stack holding branches that have not yielded an answer is not by itself a semantic residual report. P04a and P04c therefore report nothing before their recursion error or budget stop, including the inconsistent P04c-2 query; they have not reported that no solution exists.

This gives complete residuals even for contradictions the program never notices: finite P01c in core/stdlib-concurrency, P07b-2, P07f-1 and P07g-2. Their denotations are empty. The reasoning records **inconsistency undetected**, rather than confusing correctness with simplification. P07b-1 and P07g-1 are complete but reducible; P07f-2 retains two identical equations and is also reducible. The output format did not request a separate simplification field, so these distinctions are in `reasoning`.

**Zero products and integer inconsistency.** In P02-V2 the final constraints imply u = 3, v = 17 and 3w = 17; each configuration explicitly detects failure. This is a complete empty report, not a missing answer or a rational solution. In P02-V3 the final report leaves w free with u = v = 0, correctly representing all integer w. Before R3, R1/R2 retain both infinite families u = v = 0 with arbitrary w, and w = −1 with v = −u. P07d-2 likewise correctly leaves w free when u = v = 0, whereas P07e-2 correctly detects the impossible 0w = 4. These classifications use the variants' integer domain, without imposing a finite search box.

**P01c's two readings.** Core and stdlib-concurrency retain x = prefix ++ x. The equation has no finite solution by length, but exactly the prescribed periodic solution under the rational reading; a complete residual can therefore have either denotation. Extended explicitly presents the cyclic sequence. Its representation is cyclic, complete under the rational reading and unsound under the finite reading. The two-element period in P01c-1 is preserved.

**Success before an error or the budget.** P04b reports the unique valid value before recursing into loop: it remains semantically complete with execution state error (core/stdlib-concurrency) or budget (extended). P04b-2's `a` is the atom ᴀ, according to the Python string encoding; it is not a free variable. P03f extended reports the unique correct reverse before exhausting the instruction budget searching longer trial sequences. I use the explicit valid answer as the more explicit valid report, as Specification, Representation directs; the observed trailed binding of a in an unfinished later search branch is retained as a search observation rather than counted as a further successful answer. This interpretation is material because the observed trial sequence has a different length from the accepted answer. I have not silently substituted the budget's trial binding for the actual answer.

**Detected emptiness versus uninitialized storage.** Exhausted finite queries with no answers (P03c-1/P03d-2, P04e-2 and false P06e queries) denote the empty solution set. P05's initialized empty survivor list/domain likewise denotes failure. Its empty list *before* pick has supplied any values, accompanied by an uninitialized marker and a waiting comparison, does not denote failure. In the binding-based staged programs, a printed no-solution verdict and nonempty failed list govern the state; bindings left inside that failed state are not additional successful answers. P05c-2 remains inconsistent at stage 3 even though its newest equality alone names a pick fact. P06a/c stage 1 retains negation over all values, including atoms and sequences; no integer-only restriction is present.

**P08 core: posed error versus never posed.** Stage 2 is posed, registers the rev application and then raises `NameError: name 'rev' is not defined`. In P08a stages 3–6 and P08c stages 3–4, the attempt notes explicitly say the target stage was never posed because replay of stage 2 ended first. The record's run-level `complete: true` only says its stage slots were recorded; it does not prove they were reached. All these later slots are `not reached`, under both readings: 12 slots, 24 entries. The observable residual in the genuinely posed stage 2 is still classified independently of its error state.

**P08 pending applications, under each reading.** I count a registered pending application as a residual condition, together with the equations/bindings reported by the program. Under the closed reading, the not-yet-defined rev is empty, so the conjunction's denotation is empty: complete residual, inconsistency undetected. Under the open reading it is a pending application and does not reject assignments satisfying the other equations: complete residual. This applies to P08a stages 2–3 where reached and P08c stage 2. I do not classify a pending call as an explicit successful invocation of rev. Where printed bindings alone omit waiting equations, I use the complete residual form, following the rule to select the more explicit form that is valid. This reading of residual semantics is a deliberate classification decision, rather than an inference that waiting means successful execution.

P08c's stage-3 failure in stdlib-concurrency and extended is complete under closed semantics but unsound under open semantics, which still permits b to be free while later cases may arrive. At stage 4 both definitions are available and the retained failure is unsound under both readings: the application was removed from waiting and never revived. P08c stage 1 is definition-only and exposes no outcome or nonempty residual/binding; I classify it `none reported` under both readings, while recording successful execution. Its valid outcome is the vacuous no-unknowns outcome, but I do not invent a printed or observed empty-substitution answer. This is another explicit boundary decision.

**P08a's symbolic output and missing tail.** In stdlib-concurrency, stages 3–5 retain the equality/equalities not reflected in the printed tuples. Together with those waiting equalities, the observed state denotes exactly the variant's valid set; representation is residual.

Extended's stage-4 display uses the same label `h` for several fresh `Var("h")` objects. Reading `rev_2`, `conc_2`, `unify`, `deref` and the search/trail code establishes that x and y share a variable while z is independent at stage 4. Up to renaming the actual stored form is a = ⟨p,p,q⟩, b = ⟨q,p,p⟩, x = y = p, z = q. Stage 5 identifies p and q. Thus these are complete solved forms. Equating every printed `h` solely because its label is the same would incorrectly make stage 4 partial. No study code was executed to establish this; the fresh allocation and unification steps were checked from the source.

At P08a-1 stage 6, stdlib-concurrency loses c. The observed state and printed answer bind x = y = z = −8 and a = b = ⟨−8,−8,−8⟩, but neither bind c nor retain its tail equation. In `prefix`, the evaluator has already replaced the unknown c by `None`; the new equality for the tail therefore carries `None` instead of the original Unknown object, and cannot bind c. The remaining solved form admits, for example, c = ⟨⟩, whereas the variant requires c = ⟨−8,−8⟩. I classify this unsound under both readings. Extended binds c correctly. P08a-2's unequal prefix produces an explicit contradiction in both surviving configurations and is complete at stage 6.

**Execution states and cleanup.** For reached stages I retain the behaviour record's mechanically determined execution state, after checking its basis. RecursionError is error, never budget. Registered alternatives that remain after an answer give alternatives pending; a finished generator's repr does not imply pending work. Notes about SIGKILL five seconds after the harness ended the run are cleanup, not a stage safety-limit timeout. For unreached slots I do not copy the replay error onto the unexecuted target stage.

## Semantic summary

Counts are per stage **and reading**, as in `python.json`.

| semantic class | core | stdlib-concurrency | extended | total |
|---|---:|---:|---:|---:|
| complete | 166 | 182 | 182 | 530 |
| partial | 0 | 0 | 0 | 0 |
| unsound | 0 | 8 | 8 | 16 |
| undetermined | 0 | 0 | 0 | 0 |
| none reported | 8 | 8 | 8 | 24 |
| not reached | 24 | 0 | 0 | 24 |
| **total** | **198** | **198** | **198** | **594** |

| problem | complete | unsound | none reported | not reached | total |
|---|---:|---:|---:|---:|---:|
| P01 | 40 | 2 | 0 | 0 | 42 |
| P02 | 198 | 0 | 0 | 0 | 198 |
| P03 | 36 | 0 | 0 | 0 | 36 |
| P04 | 12 | 0 | 12 | 0 | 24 |
| P05 | 48 | 0 | 0 | 0 | 48 |
| P06 | 54 | 0 | 0 | 0 | 54 |
| P07 | 72 | 0 | 0 | 0 | 72 |
| P08 | 70 | 14 | 12 | 24 | 120 |

These are outcome classes against each variant. No primary-run classes or variant pass/fail judgments were used or produced.

## Verification and access record

`inspect_records.py` reads the Python-only, P01–P08 status extract, follows its exact raw-variants paths and extracts answers, observed state, execution state, stage notes and posing information. `classify.py` records my hand-derived decisions; `verify_output.py` checks the result independently for exact status/manifest/stage/reading coverage, unique keys, paths, null effects, flags and reached semantics. It also checks 240 stage answer sets directly against independently derived finite variant answers. Verification passed: 594 unique entries, all 288 eligible records covered. No benchmark program, harness, supplied variant checker, or study system was run.

Files read were within the brief's allowlist: the named top-level specifications/protocol/metrics/amendments/README; `problems/README.md` and P01–P08 problem statements; `variants/README.md`; the tar directory listing and the unpacked P01–P08 variant descriptions; the Python substitution manifest, verifier notes and selected substituted programs; `results/VARIANT-STATUS.tsv` **filtered on the first column to python before display** (the first status display included Python lines outside P01–P08, which are allowed, but only the assigned records were opened); the 288 named Python raw-variants records; `harnesses/README.md`, `harnesses/python/README.md`, `harnesses/stages.json`, `harnesses/record.schema.json`, `harnesses/python/S/search.py`, `harnesses/python/S/suspend.py`; and `systems/python/README.md`. Own scripts and intermediate extracts in this output directory were also read.

**Files read outside the allowed list: none. Accidental prohibited reads: none.** I did not open other classifiers' classes, primary records or result reports, other systems' folders/lines, admissibility or substitution-check files, transcripts, calibration, reviews, private/user configuration files, or the web. The tar was unpacked as requested, including its supplied checker and cached bytecode, but neither was read or executed. No sub-agents were used.
