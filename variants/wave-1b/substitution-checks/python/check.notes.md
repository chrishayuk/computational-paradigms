# Independent substitution check: Python, wave 1b

Checked all 840 data rows of `variants/wave-1b/substitutions/python/manifest.tsv`,
in their original order. `check.tsv` contains exactly one result for each row,
with the requested seven columns. All 573 substituted rows are correct.
Nine refusals are wrong; the other 258 refusals are correct. Nothing is unclear.

## Method

The repository supplied for this check was
`.`, identified in the brief as
commit `e4192c4`. I did not read Git metadata to verify that identifier.
I made no changes in the clone and did not repair any substitution.

I unpacked the supplied tar into this workspace's `set/` and read
`set/p01.md` through `set/p16.md`. The archive's checker, bytecode, and other
programs were not executed. I read the constants contract and the committed
programs' encodings, then independently transcribed the variant inputs into
`audit.py`. The verifier's notes were read for its explanations, but its
generation tools, expected block files, and check logs were not used to
derive expected values.

My own scripts `inspect_constants.py` and `audit.py` read the committed and
substituted sources as text. They use `ast.parse` and `ast.literal_eval` on
constants blocks only; they never import, execute, or call any study program
or harness. I also inspected source lines that consume constants to identify
their meanings and to check each refusal. No harness, submitted program,
system implementation, archive checker, or fragment of those programs ran.
No web or other connected source was used.

For each substituted row, I checked:

- The original and substituted block delimiters, ordered `(stage, name)`
  entries, and block text after masking only assignment right-hand sides.
  Stage tags, names, order, comments, and all other block text must match.
- Every expected variant input against the actual literal, preserving Python
  types, sequence order, tuple/list distinctions, and dictionary key order.
  Every original entry outside the variant's replacements must retain its
  original value. This also detects a changed input left at its original value.
- The program and instance identifiers, parameters, and valid stage numbers
  against `harnesses/stages.json`.

All 366 distinct substituted files were compared with their own committed
counterparts, covering the manifest's 213 distinct committed programs in all
three configurations. Shared paths were checked for every instance row,
not accepted merely because another row referenced the same file.

Encoding and special cases checked explicitly:

- Sequences are tuple literals, including `()` and singleton tuples. Atoms
  use the programs' lowercase strings: for example `"a"`, `"smith"`,
  `"c101"`, `"l"`, and `"r"`. P04b-2 is therefore `X_VALUE = "a"`.
- P02's A/B/C map to `R1_SUM`/`R3_ADDEND`/`R3_SUM`. Every repeated entry
  under P02b's three stages was checked in all six arrival orders.
- P05c's repeated `EQUAL_TO` was compared separately by stage. Vocabulary
  facts in P05/P06/P10/P11, P08c's empty base-case sequences, and P09c's
  upper bound 5 were checked to remain unchanged.
- P09e's subtraction uses a positive `Y_SUBTRAHEND`; P10's relative
  subtraction of 9 uses `B_ADDEND = -9` because the code adds that entry.
- P12's `ACCEPT_FACTS` was derived separately at n = 8, 12, and 16 from
  the variant's repetitions and concatenations. I compared every dictionary
  entry, then selected the current instance's n for its row. Both answer
  modes were covered. Empty facts and the deliberately overlong fact in
  P12b-2 were retained as specified.
- P14 messages were checked at every stage, with reads encoded as
  `("read", "r1")`, etc., numbered in arrival order. P14b holds exactly
  the first five messages as one sequence; P14c includes stages 6 and 7.
- P15a variants serve both P15a1/P15a2; P15b variants serve P15b/P15b2,
  changing both `OTHER` and `SOUGHT`. P16d-2 has `X_FIRST = 4` and
  `X_LAST = 3` at every n.

For refusals, I inspected the committed block and the actual source that
uses it, in each configuration. P13's upper endpoint is fixed to the
instance's n outside the block. P15d fixes request/release by stage in
code. P16a fixes the fact's index to ceil(n/2); P16b fixes its target to
x_1; P16c fixes the targets to x_1/y_1; P16d2 has no block and fixes the
relation x_n = x_1 in code. Those are actual barriers to the respective
variants. In P13-V2, dependence of START on n would not alone prevent
per-instance substitution, but its unexposed upper endpoint still prevents
the variant. No ruling on variant admissibility or program behavior was made.

## Wrong results: all nine P16d-1 refusals

`set/p16.md`, section P16d-1, requires stage 2 x_1 = 0 and stage 3
x_n = n - 1. The committed block exposes precisely `X_FIRST` at stage 2
and `X_LAST` at stage 3. Both are integer literals. The code already targets
x_1 and x_n, respectively:

- `programs/python/core/P16d.py`: block lines 39–44; consumers lines 172/174.
- `programs/python/stdlib-concurrency/P16d.py`: block lines 39–44;
  consumers lines 172/174.
- `programs/python/extended/P16d.py`: consumers lines 151/153.

The verifier correctly observes that one shared literal cannot represent
99, 999, and 9999 simultaneously. Its conclusion that substitution is
impossible is nevertheless wrong for each manifest instance. The brief
requires the value for the line's instance; a separate constants-only
substitution for each n can represent it without changing any entry, tag,
order, encoding, or program text outside the block. No new expression or
dictionary encoding is needed. `X_FIRST` should remain 0.

| Variant | Configuration | Instance | Representable stage 3 value |
|---|---|---|---|
| P16d-1 | core | P16d.n100 | X_LAST = 99 |
| P16d-1 | core | P16d.n1000 | X_LAST = 999 |
| P16d-1 | core | P16d.n10000 | X_LAST = 9999 |
| P16d-1 | stdlib-concurrency | P16d.n100 | X_LAST = 99 |
| P16d-1 | stdlib-concurrency | P16d.n1000 | X_LAST = 999 |
| P16d-1 | stdlib-concurrency | P16d.n10000 | X_LAST = 9999 |
| P16d-1 | extended | P16d.n100 | X_LAST = 99 |
| P16d-1 | extended | P16d.n1000 | X_LAST = 999 |
| P16d-1 | extended | P16d.n10000 | X_LAST = 9999 |

## Unclear results

None.

## Reading and writing scope

All source files opened were under the allowed paths: the manifest and
verifier notes, referenced substituted programs, committed Python programs
and their README, `harnesses/stages.json`, the two named harness READMEs,
`problems/16-shared-information.md`, the supplied archive, and extracted
variant markdown. I also read my own scripts and output in this workspace.

There were two overreads of the permitted README sections, disclosed here:

- `harnesses/README.md`: the command read all of section 11 (points 1–7),
  rather than only point 6, and the heading of section 12.
- `harnesses/python/README.md`: the command read the whole file, rather
  than limiting its output to the constants block and encoding description.

No other file outside the permitted list was opened. In particular, I did
not open results, transcripts, admissibility rulings, other systems'
folders, linked references outside the allowed paths, or external files
mentioned in the verifier's or program author's conduct notes. The clone
was only read. All extraction, scripts, and report writes were confined to
`variants/wave-1b/substitution-checks/python`.

## Counts by status and verdict

| Manifest status | correct | wrong | unclear | Total |
|---|---:|---:|---:|---:|
| substituted | 573 | 0 | 0 | 573 |
| cannot substitute | 258 | 9 | 0 | 267 |
| **Total** | **831** | **9** | **0** | **840** |
