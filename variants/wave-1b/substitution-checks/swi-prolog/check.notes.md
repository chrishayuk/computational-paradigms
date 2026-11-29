# Independent substitution check: SWI-Prolog, wave 1b

Checked all 1,444 manifest rows in their original order: 402 committed
programs and 695 distinct substituted files. The report is `check.tsv`.
All 965 substituted rows are correct. Fifteen `cannot substitute` rows
are wrong, all P16d-1; the other 464 are correct. No row is unclear.

## Method

The source repository was read only at
`.`. All extracted files,
inspection scripts, inspection reports and deliverables were written only
to `variants/wave-1b/substitution-checks/swi-prolog`. No committed or
substituted program was changed. No Prolog program, harness, checker,
variant-set checker, interpreter for these programs, container or system
was run. Commands inspected text, extracted the supplied archive, or ran
my own Python text-processing scripts in the output directory. No web,
results, transcripts, admissibility rulings, other systems, verifier tools,
or verifier check logs were read.

1. Unpacked the supplied `variants-wave-1b.tar` into `set/` and read every
   `set/p01.md` through `set/p16.md`. The archive's `check.py`, bytecode,
   nonce and README were not used or read as task evidence.
2. Read `manifest.tsv`, `verifier.notes.md`, the constants contract in the
   harness documentation, `harnesses/stages.json`, the committed programs
   named by the manifest, and every substituted file named by a substituted
   row. Also read `programs/swi-prolog/README.md` and the original problem
   files for P10, P12 and P16. The manifest and verifier notes identified the
   files and claims under review; expected values were independently
   transcribed from the variant specifications into `audit.py`.
3. Read constants as data with my own restricted literal parser, without a
   Prolog reader or execution. Integers retain their signs; lists retain
   length, repetitions and order; atoms use the program's lower-case
   encoding (including `a`, `smith`, `c101`, `c301`, `l` and `r`). Read the
   committed posing clauses and constant consumers to check what each
   entry means. `original-blocks.txt` and `program-uses.txt` group identical
   blocks/posing clauses for review, but `audit.py` checks each individual
   manifest row and source file.
4. For every substituted row, compared the ordered complete block with
   the original block plus only the variant's expected value replacements.
   Checked predicate identities, arity, protected stage/n arguments, entry
   count, stage tags, entry order, comments and blank lines. Every value
   not varied had to equal its original value, including vocabulary facts.
   Every specified value had to equal the variant, whether or not that
   value also happened to equal the original. This detects omitted changes,
   unwanted changes and retained original values. The pre-existing check
   of code outside the constants block was not treated as value evidence.
5. P02b's six files were checked with each original stage/order retained.
   Reused files were still assessed for every instance row. Instance ids
   and n values were checked against `stages.json`. P12's facts were
   generated independently for n=8,12,16 from the variant formulas, and
   every n-tagged fact in every copy was checked, including the empty
   sequence, n+1, n-1 and n/2 lengths, and both answer modes.
6. For each `cannot substitute` row, checked the original block and the
   actual stage code against the claimed missing constant, position, stage
   operation or encoding limitation. P13's fixed end n, P14's fixed READ
   positions, P15d's fixed request/release operations, P16a/b/c's fixed
   target unknowns, and P16d2's code-only equality support their respective
   refusals. P13-V2's additional n-dependence claim is not itself a barrier
   to instance-specific substitution, but its fixed range endpoint is a
   sufficient, independently verified barrier. Its verdict remains correct.

Encoding decisions: P10's `b - 9` is represented by an addend of `-9`
because the committed code computes `B0 + K`. The coefficient `-1` is an
integer in the existing multiplication form. P12a's facts keep the
original slots and n tags, with sequence values in the order given in the
variant. No judgment of variant admissibility, program correctness on
execution, or semantic repair of a hard-coded target was made.

## Every wrong row

All fifteen are P16d-1, status `cannot substitute`. The manifest's reason
is that n-1 depends on n while `xn_value(K)` holds a single integer.
The brief asks for the value for each manifest line's instance. For any
such instance, n-1 is an ordinary representable integer. A separate
constants-only copy can retain stage 2 `x1_value(0).` and replace stage 3
`xn_value(0).` with the fact listed below. There is no requirement that
one substituted file serve all three sizes.

The committed stage 3 already reads `xn_value(K)` and imposes
`last(Xs, Xn), Xn = K`. Evidence in `programs/swi-prolog/`, relative to
the clone: plain and tabling `P16d.pl` have the fact at line 42 and the
consumer at line 62; coroutines at lines 42 and 65; constraints and session
at lines 41 and 60. The stage-2 value is unchanged by this variant. This
finding identifies a possible replacement; no replacement was written.

| Variant | Configuration | Instance | Committed program | Stage 3 value that fits |
|---|---|---|---|---|
| P16d-1 | plain | P16d.n100 | `programs/swi-prolog/plain/P16d.pl` | `xn_value(99).` |
| P16d-1 | plain | P16d.n1000 | `programs/swi-prolog/plain/P16d.pl` | `xn_value(999).` |
| P16d-1 | plain | P16d.n10000 | `programs/swi-prolog/plain/P16d.pl` | `xn_value(9999).` |
| P16d-1 | tabling | P16d.n100 | `programs/swi-prolog/tabling/P16d.pl` | `xn_value(99).` |
| P16d-1 | tabling | P16d.n1000 | `programs/swi-prolog/tabling/P16d.pl` | `xn_value(999).` |
| P16d-1 | tabling | P16d.n10000 | `programs/swi-prolog/tabling/P16d.pl` | `xn_value(9999).` |
| P16d-1 | coroutines | P16d.n100 | `programs/swi-prolog/coroutines/P16d.pl` | `xn_value(99).` |
| P16d-1 | coroutines | P16d.n1000 | `programs/swi-prolog/coroutines/P16d.pl` | `xn_value(999).` |
| P16d-1 | coroutines | P16d.n10000 | `programs/swi-prolog/coroutines/P16d.pl` | `xn_value(9999).` |
| P16d-1 | constraints | P16d.n100 | `programs/swi-prolog/constraints/P16d.pl` | `xn_value(99).` |
| P16d-1 | constraints | P16d.n1000 | `programs/swi-prolog/constraints/P16d.pl` | `xn_value(999).` |
| P16d-1 | constraints | P16d.n10000 | `programs/swi-prolog/constraints/P16d.pl` | `xn_value(9999).` |
| P16d-1 | session | P16d.n100 | `programs/swi-prolog/session/P16d.pl` | `xn_value(99).` |
| P16d-1 | session | P16d.n1000 | `programs/swi-prolog/session/P16d.pl` | `xn_value(999).` |
| P16d-1 | session | P16d.n10000 | `programs/swi-prolog/session/P16d.pl` | `xn_value(9999).` |

## Every unclear row

None.

## Reads beyond the permitted scope

No additional repository file or task-evidence file outside the listed
paths was read. However, the initial documentation commands read more
sections of two listed files than the brief permitted:

- `harnesses/swi-prolog/README.md`: the entire file was passed to `cat`,
  rather than only the constants/encoding section 2.5. Some returned
  output was truncated. The extra sections were not used as substitution
  evidence.
- `harnesses/README.md`: all of section 11, plus the section 12 heading,
  was returned by `sed`, rather than just section 11 point 6. Points 1-5
  and 7 and the section's surrounding material were therefore read too.

These were scope errors in reading sections of otherwise listed files.
All task file reads stayed within the clone and the designated output
directory. The clone's `.git`, other repository paths, and external task
files were not opened. My own scripts and generated inspection reports
were also read within the output directory.

## Counts by status and verdict

| Status | correct | wrong | unclear | Total |
|---|---:|---:|---:|---:|
| substituted | 965 | 0 | 0 | 965 |
| cannot substitute | 464 | 15 | 0 | 479 |
| Total | 1,429 | 15 | 0 | 1,444 |
