# Independent classification: ALGOL 60, batch 1D, P13–P14

Classifier B: Codex, independent of the program author and the other classifier. I did not seek or read the other classifier's classes. The source repository was read only; all files I wrote are in this output directory. No ALGOL program, compiler, interpreter, harness, or simulator was run. `classify.py` only inspects frozen tokens, source bytes, constants, logs and JSON records, and checks the reported tuples against the problem definitions.

## Scope and checks

The manifest contains 16 distinct texts. Their aliases cover 27 configuration/program paths: nine each for report, x1 and x1sim. I compared the aliased source bytes and frozen token spellings. Each text is classified under its first manifest path only. The classifications also apply to its aliases; no configuration requires a different token class. P14c shares P14a's program. X1 input/output calls have the same role in x1 and x1sim, so different implementation provenance does not require duplicate token classifications.

There are 189 raw records: 81 behaviour, 54 cost and 54 storage. The six P13/P14 job logs account for all 189. There are no named program variants, INVALID records, harness faults, labelled M2 rerun records, or missing behaviour jobs in this batch's permitted raw directories. `raw-rerun-m2/` contains no records for these problems/configurations; `results/algol-60/rerun-m2-log.tsv` does not exist. No measurement rerun replaced an original.

Every behaviour stage and attempt has an entry: 111 entries, all reached. Every complete answer was parsed and compared with the entire valid tuple, including **every** element of long s/r sequences, not just their endpoints or checksums. The constants read from the program input files agree with each record's input hash. Each recorded program hash matches the permitted source file. Long verbatim answers remain in the original records; the JSON identifies their exact location, character count and UTF-8 SHA-256 rather than duplicating them. Short answers are included verbatim.

All 148 cost/storage stage comparisons agree with their behaviour run in the classification axes, complete answer text, observation text and bindings. Thus `mode_differences` is empty. Measurement metadata, including answer step positions, are not outcome differences. The original measurement figures and record links are attached under the behaviour entries' `observations.mode_measurements`, without repeating stage classifications. Missing steps, CPU/RSS, live store, boundary and peak measurements remain null/unavailable. In particular, x1sim has no enforced step budget or step/store measurement, and the interpreter's post-unwind zeros do not establish zero live store at a stage boundary (A7).

## Constructs that required judgement

**Problem encodings and allocation.** The systems file explicitly makes integer-coded atoms, arrays, lengths, cell indices and parallel head/tail arrays P. Rules 3 and 15 therefore cover `cons`, capacity calculations, reading/constructing the input sequence, and constant-time decomposition with `tl[s]`. The allocation cursor `top` affects the encoded values and is P, not an observation counter. The read-sequence loop is an encoding operation, not search. Initializing these structures for the first time is not a store-reuse reset under rule 16.

**Prescribed functional directions.** P13 uses range, sum, conc, rev, racc and revacc in their forward directions. The procedures preserve each relation's cases and the query's order; rules 2, 3, 8 and 15 make their arithmetic, case tests and encoding operations P. They are not separate inverse-direction algorithms under rule 14. The accumulator in P13d is supplied by the problem, so rule 5 does not make it R. In report/P13d.alg, the racc definition's P fragments are 243–268, 274–280 and 286–307; revacc's P fragments are 308–322 and 328–338, with H counter increments between them.

**Definition placement in P13d.** The vocabulary presents revacc's wrapper before racc's cases, while the source declares racc before revacc. I record one definition-placement move per configuration under rule 4, with no added tokens. No case within one relation, or operational query conjunct, is reordered. I retain “expressible”: the stated definitions still have direct mode-faithful transcriptions, and the declaration placement does not introduce a different algorithm. Whether rule 4 intends to count this harmless movement between different procedure declarations, rather than only cases or conjuncts whose order affects a computation, is ambiguous. Counting the move does not change any token class or outcome here.

**Native algorithms.** Rule 18 makes both loops in P13e/P13f P, including their headers under rule 10. P13e actually builds and holds s and then sums its elements; P13f builds s and constructs r from reversed subscripts. Neither substitutes the arithmetic-series closed form or avoids holding the input. These loops are algorithms expressly permitted by P13, not C scheduling or R reformulation.

**Printers, counters and mixed declarations.** The decimal printer and sequence printers are H throughout, including their recursion, arithmetic and loops: they only render already computed values (rule 13). For example report/P13a.alg 225–401 is the decimal adapter, including the preceding separator by rule 20. Observation counters, including increments interleaved with prescribed cases, are H by harness README 2.7(4). Declarations are split by declared variable; commas and statement semicolons follow rule 20. Shared initialization chains are split at the additional counter targets under rule 10: in report/P13a.alg, 502–504 and 509 initialize the P allocation cursor, while 505–506 and 507–508 initialize the H counters. The literal zero is shared with the problem initialization. Counting the entire chain as H would hide an encoding initialization, and counting it entirely P would hide instrumentation.

**The counter process.** P14 explicitly permits a process holding its count as a transcription. Incrementing count, testing the message head, saving READ values in rv, and remembering persistent failure are P. The rv index encodes the identities of successive READ unknowns; it is not an extra algorithmic accumulator. The fixed harness message-loop header, message-word reads, and output adapters are H under README 2.7. The stage message constant's read and `receive(msg)` are P. For report/P14a.alg the receive fragments are 212–235, 241–254 and 260–281; the H loop header/block is 333–341, the P message input is 355–361, and the P delivery is 362–366. The x1 text's corresponding receive fragments are 190–213, 219–232 and 238–259; H loop 299–307, P input 315–318, P delivery 319–323. These ranges include separators according to rule 20.

The P14a/c rv capacity of 1000 limits the number of READ results stored; it does not narrow an individual unknown to a finite set of integers. All supplied stages fit. I record the capacity as a limitation, not as evidence about unseen variants or a finite-domain solution set under Amendment 3.4. The primary texts impose no finite-domain search on a mathematical unknown.

There is no S mechanism in any of the 27 programs. The phase-4 list supplies none, and these programs add no unifier, general relation store, scheduler, search or wait-for-definition layer. Encoding and the specifically permitted counter process do not become S merely because the core lacks logic variables. Hence `s_mechanisms` is empty, rather than containing fabricated zero-size mechanisms. Report's IFIP `ininteger`/`outstring` are external input/output mechanisms: stage-constant reads are P and fixed harness reads/output are H. The X1 `read`/`PRINTTEXT`/`NLCR` procedures are the X1 system's input/output facilities. No built-in substitutes for a prescribed relation. There is no P08 text or run here, so `late_definition` is empty.

## Outcomes that required judgement

**P14's input wait versus the mechanical “finished” label.** The harness marks all P14 stages finished because the programs emit neither `[suspended]` nor `[alternatives]` tags. In P14a/c the source instead continues its unconditional input loop and retains count, previous rv values and failure state. The observation says it waits on its next message. I classify the logical stage boundary as **suspended**, with one derived input-wait continuation, at all 36 P14a/c behaviour stages across the three configurations. This is not a native logical suspension queue, nor a measured tag count. The JSON preserves the raw “finished” classification and unavailable raw counts alongside that judgement. No alternative is retained.

This applies even after the final supplied stage: P14c never closes its stream, and the program is still able to read another message before the harness closes input. P14a's implementation has the same continuation. Under the narrower reading “only a tagged logical suspension counts,” all 36 would be finished instead; semantics and representations would be unchanged. SPECIFICATION Outcomes 3 speaks generally of work that later information may resume, and P14 specifically asks about waiting for messages, so I prefer suspended. This is the principal classification-sensitive interpretation in this batch. The harness's mechanical default should not erase a visible input wait.

For x1sim this is genuinely one live process. For report/x1 it is a capability of the incremental program as reconstructed at the stage boundary: A2 physically reruns earlier messages in a fresh interpreter to enforce the next budget, checks their output byte-for-byte and excludes their cost from stage steps. I do not claim physical process persistence in those runs. The JSON records this recomputation and the raw posing metadata. A15's input-exhaustion error after `[end]` is a harness close after the observed stage, not that stage's error. P14b consumes a finite list recursively and is finished; its count does not remain as a waiting process.

P14a/c report r1=2 at stage 3, before subsequent messages; r1 remains 2 at later stages, r2=3 arrives at stage 5, and r3=4 arrives at P14c stage 7. P14b reports r1=2, r2=3 together. There is no withdrawn conclusion or manual intervention. Future READ variables are not represented as free logic variables before their message arrives.

**P13 limits and execution errors.** Report P13c.n10000 reports nothing before stopping at exactly 100,000,000 steps: semantic none reported, representation null, execution budget. P13-STATUS marks report P13c.n100000 outside protocol in all three modes; its behaviour entry and measurement references carry `outside_protocol: true`. It fails allocating the very large hd array. That run is still classified, not omitted. X1's P13c.n10000/n100000 instead fail with the recorded integer-division operand-type error, and its P13b/P13e at n100000 stop on integer capacity. Errors alone do not invoke P13's larger-n limit rule; their larger runs are primary in P13-STATUS. No “not run (rule)” ALGOL run needs an entry here.

Stage 1 has already received the pose message and its constants before the nested-block capacity calculation/allocation, recursive task or printer fails. These are reached-stage errors, including report P13c.n100000's allocation failure; they are not an error before the stage is posed. No later stage in this batch fails to be reached through a replay. The error messages are preserved verbatim in `raw_harness_execution_state` and observations. There is no fabricated residual or binding for unobservable state at a stop (A8).

I distinguish expressibility from these finite resource/integer-capacity execution failures. The code directly transcribes the forward definitions (or a native algorithm permitted by P13); it does not report a complete solution over an imposed smaller mathematical domain. The limits are recorded errors/budget, not silently accepted finite-domain semantics or evidence of semantic unsoundness.

**Unterminated x1sim output.** At P13a.n10000, stdout has 3518 characters of an unclosed `[answer]s = (...)` fragment, ending after elements 1 through 708 and an erroneous 0. The printer then errors on index -10001. P13f.n100000 prints only `[answer]r = (` before erroring. Neither closes an answer tag, yields a collected answer or an observe binding, or retains a residual computation. I classify both as none reported / representation null / error, and record the fragment and its hash separately. This follows the fixed answer collection contract. Treating the erroneous prefix as a standalone assertion about s could support an unsound-output judgement; I do not turn an unfinished rendering into a reported complete tuple. The fragment is not being suppressed or counted as a correct answer.

All successfully reported P13 tuples match the mathematical valid outcome exactly. No stage has a residual, solved form, cyclic term or unresolved reported relation; simplification, identical-to-posed, residual size and residual equivalence are therefore null throughout. Explicit answer equivalence is justified by the elementwise checker in each entry's observations. On failures, no report of no solutions is inferred from an empty answer list.

## Access record

No file outside the permitted read list was read. In particular I did not read calibration, reviews, variants, transcripts, earlier classes or result summaries, the program author's README/audits, other systems' folders, private directories, skill files, or the web. Links to such material inside permitted documents or program comments were not followed. A broad read of `results/algol-60/logs/1D-*.tsv` also displayed P15/P16 job log rows; those files are within the expressly allowed logs directory, and no associated programs or results were opened.

Permitted documents read: README.md, SPECIFICATION.md, METRICS.md, PROTOCOL.md, AMENDMENTS.md; problems/README.md and the P03/P13/P14 files; systems/algol-60/README.md; harnesses/README.md, stages.json and record.schema.json; harnesses/algol-60/README.md, QUESTIONS.md and S-mechanisms.md. The scripts additionally read the manifest, relevant frozen token files, the aliased P13/P14 program texts, stage constants, all relevant raw JSON records, the six task job logs and the allowed P13-STATUS.tsv. `validation.json` enumerates the script's exact repository-relative read paths. The other inspected files were generated locally in this permitted output directory. Repository paths were inventoried only within the allowed systems/harness/log/raw/token locations; no implementation or harness was executed.

## Totals

Counts below count each distinct text once, as the manifest requires; aliases are not added again.

| Text | P | C | R | S | H | Total |
|---|---:|---:|---:|---:|---:|---:|
| report/P13a.alg | 164 | 0 | 0 | 0 | 447 | 611 |
| report/P13b.alg | 223 | 0 | 0 | 0 | 535 | 758 |
| report/P13c.alg | 312 | 0 | 0 | 0 | 580 | 892 |
| report/P13d.alg | 264 | 0 | 0 | 0 | 550 | 814 |
| report/P13e.alg | 75 | 0 | 0 | 0 | 367 | 442 |
| report/P13f.alg | 76 | 0 | 0 | 0 | 443 | 519 |
| report/P14a.alg | 102 | 0 | 0 | 0 | 485 | 587 |
| report/P14b.alg | 286 | 0 | 0 | 0 | 495 | 781 |
| x1/P13a.a60 | 161 | 0 | 0 | 0 | 401 | 562 |
| x1/P13b.a60 | 220 | 0 | 0 | 0 | 487 | 707 |
| x1/P13c.a60 | 309 | 0 | 0 | 0 | 534 | 843 |
| x1/P13d.a60 | 261 | 0 | 0 | 0 | 504 | 765 |
| x1/P13e.a60 | 75 | 0 | 0 | 0 | 325 | 400 |
| x1/P13f.a60 | 76 | 0 | 0 | 0 | 390 | 466 |
| x1/P14a.a60 | 99 | 0 | 0 | 0 | 442 | 541 |
| x1/P14b.a60 | 280 | 0 | 0 | 0 | 454 | 734 |
| **Distinct-text total** | **2983** | **0** | **0** | **0** | **7439** | **10422** |

| Configuration | Behaviour stages | Complete | None reported | Finished | Suspended | Budget | Error |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| report | 37 | 35 | 2 | 23 | 12 | 1 | 1 |
| x1 | 37 | 33 | 4 | 21 | 12 | 0 | 4 |
| x1sim | 37 | 26 | 11 | 14 | 12 | 0 | 11 |
| **Total** | **111** | **94** | **17** | **58** | **36** | **1** | **16** |

Summary: 10,422 frozen tokens are covered exactly once: P 2,983; C 0; R 0; S 0; H 7,439. Of 111 reached behaviour stages, 94 are complete/explicit and 17 report no complete answer; execution is 58 finished, 36 suspended, one budget and 16 error. There are no residuals, harness faults or mode classification differences; one behaviour entry and its two measurement references are outside protocol. All 27 configuration/subproblem expressibility judgements are expressible; no S mechanism or P08 late definition applies.
