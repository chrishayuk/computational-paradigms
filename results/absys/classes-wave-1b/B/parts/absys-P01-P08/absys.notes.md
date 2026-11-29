# Independent classification notes: Absys, wave 1b, P01–P08

Classifier: Codex, working independently from the supplied brief. I did not
write any program or variant and did not consult another classifier's work.
The source clone was read only at
`.`; all generated files are in
`results/absys/classes-wave-1b/B/parts/absys-P01-P08`.

## Scope and coverage

I filtered `results/VARIANT-STATUS.tsv` on its first column (`system ==
absys`) before inspecting or retaining any row, then selected P01–P08.
There are 300 status rows: 285 valid records, six harness-fault records,
and nine `cannot substitute` rows with no run. All 291 eligible records
are behaviour runs and contain all their expected stages: 540 stages.
Separate finite/rational readings for P01c add six entries, and separate
closed/open readings for P08 add 84, giving **630 entries** in `absys.json`.
Named program variants are included as separate programs, including
`P06d.set.abs` and `P08c.redefine.ab1`.

`program` is the manifest's original `program` column, exactly as requested;
the record's `run.program.path` identifies the substituted copy. Each
substituted path was matched to its manifest entry and its bytes checked
against the record's SHA-256. `record` is relative to the clone root and
includes `results/`. No comparison to a primary-run class, and no variant
pass/fail judgement, was made. There are no alternative atom-coding verifier
readings among these Absys rows.

The nine omitted rows are P06a-1, P06b-2 and P06c-2 in each configuration.
They have verifier status `cannot substitute`, not a failed execution.
Effects are null throughout, because P11 is outside this task.

## Decisions requiring interpretation

### What a held residual denotes at a budget stop

I classified the report as observed by this harness: every printed
derivation, including its suspended processes and its `to do` obligations.
The harness's standard answer adapter does not filter out still-elaborating
derivations (`harnesses/absys/README.md`, 3.7; `fill_comp` in its source).
These are actual machine state exposed by `observe()`, retained for further
execution, rather than a program echoing its input. A provisional binding
is interpreted together with its remaining conditions, not as an
unconditional solution. Consequently a budget stop does not by itself
make the semantic result partial or absent.

This matters particularly for **P04a-1 and P04a-2 in absys-depth-first**.
Both branches are still elaborating: `loop(x)` and `x = 6` (or `x = -4`).
No binding to the constant has been derived. Nevertheless the observed
residual disjunction denotes exactly that constant: loop's least relation
is empty. These entries are **complete / residual / reducible / budget**,
not an explicit answer and not `none reported`. Eliminating the empty
branch would simplify the report. In the other two configurations, and
in P04b in all configurations, the explicit valid binding has already
been derived; representation is explicit, with budget for the loop branch.

**P03f-1 and P03f-2**, all configurations, report their unique reversed
sequence in a hibernating derivation and then exhaust the budget while
exploring longer structures. The longer provisional structures retain
their conc/rev obligations; they are not extra unconditional answers.
The explicit unique solution is the more explicit valid form under
SPECIFICATION, Representation. Execution state retains both budget and
suspended, as observed. No alternatives-pending flag is added: this Absys
mechanism reports all derivations at once and has no request-more operation.

### P05b's infinite frontier and late contradiction

At stage 1, the successfully elaborated numeric answers alone are a finite
proper subset of the variant outcomes. The full observed state additionally
contains numeric branches still completing true arithmetic steps and one
unbounded recursive tail. The program defines the least relation
`pos(q)` by q=1 or pos(e) and q=e+1, hence precisely the positive integers.
Its remaining arithmetic chains express x=k+d with d positive, unfolded
into disjoint singleton cases and a positive tail.

The independent script `check_frontiers.py` reads the saved observations,
solves their simple addition chains as weighted equality graphs, and checks
that the singleton cases bridge continuously to the infinite tail. It does
not execute Absys, the substituted programs, or the variant set's checker.
The result is exactly x>=3 for P05b-1 and x>=4 for P05b-2 in every
configuration. The stage-1 representation is therefore **complete /
residual / reducible**, with budget and suspended. The short `to do`
printer abbreviates long queues; their omitted steps here are repetitions
of the source's successor additions. The mathematical argument uses the
read program's two pos cases as well as the observed chains; it does not
treat an arbitrary unexamined search frontier as a correct answer.

At stage 2 the appended `pick(x)` condition intersects these families with
{1,2,3}. For P05b-1 the full report denotes exactly {3}, and a hibernating
x=3 is already present: **complete / explicit**. For P05b-2 every branch's
intersection is empty, although branches are still elaborating and the
system has not reported exhaustion: **complete / residual / inconsistency
undetected**. In particular, a large x printed with pending pick(x) is
not an unsound unconditional solution. The check results for all 12
stage/configuration cases are in `frontier-checks.json`.

### P05a: no report, never reached, and record-wide harness faults

All six `.INVALID.json` records are P05a-1 and P05a-2 across the three
configurations. Their explicit fault is an unavailable restart-cost
measurement at stage 3 attempt 1; a separate replay was stopped after
600 seconds. It does not invalidate the observable stage-1 answers.
**All 18 entries carry `harness_fault: true`**, not just the faulting stage.

Stage 1 reports exactly {1,2,3}. Stage 2 is executed, but both its initial
60-second attempt and 600-second retry stop without a stage-2 report or
observation. Its semantic class is **none reported**, representation null,
and execution state timeout. The retry's stdout only contains replayed
stage-1 answers, produced before stage 2's comparison takes effect; those
are not reused as stage-2 conclusions even in P05a-1, where the new
comparison would preserve the same valid set.

At stage 3, both attempts stop while replaying stage 2. Their stdout ends
after the completed stage-1 response, with neither the stage-2 completion
sentinel nor stage-3 execution. The harness queues every section on stdin,
but the repl executes them sequentially. Accordingly **stage 3 is not
reached**, under Amendment 3(2), rather than a stage-3 timeout or failure.
Its `reached` is false, `semantic` is `not reached`, representation is null,
and `execution_state` is an empty array because that stage never executed.
The causal replay timeout is described in each entry's reasoning.

### Pending definitions under P08's two readings

A pending application is part of the residual report, alongside any displayed
free unknowns. I evaluated its denotation separately under each reading.
Under **closed**, an as-yet undefined relation has no instances: the held
application makes the conjunction empty. It is therefore **complete /
residual / inconsistency undetected**, not an unconditional claim that b is
free and not an explicit no-solutions report. Under **open**, the pending
application imposes no current value restriction; the other equations and
free b are exactly the valid outcomes, so it is also complete/residual.
Its stage-local simplification is reducible: dropping the waiting condition
would preserve the current solution set, though it would lose work needed
at later stages. This follows the specification's separation of correctness,
simplification and execution state.

This rule applies to P08a stages 2–3 and P08c stage 2. For primary P08c
stage 3, the remaining `revmore` application has the same denotation:
empty under closed, pending under open. At stage 4 the continuation resumes
and reports the correct reverse, complete under both readings.

The **named redefine program** instead discards the nonempty rev query at
stage 3. Its explicit no-solutions report is complete under closed and
unsound under open. At stage 4 it still reports none, although both readings
now require a unique reversed sequence: unsound under both. Stage 4 executes
after the earlier logical failure, so it is reached; no surviving
derivation is not the same as never reaching the stage.

### Other residuals, domains, and negative or zero constants

P01a stages 1–2, P01b stage 1, and P08a stages 4–5 retain separate
**suspended equations**. I recorded residual representation rather than
silently replacing these processes with genuinely merged variables. Their
equivalence is straightforward from the observed equality graph, and a
smaller shared-variable solved form exists. The equality graph in P08a
stage 4 gives a=[y,y,z] and b=[z,y,y]; stage 5 also identifies y=z.

P01c explicitly prints cyclic tails. They are complete under rational and
unsound under finite, independently of the finished execution state.
P02's residual arithmetic is judged over the stated integer unknowns.
R1+R2 alone is complete even when left unresolved: u*(w+1)=A describes
the twelve triples for A=12 or 20, and the two infinite families for A=0.
The A=20 final contradiction is actually detected in every order; no
rational w=17/3 is reported. For A=0, the final u=v=0 with w free is
complete/solved form, since every integer w is valid. The same zero-product
reasoning applies to P07d-2. P07e-2 detects 0*w=4 as inconsistent.

P07b-2, P07f-1 and P07g-2 remain equivalent empty residuals, respectively
2*x=13, incompatible sums, and x*x=50 over integers. They are complete
with inconsistency undetected. P07f-2's repeated x+y=7 is a complete,
reducible infinite-family residual, not a contradiction. P07g-1's held
x*x=0 is complete/reducible rather than a missed second root.

P06a-2 and P06c-1 explicitly discard all derivations at stage 1 despite
nonempty valid complements. They remain empty at stage 2 despite the
consistent singleton assignments, so all four stage cases per configuration
are unsound. This is a false no-solutions report, not `none reported`.
All other eligible P06 records match their variant outcomes, including both
set-difference programs and the ground true/false nonmajor queries.

`simplification` is an additional field in `absys.json`: null for
non-residual representations, and the specification's three values for
residuals. Null representation means no stage report exists or the stage
was not reached; an explicit report of no solutions is representation
explicit.

## Semantic summary

Counts include every separate reading and named program.

| problem | complete | partial | unsound | undetermined | none reported | not reached | total |
|---|---:|---:|---:|---:|---:|---:|---:|
| P01 | 36 | 0 | 6 | 0 | 0 | 0 | 42 |
| P02 | 198 | 0 | 0 | 0 | 0 | 0 | 198 |
| P03 | 36 | 0 | 0 | 0 | 0 | 0 | 36 |
| P04 | 24 | 0 | 0 | 0 | 0 | 0 | 24 |
| P05 | 36 | 0 | 0 | 0 | 6 | 6 | 48 |
| P06 | 30 | 0 | 12 | 0 | 0 | 0 | 42 |
| P07 | 72 | 0 | 0 | 0 | 0 | 0 | 72 |
| P08 | 150 | 0 | 18 | 0 | 0 | 0 | 168 |
| **total** | **582** | **0** | **36** | **0** | **6** | **6** | **630** |

Each configuration has 210 entries: 194 complete, 12 unsound, two none
reported and two not reached. Equal semantic totals do not mean identical
execution or representation: in particular depth-first P04a has no derived
binding and is classified on its observed residual.

## Access record and verification

**No file outside the brief's allowed source list or this output directory
was read.** No primary-run record, result classification, other classifier's
work, other system's content, admissibility or substitution-check folder,
transcript, calibration, review, private directory or web source was opened.
The archive was unpacked into `set/` as instructed; its checker was not run.
References to restricted files appearing inside allowed README/protocol or
verifier-note prose were not followed.

Source contents read were the allowed top-level README, SPECIFICATION,
METRICS, PROTOCOL and AMENDMENTS; problems README and P01–P08 problem files;
variants README; extracted p01–p08 variant files; the Absys substitutions
manifest, verifier notes, substitutions path list and eligible substituted
programs; the Absys systems README; harness README, stages.json,
record.schema.json, Absys harness README and absys_harness.py; the filtered
Absys status rows; and all 291 eligible raw-variants records, using Python
gzip for compressed records. Directory/file-name listings were restricted
to allowed locations. No harness, program or system was run. Only read-only
commands, extraction into this output directory, and my own analysis scripts
were used.

Checks included exact eligible-record coverage, the expected stage numbers
from stages.json, the required readings, unique output keys including the
program path, substituted source hashes against each run, the record-wide
INVALID flags, and the arithmetic frontier checks. `inspect_records.py`,
`check_frontiers.py` and `classify.py` preserve the extraction, independent
chain check and explicit decision rules used to produce the output.
