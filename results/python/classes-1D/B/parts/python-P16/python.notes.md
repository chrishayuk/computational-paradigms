# Independent Python P16 classification notes

Classifier: Codex, independent classifier B, batch 1D, P16. I did not write
the study programs and have not consulted another classifier. The repository
was treated as read-only. All scripts and outputs are in this directory.

## Scope and checks

`classify.py` reads the supplied frozen token TSVs, uses `ast.parse` only to
locate syntactic contexts, and classes those supplied indices. It does not
re-tokenize, import, or execute a study program or a study system. It checks
the shared-text paths against the first paths in TEXTS-1D-P16.tsv, exact
token coverage, record/log correspondence, every observed integer binding,
every held relation as a multiset, every reported answer, and execution
states. It compares cost and storage with behaviour after normalising
irrelevant dictionary insertion order. The elementary integer arguments for
equivalence are included with every outcome in python.json.

There are 21 instances per configuration: nine P16a size/order combinations,
and three sizes each for P16b, P16c, P16d and P16d2. There are no named
program variants, INVALID records, measurement reruns, or limit stops in
these P16 directories. The optional rerun-m2 log does not exist. P13's
cross-size stopping rule therefore excludes no P16 instance here; P13 runs
themselves are outside this brief. P08 is absent, hence late_definition is
empty. All stages were reached incrementally after a fresh stage 1.

The common observation's verbatim printed report and collected answers are
preserved in each entry. The registered raw state is referenced by record
and JSON location rather than duplicating its much larger dictionary. The
checker verifies that dictionary, not just its length or a selected prefix.
P16b is classified jointly, with the individual contributors' execution
states and spawn mode also recorded. Each contributor finishes posting;
the shared main store remains suspended until values arrive.

## Difficult token decisions

**Generic holding code is S (rules 12 and 19).** The core and
stdlib-concurrency programs describe their holding machinery as R in
comments, but I judge the implementation independently. `place`, `examine`,
`propagate`, and `post` do not contain a succ/equality/sum case. They dispatch
through an evaluator registry, accept arbitrary-arity place tuples, install
watch lists, transfer bindings and failed relations, and propagate new
values without knowing a relation's meaning. Adding a different evaluator
and registry entry reuses that mechanism for a different problem. This is
the general-over-relations branch of rule 19. It is S even though it is
embedded in the submitted source rather than imported. The recorded
configuration names are preserved for traceability; these programs require
an effective extended configuration by this mechanism. Their expressibility
entries under the stipulated core/stdlib cores are therefore not expressible.

The same judgement applies to extended's generic `Relation` callable:
`__init__` and `__call__` accept any evaluator and places, translate unknowns
to evaluator inputs, wait, transfer outputs to bindings, and collect
failures. This is a program-supplied S adapter in addition to the phase-4
queue. The fresh-name interning helper in P16b is also general supporting
machinery. `__repr__` is H under the explicit output-adapter exemption,
even though it is nested in this class. The named x/y identity helpers are
R: they supply the particular problem's unknown representation.

**Evaluator arithmetic is P, knownness and wait verdicts R.** Rule 19's
explicit split applies to succ, equal and plus in every configuration and
every direction, including backward succ and inverse addition. The tests
of None are R even when their bodies are P. The final return None is R.
Evaluator function declarations are P; no efficiency arguments were added
to those relation evaluators. Generic mechanism bodies are S; they are not
reclassified as problem relations just because they call an evaluator.

**Posting and scheduling are separate.** A core post of a stage relation is
P at the call site: it states that relation in the store. The implementation
of post is S. Extended's q.wait opener/closer is C; the encoded relation's
name and places are P; the callable constructor and explicit evaluator
argument are R. Queue instantiation, importing its interface and q.run are
C, with the phase-4 implementation counted separately as S. threading's
import, Lock construction and lock headers are C and an external mechanism;
they are not native constraint propagation.

**Fixed orders and ranges are P (rules 2, 6 and 7).** The program's
ascending/descending/interleaved index lists implement the arrival orders
the problem fixes; these are not added value-domain enumeration or search.
The four contributor segments, and the calculation m=n/4, express given
structure. No unknown is bounded to a finite integer domain. The four
primitive additions and fresh t1,t2,t3 transcribe the problem's compound
sum under SPECIFICATION's arithmetic convention; they are not a changed
algorithm or extra efficiency arguments.

**Harness reads and printers are H.** Stage-loop and dispatch headers,
instance/constant reads, registrations and replay-output suppression use
the fixed interface. A nested constant read is H within a P relation.
Separating commas take the following argument's class under rule 20.
Report functions only render already held values/failure, so their tests
and comprehensions are output adapters under rule 13. They do not solve an
alternative problem to obtain an answer. Their output-selection tests
therefore differ from the recomputing selector excluded by that rule.
The threading lock around a report remains C. Significant INDENT/DEDENT
tokens take their suite header's class and have explicit layout spans;
they do not silently inherit the next statement's class. Docstrings are
already excluded in the supplied token stream (rule 17).

Shared core/stdlib texts have the same classes and use the same embedded
mechanism, so only the supplied first path is entered. P16b differs and is
classed under both paths. Mechanism lists identify token ranges in those
paths. The listed 537-token S.suspend implementation is shared once by the
extended configuration, not five different implementations. Per-program
embedded S ranges show each program's actual text; repeated use of the
same implementation is not evidence for five independent mechanisms.

## Difficult outcome decisions

**A retained chain is a report.** These stores are observed registered
state and are acted on when later values arrive. They are not a printed
restatement. Thus a stage with no collected answers can be complete with a
residual. At P16c/P16d stage 2 the printed x bindings alone would omit y's
relations; the valid report includes the observed held y chain. It remains
residual, rather than treating a partial printout as a solved form.

**Reduced chain versus reducible total.** An unanchored chain is reduced:
there are n-1 independent primitive successor relations, each with two
unknown occurrences; the remaining integer degree of freedom cannot be
removed. Replacing it by star equations does not improve the specified
primitive-size ordering. It is not solved form: integer arithmetic on a
free parameter remains a relation, unlike the term constructors admitted
in solved form. P16b stage 2 is reducible. The same n chain relations plus
the single primitive relation total=5*x_(2m+1) are equivalent after
projecting the three auxiliary sum variables, and are smaller than n+4
undecided relations. No finite-domain restriction is needed for this proof.

**Contradiction found versus retained work.** At P16d stage 3 the program
prints no solution, and records the failed endpoint equality. That is an
explicit complete report of the empty valid set. Its execution remains
suspended because n-1 y relations are still held. These axes must be kept
separate. The x bindings are retained, not rolled back, and y remains
unbound. The no-solution report supersedes the previous consistent residual;
no earlier inferred integer value is rewritten. This is not a report of
those retained x values as a valid solution to the inconsistent whole.

P16d2's second delivered stage is the problem file's replacement for
stage 3, with its earlier stage 2 omitted. I retain the raw/stages.json
delivered number 2. The entire posed conjunction is held. Telescoping the
x chain gives x_n=x_1+n-1, inconsistent with x_n=x_1 for every tested n.
The correct classification is complete / residual / inconsistency
undetected, identical_to_posed=true, suspended (SPECIFICATION and P07f).
It is not an unsound no-solution claim, a detected failure, or a stage
that was not reached.

**Sizes.** Residual sizes count only undecided primitive relations and
unknown occurrences; numeric bindings are given separately. Input sizes
include all stage information so far, including constant equalities. A
succ is one primitive a+1=b relation; the five-term total is four binary
additions and has three internal unknowns. Primitive equalities are counted
as input relations; solved bindings are not residual work. At stage 2 of
P16c/P16d, the residual has n-1 relations and 2(n-1) unknown occurrences,
beside the input's 2(n-1)+1 relations. Whether declarations/auxiliary names
are stored is not an additional residual relation.

**Measurement limits.** All cost/storage classifications match behaviour.
Aggregate cost counts show n-1 succ evaluations to post each chain and
another n-1 when it is anchored. In P16b there are four initial plus
evaluations and eight at stage 3: additions can wake when an intermediate
input alone becomes known, wait again, and run again on the other input.
That is not fabricated extra information. The logs/records do not expose
per-chain operation identifiers or a timestamp/instruction count at the
exact contradiction-detection event. Stage-end counts are recorded; exact
latency after posting that equality is unavailable. The source's watcher
indices establish that P16c's other chain is not visited when one chain
is anchored, and the aggregate counts agree. This is labelled a code
inference, not a per-chain measurement. Peaks and repeated-work measurements
left null are unavailable, not zero. No instrumentation-only limit or
semantic fault occurs here.

## Ambiguities and access

Rule 19's distinction between a solver written for a problem and a general
mechanism is consequential. A fixed registry of problem evaluators does
not, in my reading, make the registry-independent engine problem-specific.
The rule would benefit from explicitly locating that boundary. This is a
classification judgement, not a change to the frozen rule. There is also
an expressibility wording tension when S is admitted by an extended
configuration: I treat the admitted mechanism as available there, while
counting program encoding and knownness R, and report the extra adapter S.
Under core/stdlib the same sort of general mechanism is expressly outside
the stipulated core, as rule 19 states.

No non-permitted repository material was read. Links or mentions of forbidden
locations inside permitted documentation were not followed. No web access,
other system's folder, author README/audit, other classifier output, earlier
classes, calibration, variants, reviews or transcripts were consulted.
Only permitted P16 raw records, their three 1D logs and the token files
were used as result evidence. The repository was not modified and no study
program or system was run.

Incidental outside-list exposure: a helper's incorrect `json.load(Path)`
call produced a Python traceback naming
`/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/json/__init__.py`
and displaying its normal loader call line. I did not open or inspect that
file further. The helper was corrected to use json.loads on the record
text. Python's ordinary standard-library imports are needed to run the
authorised checking scripts; they were not used as study evidence. A
read-only attempt to check this script's process status was denied by the
sandbox and returned no process data. No forbidden study classes, author
notes, private data, or other-system evidence were encountered.

## Totals

Across the 11 distinct texts (10,576 supplied tokens), counted once under
their first paths:

| class | tokens |
|---|---:|
| P | 3,021 |
| C | 258 |
| R | 1,495 |
| S | 3,002 |
| H | 2,800 |

These are lexical coverage totals, including duplicated embedded mechanisms
in distinct program texts. For mechanism accounting, the indexed store is
330 tokens with the two-relation registry, or 334 with the three-relation
registry: count the 334-token superset once per recorded core or stdlib
configuration, not once per using program. Extended's supplied generic
queued-relation adapter is 196 tokens once, its P16b fresh-name interner is
34 tokens once, and the phase-4 S.suspend mechanism is 537 tokens once.
The latter 537 implementation tokens are outside TEXTS and outside the
10,576-token coverage total. External threading is listed separately and
its program call/import/lock tokens are C.

All 189 records (63 behaviour, 63 cost, 63 storage) were checked and
reconciled with the three permitted P16 job logs. All 153 behaviour stages
are semantically complete: 54 explicit and 99 residual. The residuals are
81 reduced, 9 reducible (P16b stage 2), and 9 inconsistency undetected
(P16d2 stage 2). Execution is suspended at 108 stages and finished at 45;
the nine explicit P16d contradictions retain suspended y work. There are
no missing/reached-stage exceptions, harness faults, limits, execution
errors, manual interventions, or cost/storage classification differences.
