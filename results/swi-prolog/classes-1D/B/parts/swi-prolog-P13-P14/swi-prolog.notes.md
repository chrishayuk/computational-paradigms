# Independent classification: SWI-Prolog P13–P14, batch 1D, classifier B

This classification was made from the permitted specification, program texts,
frozen token streams, raw records, logs and P13 status table. No other
classifier's classes were consulted. No Prolog program, system, harness or
repository script was executed. Only my Python checking code was run. All
writes are in this output directory; the source clone was not modified.

`classify.py` generates the JSON and checks the frozen token indices and output
bindings. `checks.json` records its counts, shared-text mapping and input-file
ledger. The ledger covers that script's reads; the permitted specification and
harness/system documentation were also read directly during classification.

## Token decisions

The 16 first paths in `TEXTS-1D-P13-P14.tsv` cover 47 program paths. Their frozen
token sequences were compared with every listed alias. No configuration needs a
separate classification of an otherwise shared text: the unused session wait
hook changes no construct's role in these programs. The tabling versions and
two engine variants have their own inventory entries and are classed separately.
Every index is covered once, with inclusive spans. Clause heads, body goals and
closing punctuation are separated where nested roles require it.

* Prescribed P13 range, sum, conc, rev, revacc and racc cases are P. In
  particular, racc's accumulator is in the **problem's** prescribed definition;
  it is not an extra argument introduced by the program. Evaluation with `is/2`
  follows the directions used by the queries (rules 3 and 8).
* Native P13 `numlist/3`, `sum_list/2` and `reverse/2` are P under rules 9 and
  18. The whole input list is built before summing or reversing it. Their
  algorithms differ from prescribed sum/rev without introducing R.
* The constants block's facts and `memberchk/2` retrievals are P. The retrieval
  supplies information used by the problem computation; it is neither an
  output adapter nor one of the fixed H predicates. `h_param/2`, `h_count/1`,
  unknown declarations and stage/query heads are H under the harness's section
  12. A comma introducing an H call is H; a comma introducing the next P goal
  is P (rule 20). A period closes its enclosing clause (rule 10).
* Tabling declarations are C. No definition case or conjunction has been moved,
  and none of the prescribed guards is omitted.
* P14 permits a process holding its count explicitly. The initial count,
  dynamic state declaration, retrieval, increment and replacement therefore
  transcribe that permission as P. `retractall(count(_))` implements the INC
  transition; it is not a store-reuse reset under rule 16. Rule 11 does not make
  `dynamic count/1` C here: there is no application of an undefined counter
  relation and no selection of a P08 reading. The declaration enables mutable
  problem state. This distinction is a judgement worth retaining for comparison.
* The engine variants implement the same explicitly allowed counter process.
  Their state transitions and reply values are P, without R for the process's
  current/next count and reply arguments. The `engine_create`, `engine_fetch`,
  `engine_yield` and `engine_post` wrappers are C, as the metrics expressly name
  engine calls. The initial `counter(0)` computation nested in `engine_create`
  is P (rule 10). It occupies tokens 92–95 in P14a-engine and 99–102 in
  P14c-engine. This is the hardest nested control/problem boundary in the batch.

External mechanisms, distinct from S: `memberchk/2` is outside plain's listed
core and retrieves constants throughout the batch; native tasks additionally
use `numlist/3`, `sum_list/2` or `reverse/2` from the list library. P14a/c use
`retractall/1` for state replacement (also not in the exact core list). Tabling
adds SLG execution, and session engine variants use the engine API. No finite
integer domain or rational approximation is imposed.

## Difficult outcome decisions

All 411 logged records were read: 137 behaviour, 137 cost and 137 storage.
There are 197 behaviour stages, including both named engine variants, and 394
measurement-stage comparisons. No record has an INVALID filename. No replay
notes say a requested stage was not reached. No `raw-rerun-m2` records for these
problems were present, so there is no fixed-build replacement or comparison to
invent. The originals all stand.

All 495 enumerated answers across the three modes were checked against the
problem tables, including every element of large lists. The checker also
checked every captured binding, and rejected any unparsed answer content.
Large verbatim strings are referenced by their record-relative JSON location,
character count and SHA-256, rather than copied repeatedly into the output.
Small answers and observations are included directly. These references point
to the permitted raw evidence, not to any earlier classification.

### P13c timeouts: a reported binding is not a completed pair

Six behaviour runs time out: plain and session at n=10,000 and 100,000;
constraints and coroutines at n=100,000. Every one exposes the complete ground
S through `observe()`, but R is unbound and no answer was enumerated. Under
SPECIFICATION's explicit rule that an observable binding is reported, I class
the exposed binding form as **unsound / solved form / timeout**. As a form over
the query's unknowns it admits, for example, R=[] although n>0; it is not the
unique required (S,R) pair. Calling this *partial* would be incorrect under the
set-based definition of partial: a free R admits invalid solutions, not a
nonempty subset of valid pairs.

This is the most consequential ambiguity I found. One might instead regard
the unfinished reverse goal as an implicit residual and thereby preserve the
query's meaning, or regard S merely as progress and say none reported. I did
neither: the specification says the readable binding is reported, and the
harness projects no reverse residual. I did not invent a reported residual
from the execution stack. The unsound label describes the exposed form, not a
claim that Prolog ever returned an incorrect completed reverse answer. All
captured S lists themselves are correct. The equivalence reasoning and this
distinction are retained in each affected entry.

### Storage failures and mode comparisons

58 P13 storage runs finish with an exhausted empty answer set. The corresponding
behaviour runs either give the unique correct answer (52) or time out with S
only (6). An exhausted empty report is **unsound / explicit / finished** because
the valid solution set is nonempty. The 60 mode-difference entries comprise
these 58 storage stages and two cost stages: constraints and coroutines P13c at
n=10,000 finish correctly in behaviour but time out in cost. The latter expose
S with free R and receive the same unsound-form judgement explained above.
These are instrumentation disagreements; they do not replace behaviour's
classification or establish inability to solve an instance that behaviour
completed. No cause beyond what the evidence establishes is asserted.

The remaining 334 measurement-stage comparisons agree on the classification
axes. Different time, inference or sampled-store values alone do not add a
mode-difference entry. In particular, four cost records marked outside protocol
have the same classification as their corresponding behaviour records and are
not added merely to repeat those classifications.

### Tabling errors and missing observations

Eight behaviour runs report no result and have recorded execution state error.
Three contain an actual `resource_error(private_table_space)`: P13b, P13c and
P13d at n=10,000. Five instead contain `HARNESS FAULT: no end event for the
computation`, with process SIGKILL and missing readings: P13a.n100000,
P13b.n100000, P13c.n1000, P13c.n100000 and P13d.n100000. Their stages carry
`harness_fault: true`, even though the record's separate `harness_faults` array
is empty. The recorded error is a harness/observation error; I do not infer a
Prolog exception or an out-of-memory cause from SIGKILL. Their exact stop point
and missing measurements remain unavailable. There is no evidence saying an
earlier replay or setup prevented the sole stage from being entered.

### P14 persistence and suspension

Every P14 behaviour stage is complete and explicit. R1=2 is visible at stage 3,
before stage 4 arrives; subsequent reads are R2=3 and, for P14c, R3=4. Future
READ variables are free native Prolog variables, not missing answers for the
current stage. No earlier conclusion is withdrawn and no manual action is
recorded.

The primary P14a/c handlers **finish** each message. In non-session
configurations, later stages replay the earlier messages in a fresh process.
Session keeps the database counter fact and receives stages incrementally, but
there is no program-owned waiting counter goal in that primary implementation.

The session engine variants retain a program-owned `counter/1` continuation
after yielding each reply. The next post resumes that same engine and its
count. I therefore class their 12 behaviour stages **suspended**, replacing the
harness's `finished` determination. The evidence is `counter/1` at tokens 21–51
in P14a-engine and 28–58 in P14c-engine, the retained handle and repeated
`engine_post/3` calls, incremental posing, and correct successive replies. There
is one waiting counter engine, inferred from the program. The raw suspension
measurement is zero *attributed output variables*, not zero engine
continuations. Both facts are preserved. Engine stack sizes, choicepoints and
inferences inside this additional engine are not independently established by
these records; no zero is substituted for that missing coverage.

### Protocol status, representation and expressibility

The P13 status table marks six records executed outside protocol: P13c.n100000
in plain/session behaviour and cost, and in constraints/coroutines cost. Both
affected behaviour entries have `outside_protocol: true`. The four cost records
agree with behaviour's classification and hence have no mode-difference entry,
as required. Larger table-space-error runs are not marked outside protocol by
the supplied status table; I do not extend the limit rule to errors myself.
Every status row for this SWI-Prolog batch has a record; none says not run.

There are no reported residual conditions in these records. Simplification,
identical-to-posed and residual-size fields are consequently null, including
for a solved form, for which no residual exists to size. The timeout solved
forms have explicit non-equivalence reasoning. Unknown or missing measurements
remain unavailable under Amendment 3.1. No negative result is converted into a
zero measurement.

Every configuration/subproblem is expressible in its posed direction. Limits,
measurement faults and the distinction between replaying and persisting are
separate outcomes, not reasons to call the definitions inexpressible. No P08
program belongs to this batch, so `late_definition` is empty.

## Supporting code and access boundary

No program supplies or invokes an S mechanism: the frozen program-token total
for S is zero. Session preloads the phase-4 “wait for an undefined procedure”
mechanism in every run, but no procedure application in these programs invokes
it. `s_mechanisms` records its presence separately for every session program.
Its published phase-4 size is 158 tokens. There is no frozen token stream for
`harnesses/swi-prolog/S/session-wait.pl`; its independent token count is null,
not a new tokenization or a guessed count. That library's 158 published tokens
must not be multiplied by the number of programs or confused with the zero S
tokens in the classed program texts. The other per-program entries explicitly
record no supporting mechanism. Engines and list/table libraries are external
mechanisms, not experiment-written S.

No file outside the user's permitted list was read, apart from the checking
scripts and outputs in this expressly permitted output directory. Directory
inventories exposed some other token filenames, but their contents were not
read for classification. Links and path references in permitted documentation
and program comments were not followed into prohibited material. No web access
or other classifier's output was used.

## Totals

Across 16 distinct texts, **3,042 tokens**: **P 1,966; C 118; R 0; S 0; H 958**.
Coverage is exact and nonoverlapping; these texts serve 47 program paths.
Of **197 behaviour stages**, **183 are complete, 6 unsound exposed timeout
forms, and 8 none reported**. Execution states: **171 finished, 12 suspended,
6 timeout, 8 error**. There are **60 measurement-stage differences**, **2
outside-protocol behaviour entries**, and **5 behaviour entries marked with
harness faults**. All 77 P14 behaviour stages have the valid replies; all 120
P13 behaviour queries are accounted for, including the 14 stopped queries.
