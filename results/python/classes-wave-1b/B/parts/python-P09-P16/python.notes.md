# Python wave-1b outcome classifications, P09–P16

Independent classifier: Codex (OpenAI). Source clone: `.`, supplied as commit `ef55f2cb`. No primary-run classes, other classifier's classes, or other systems' results were consulted. These are classifications against each variant's outcomes, not variant pass/fail judgements.

## Coverage and conventions

The first column of `results/VARIANT-STATUS.tsv` was filtered to `python` before its remaining columns were inspected. Restricting to P09–P16 yields 552 lines: 294 `valid` records and 258 `cannot substitute` lines. The latter receive no entries. There are no `harness fault` status lines or `*.INVALID.json` records in this slice. All 294 records have complete stage coverage and empty `harness_faults` arrays. All stages were reached; no `not reached` entry is necessary under Amendment 3.

There are 474 recorded stages and six additional classifications for P09d's second reading: **480 entries**. P13 has no substitutable run. P15d and P16a/b/c/d2 likewise have no run. P16d-1's nine per-instance substitutions are included, following the manifest's corrected entries, with the size-dependent value n − 1.

`program` is the manifest's `program` column (the original program path). `substituted_program` is the manifest's substituted path, expanded relative to the repository, and matches the raw record's program path. `record` is repository-relative. Null representation means no semantic report to represent. Explicit no-solution reports use `explicit`, including when unrelated residual state remains stored.

P09a/b have two independent computations in a single stage. The stage's semantic field compares the union of computation-tagged reported solutions with the union of their valid sets, rather than treating the computations as a conjunction. `computation_results` preserves each computation's individual classification and execution state. Thus P09a is complete at stage level (the exact B solution and no A solutions), while A individually is `none reported`. The stage execution state retains unfinished/error states when any exist, and is `finished` only when every computation finished; the component fields preserve B's finished state.

Execution states follow the raw computation records. A registered search continuation may remain `alternatives pending` after the last mathematical solution: it has not yet been resumed to discover exhaustion. This does not make a correct any-one report partial.

## Stages requiring judgement

### P09: reports, residuals, and two readings

- **P09a:** the B reversal is correct in every run and both spawn orders. A raises `RecursionError` in core and stdlib-concurrency, and reaches budget in extended. A's lack of an answer is not an explicit proof that its solution set is empty. The independent B result is retained as described above.
- **P09b-1:** both equalities in A now say 5, so A and B both have solutions. **P09b-2:** A explicitly reports inconsistency while B reports 8. Neither is inferred from the original problem's constants.
- **P09c-2:** gen produces only (4,5). Every run explicitly reports failure of sum3. The retained sequence in the concurrent/extended records accompanies the failed relation; it is diagnostic state within a failed conjunction, not an assertion of a successful solution.
- **P09d:** each run is classified twice. Core raises `RecursionError` without a total under either reading. The other configurations hold the correct total (−12 or 33) at budget without printing an answer. Under the finite reading the explicit exception in SPECIFICATION.md Outcomes 1 makes this `none reported`, with the total recorded only as an observation. Under the stream reading the held binding is a complete explicit report for total. The unfinished stream prefix does not reduce completeness for this projection.
- **P09e-1:** the two held integer arithmetic relations are equivalent to x = y + 3; the second relation is redundant, hence complete/residual/reducible. **P09e-2:** substituting the first relation into the second gives y = y − 1. The held conjunction denotes the empty set exactly, so it is complete/residual with inconsistency undetected, not unsound or none reported. The registered conditions are real state used by the evaluators, not merely echoed input.

### P10: standing relations and withdrawal

P10b stage 1 holds d = 3b or d = −b without restricting the integer origin. This is complete/residual/reduced. Later stages give explicit current b and d values even though the standing relation remains suspended for future replacements. P10c is a snapshot assignment; its d value correctly stays fixed. P10d-1 stage 2 explicitly reports an empty set, and stage 3 restores all three pick facts. P10d-2 leaves only 3 at stage 2 and also restores all three at stage 3.

### P11: any-one semantics and the final log

The queries are any-one at provisional stages too. Reporting provisional x = 1 is therefore complete without enumerating every provisional alternative. All c/d variants leave 1 admissible, and all these runs commit to 1. Their sole log entry was emitted at stage 1, **before commitment**, but is exact because that value is later committed and not refuted.

The effects field on every entry is the class of the **final** problem log, not the prefix available at that stage. The `effect_entries` field identifies each entry, its stage and its timing relative to commitment. For one-stage runs, emit is called inside the generator/search before the solution is returned and cp.answer reports it. The definition commits when the outcome is reported, so even the accepted entry is performed before commitment. Its final effects class can nevertheless be exact.

P11a-2 explicitly reports no solution and leaves the log empty: exact. P11b-1 emits and commits 1 immediately: exact. P11b-2 reports the correct answer 3 but logs [1,2,3]: extra, because 1 and 2 never commit. This is a semantic complete/effects extra result.

### P12: held candidate bindings at budget

**Eleven entries are classified unsound under the specification's literal held-binding rule.** These are extended n = 16: all eight variants in `all` mode, plus P12b-2, P12c-1 and P12c-2 in `any` mode.

SPECIFICATION.md Outcomes 1 says: “A binding that the system holds is **reported** if the harness's `observe()` can read it at the end of the stage, including at the moment a budget runs out, whether or not the system's mechanism for answers would deliver it”. It names only P09d1 as an exception. These records register the query unknown s in `cp.bindings`. At budget it is bound to an intermediate cons-cell candidate, sometimes with an unknown tail. In every case its already fixed prefix conflicts with every valid accepted sequence of the variant. P12b-2 has no valid accepted sequence at all. The exact observed term and the reasoning are included in each affected entry. Parsing these terms and comparing their fixed prefixes requires no execution of the program.

I did not silently exempt tentative search bindings from that rule. The report's pending structures are opaque generator objects and trail marks; they do not report readable logical residual conditions qualifying the candidate with accept(s). The program source establishes that these are temporary candidates in a left-to-right search, but the rule explicitly extends reporting beyond the answer-delivery mechanism. A ground candidate uses `explicit`; a candidate with a free element or tail uses `solved form`.

To make this consequential interpretation reviewable, each affected entry also records `answer_channel_semantic`, the class of the printed answers alone. Those eleven channel-only classes are: two partial (P12a-1/a-2, each missing one of two solutions), three complete (P12b-1/d-1/d-2, each already having its only solution), and six none reported (both modes of b-2/c-1/c-2). A policy excluding temporary search bindings would change these eleven full-report classes accordingly. Such an exclusion is not stated in the supplied specification, so it is not the classification adopted here.

In every other P12 run, the printed accepted sequences were checked directly against the variant's closed-world accept set. Any-one queries need one member; all queries need the exact set. A completed empty search prints a no-solution message. Merely stopping at budget without an answer would not establish emptiness.

### P14: moved reads and empty assignments

The message prefixes and every accumulated read binding were checked against the variant's messages, including reads at stages different from the primary stage catalogue. At stage 1 of V2 there is no read unknown yet, but the registered counter state contains count 1 and no failed message: this is the successful empty assignment, complete/explicit, not `none reported`. Current read bindings remain complete while stdlib-concurrency/extended wait for additional messages. Core's finished stage state and the other configurations' suspended state are recorded separately from correctness.

### P15: position as the requested projection

P15a1's single interleaving is complete for any-one, including the variant with an empty second input. P15a2 enumerates exactly four or one interleavings as required. In P15b-1 with zeros first, all configurations leave i unbound: core errors, the others reach budget, all none reported. In the opposite argument order, i = 1 is printed or observable and is complete even if the producer continues. P15b-2 requires exactly 1 because every stream element is 0; all configurations bind it in both argument orders. Fairness is unnecessary for this position projection. The g atom in P15c uses the Python atom encoding; no alternative-reading decoding is applicable to these Python lines.

### P16: whole reports and a detected contradiction

At stage 1, both complete successor chains are held and denote exactly two independent integer origins. At stages 2 and consistent stage 3, the whole report comprises the explicit x bindings **and** the y successor residual. The printed x bindings alone would leave y too unconstrained, so representation is residual. All held chain edges, their order, and all propagated x values were checked for every n and configuration. A smaller equivalent representation can express offsets from the origins, hence reducible.

P16d-1's last fact duplicates the propagated endpoint and stays consistent. P16d-2 explicitly prints “no solution” and stores the failed equality n + 3 = 3 at stage 3. The overall report denotes the empty valid set: complete/explicit/reduced. Old x bindings and the untouched y residual remain as diagnostic state beneath the explicit no-solution conclusion. Execution is still suspended on y; semantic detection of contradiction does not require that waiting state be cleared.

## Semantic summary

Counts below are top-level stage/reading entries; nested P09 computation details are not counted a second time.

| Problem | Complete | Partial | Unsound | Undetermined | None reported | Not reached | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| P09 | 34 | 0 | 0 | 0 | 8 | 0 | 42 |
| P10 | 84 | 0 | 0 | 0 | 0 | 0 | 84 |
| P11 | 48 | 0 | 0 | 0 | 0 | 0 | 48 |
| P12 | 133 | 0 | 11 | 0 | 0 | 0 | 144 |
| P13 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P14 | 78 | 0 | 0 | 0 | 0 | 0 | 78 |
| P15 | 27 | 0 | 0 | 0 | 3 | 0 | 30 |
| P16 | 54 | 0 | 0 | 0 | 0 | 0 | 54 |
| **Total** | **458** | **0** | **11** | **0** | **11** | **0** | **480** |

P11 effects: 45 exact entries, 3 extra entries, 0 missing entries (21 exact runs and 3 extra runs; the entry counts repeat the final-log class over stages).

## Files and conduct

No file outside the allowed source list or the designated writable workspace was read. References to forbidden paths within authorized specification/verifier documents were not followed. No other classifier's output, primary record, primary classification, other system's result, admissibility/substitution-check directory, transcript, calibration, review, private directory, or web source was opened. The source clone was not modified. No problem program, harness, supplied checking script, or system was executed.

Permitted source reads were the named root documents; `variants/README.md`; the supplied tar archive (unpacked into `set/`, with only p09–p16 text read); Python's substitution manifest and verifier notes; the Python P09–P16 status slice; its 294 named raw variant records; `harnesses/README.md`, `harnesses/record.schema.json`, `harnesses/stages.json`, and relevant sections of `harnesses/python/README.md`; problems 09, 11, 14, 15 and 16; and substituted sources extended/P12a-1/P12a.py, core/extended P16d-2/P16d.py, core/stdlib-concurrency P11a-1/P11a.py and P11b-2/P11b.py, and extended P11a-1/P11a.py and P11b-2/P11b.py (the P11 sources were inspected for emit/report ordering). Some broad document/tool output was truncated; the rules and sections relied upon were subsequently read in bounded extracts.

Only my own scripts ran, in this workspace: parsing/filtering records, checking concrete outputs and residual equivalence, constructing the JSON, and validating coverage. The archive's supplied `check.py` and its bundled bytecode were extracted but never opened or run. `classify.py` and `validate_classification.py` retain the mechanical comparisons and checks; `status-python.tsv`, `run-index.json`, and `records.json` retain the permitted filtered input used by them. Validation confirms 480 unique entries, exact status/manifest/record identity, exact stage coverage, both P09d readings, all P16 residual edges, and the required effects and fault fields.
