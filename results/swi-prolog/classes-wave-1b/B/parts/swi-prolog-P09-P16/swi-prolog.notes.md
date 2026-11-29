# SWI-Prolog wave-1b classification notes: P09–P16

Independent classifier B (Codex). Judgments compare each run with its own variant's outcomes. No primary-run classification, other classifier's work, or pass/fail comparison was consulted or produced. The clone was left unchanged. All extraction, scripts and output were written in this assignment's output directory; no study program, harness or system was executed.

## Coverage and conventions

The SWI-Prolog lines of `results/VARIANT-STATUS.tsv` were filtered on the first column before inspection. The assignment contains 934 lines: 470 eligible records and 464 `cannot substitute` lines. All 470 eligible records have status `valid`; none is a harness-fault or `*.INVALID.json` record. Every eligible verifier status is `substituted`; there is no alternative atom-coding reading to decode in this system's assigned records.

The output has 710 entries. P09a and P09b have separate `computation` entries for A and B, as PROTOCOL requires separate classifications for spawned computations. P09d has two entries per stage, labelled `P09d1, finite` and `P09d2, stream`. P15b and P15b2 use their named stream reading. `program` is the manifest's original program path, which distinguishes named program variants; the linked raw record identifies the substituted source that actually ran.

There are no entries for P13, P14, P15d, P16a–c or P16d2: their status lines are `cannot substitute`. Both P16d variants have eligible runs at every size and configuration. The 470 records comprise P09: 60, P10: 40, P11: 40, P12: 240, P15: 60 and P16: 30.

A returned/exhausted empty set has representation `explicit`. An entry with no reported outcome has representation `null`. A stage never reached has semantic `not reached`, reached `false`, representation `null`, and an empty `execution_state`; `blocking_execution_state` records the earlier replay's error. This prevents assigning an earlier error to an unexecuted stage. All reached execution states come from the behaviour record after answer collection, including both states where alternatives and suspension coexist. Error messages are retained verbatim on reached errors.

P11's effects axis is judged on the complete classification log when the problem ends, as the variant file instructs. That final effects class is repeated on each stage entry. `effect_entries` preserves each log entry's value, stage, replay provenance and timing relative to the original commitment. Observation logs are excluded. Emit occurs before the answer/commit is selected; P11d's stage-3 replay emissions occur after the original stage-2 commitment. Repeated entries caused solely by reposing remain counted.

## Difficult classifications and reasoning

### P09: held relations and the two producer readings

- P09a: tabled loop exhausts with the correct empty set; the other configurations reach budget without reporting an answer for A. B completes independently in both spawn orders, although the harness runs the computations sequentially in their shared instance.
- P09c-1, coroutines/constraints/session: the answer is `Total=0`, `S=[-1,0,1|T]` with held `freeze(T,gen(2,T))`. Reading gen's exclusive finite cases gives exactly `T=[2,3,4,5]`. This is complete/residual/reducible. P09c-2 exhausts correctly: `[4,5]` cannot supply three elements.
- P09d-1 and P09d-2, coroutines/constraints/session, finite reading: answer collection actually returns a residual answer, with the increasing three-element prefix, total -12 or 33, and `freeze(T,genu(k+3,T))`. Under the finite least-relation semantics, genu has no finite instances, so the whole residual denotes the empty valid set. I classify it complete/residual/inconsistency undetected, with suspended execution. This is the difficult boundary between a reported residual and the specification's exception for a binding merely observed while a producer runs. Here the residual is delivered by the answer mechanism and its recursive obligation is still held. The producer has stopped awaiting demand; the program has not reported a finished ground total.
- The same residual answers under P09d's stream reading are complete for Total, while the producer remains suspended. In plain and tabling, Total remains unbound at budget; the long open producer prefix is an observation and both readings receive none reported. The finite-reading observation exception applies there.
- P09e-1's two retained equations both say `X=Y+3`, so they are complete but reducible. P09e-2's retained equations say `X=Y+1` and `X=Y+2`; their conjunction is empty. Keeping them unresolved is complete/residual/inconsistency undetected. Delayed `sum_known` and `diff_known` have the corresponding arithmetic relation meanings over integers. Plain and tabling raise an instantiation error without a binding or residual answer, hence none reported/error.

### P10: replacement, standing relations and retraction

P10b stage 1 in plain/tabling reaches and asserts the standing database rule, then its query errors on unknown B. It reports no value or residual. Later stages are reached: replaying stage 1 only asserts the rule, and the final query runs after B has a value. They report the correct standing relation's value after each replacement. Coroutines retain a multiplication goal at stage 1, and constraints/session retain its CLPFD equation; both represent the full required integer relation.

P10d-1 stage 2 correctly reports the empty set, and stage 3 restores all three pick values after withdrawal. P10d-2 stage 2 leaves only 3 and its withdrawal also restores all three. These are complete, including the transition back from an empty set.

### P11: any-one semantics and cumulative effects

Every semantic entry is complete. The provisional stages also use any-one queries, so returning X=1 is sufficient. Both variants of c and d exclude 2 or 3; X=1 survives and is the selected commitment.

P11a-2 has no valid value and correctly leaves the log empty. P11b-1's first emitted value 1 passes the variant's test, making its log exact. P11b-2 emits `[1,2,3]` before reporting 3, giving extra effects for 1 and 2.

In c and d the reposed configurations' final log is `[1,1,1]`; all three entries are retained, including the two duplicated only by reposing. It exceeds the required `[1]`, so effects are extra. Session keeps a single `[1]` and is exact. The log entries and their timing are preserved in the JSON. Across the 80 P11 stage entries, effects are exact in 27 and extra in 53; missing occurs zero times.

### P12: empty accept set and query mode

An independent check in `classify.py` constructs every variant's accepted sequences from `set/p12.md` at n=8,12,16 and compares them with every recorded answer. All 240 checks agree. For all queries, the set matches exactly and enumeration exhausts. Any-one queries are complete after one valid accepted sequence, even with alternatives pending. P12b-2's accept fact is longer than n; both query modes correctly exhaust with no answer.

### P15: stream failure and an uncomputed position

Tabled P15b/P15b2 exhausts with no solution for both variants. The required stream reading has valid positions, so these four empty-set reports are unsound.

Plain reaches budget in both argument orders with I unbound. Coroutines/constraints/session in P15b also reach budget before position/3 is called: merge keeps recursively building its output. This remains none reported for the zero-marker variant, even though every produced element is 0; the program has not held or returned I=1. In P15b2 these configurations report I=1, complete under both variants. Their full answers retain the stream's freeze/dif conditions, so representation is residual.

P15c's ordinary program leaves alternatives pending while its once variant finishes. Both report a valid any-one grant. This classification records the retained alternatives independently of the semantic answer; it does not infer a cut from an any-one cap.

### P16: partial held vectors, replay and residual equivalence

Plain and tabling error on the first successor at stage 1. At that error observe() holds two length-n lists of free elements, without successor residuals. I apply SPECIFICATION's binding-report rule to these aggregate bindings: as a solved form they admit invalid tuples, for example the all-zero integer vectors. Thus the 12 reached stage-1 entries are unsound/solved form/error. This is a substantive interpretive choice: the observed bindings are part of the outcome under the rule even though the answer mechanism has not returned a solution. Their elements have no retained relations that could restrict this denotation to the valid chains.

The same configurations' 24 stage-2/3 attempts stop inside replay of stage 1. The record's restart-cost source says the requested stage was not posed and `to_end` is zero. Those stages are not reached, under AMENDMENTS 3.2. The source's generic wording says replay was stopped by budget; the recorded execution state and verbatim exception establish that the actual stopping cause is instantiation_error.

For coroutines/constraints/session, every stage-1 residual has exactly the two chains' adjacent successor pairs, and stage 2 has the ground X vector plus exactly Y's successor pairs. `classify.py` parses the full named vectors and checks every residual pair in order, at every size: 45 complete residual edge checks, including P16d-1 stage 3. The delayed successor body computes `B=A+1` in either direction; CLPFD directly retains that integer relation with no imposed finite domain. Each residual is equivalent to the variant's integer outcomes.

P16d-1 stage 3 repeats the already propagated Xn=n-1 value and leaves the Y family intact. P16d-2 stage 3 conflicts with Xn=n+3 after X1=4, and all three configurations correctly exhaust with the empty joint outcome.

## Summary by semantic class

Counts are stage/computation/reading entries, not records.

| Problem | complete | partial | unsound | undetermined | none reported | not reached | total |
|---|---:|---:|---:|---:|---:|---:|---:|
| P09 | 72 | 0 | 0 | 0 | 28 | 0 | 100 |
| P10 | 136 | 0 | 0 | 0 | 4 | 0 | 140 |
| P11 | 80 | 0 | 0 | 0 | 0 | 0 | 80 |
| P12 | 240 | 0 | 0 | 0 | 0 | 0 | 240 |
| P13 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P15 | 46 | 0 | 4 | 0 | 10 | 0 | 60 |
| P16 | 54 | 0 | 12 | 0 | 0 | 24 | 90 |
| **Total** | **628** | **0** | **16** | **0** | **42** | **24** | **710** |

## Validation and reading audit

The checking code only parses data and source text; it never executes Prolog. Coverage was checked separately against all eligible status lines, every stage in `harnesses/stages.json`, both spawned computations, and both P09d readings. JSON field consistency, entry uniqueness, effects applicability and INVALID flags were checked. No eligible record or required stage is omitted. The output is valid JSON.

Files read outside the permitted list: **none**. No prohibited file was encountered or opened. References inside permitted documents were not followed to forbidden locations. No web access was used. No agent delegation was used.

Permitted clone files read:

- `README.md`, `SPECIFICATION.md`, `METRICS.md`, `PROTOCOL.md`, `AMENDMENTS.md`;
- `problems/README.md` and the eight problem files 09 through 16 named in the brief;
- `variants/README.md`, `variants/wave-1b/variants-wave-1b.tar`, and `variants/wave-1b/substitutions/swi-prolog/{manifest.tsv,verifier.notes.md}`;
- the 250 substituted program source paths listed in `read-programs.txt`;
- `results/VARIANT-STATUS.tsv`, with lines filtered to SWI-Prolog before inspection (an initial permitted SWI-Prolog-only listing included problems outside this assignment; no other system's lines were inspected);
- the 470 behaviour records listed in `read-records.txt`, all beneath the permitted `raw-variants/` paths;
- `harnesses/README.md`, `harnesses/stages.json`, `harnesses/record.schema.json`, `harnesses/swi-prolog/README.md`, `systems/swi-prolog/README.md`.

The archive was unpacked into `set/` as requested. Only `set/p09.md` through `set/p16.md` were read for outcomes; the archive's checking script was not executed. Files created and read locally are within this output directory: the unpacked set, filtered `status.json`, inspection/checking scripts and requested deliverables. `inspect_records.py` and `classify.py` make the data checks reviewable.
