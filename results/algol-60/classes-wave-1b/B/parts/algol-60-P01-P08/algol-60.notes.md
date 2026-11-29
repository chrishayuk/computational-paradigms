# ALGOL 60 wave-1b, P01–P08: independent classifier B

The classifications are in `algol-60.json`. This review used the permitted source clone at `.` and wrote only in `results/algol-60/classes-wave-1b/B/parts/algol-60-P01-P08`. The source revision is the one identified in the brief, `ef55f2cb`; no repository metadata outside the reading list was inspected to verify it. No program, interpreter, simulator, harness, or custodian checking script was run. No comparison with primary-run classifications, and no variant pass/fail judgment, was made.

## Coverage and conventions

The status table was filtered on its first column, `algol-60`, before any data rows were displayed or saved. The P01–P08 subset has 288 lines: 285 valid run records and three `cannot substitute` lines for P04b-2 (one per configuration). Those three lines have no outcome entries. There are no `harness fault` rows or `*.INVALID.json` records in this scope. All `harness_fault` fields are therefore false.

The 285 runs contain 525 reached stages. Expanding P01c into finite/rational readings and P08a/P08c into closed/open readings gives **591 entries**, 197 per configuration. Every expected stage was present and reached; no `not reached` entry was needed. There are no verifier statuses using the alternative C = 3 encoding in P01–P08. Effects are null throughout because none of these problems is P11.

Record paths are relative to the source repository, including `results/`. Program paths come from the substitution manifest. Execution states are taken from the final attempt of each stage. A representation is null when nothing was reported; an explicitly empty result, including a normally exhausted zero-answer enumeration, has representation `explicit`. Symbolic free unknowns with no undecided relation use `solved form`. Held equations, arithmetic relations, and pending applications use `residual`.

Simplification observations are included in entry reasoning where material. They are not additional semantic classes: an exact unsolved residual can be complete, including when its denotation is empty.

## Cases requiring interpretation

### Genuine residuals and unknown domains

P01a stages 1–2 retain separate unknowns and equation flags. They do not merge the unknowns into aliases. Their exact equality conditions are complete residuals, reducible to a shared unknown. P01b stage 1 holds conc until s arrives; its denotation is exactly t = prefix ++ s for every sequence s. These are held state used by later computation, not a printer merely repeating input.

P06a/P06c stage 1 prints and holds `not (x = constant)`. The report specifies no integer domain for x. I read that symbolic condition over the problem's full value universe: integers, atoms, and finite sequences. The integer slot used when a later integer constant supplies x does not itself add an integer-only condition to the report. These stages are complete, rather than partial. Likewise the early P01 equalities impose no value-type restriction in their reported conditions.

P01c holds `x = prefix ++ x` without constructing a cyclic term. Under the finite reading, the positive prefix length makes the condition inconsistent, so the exact residual is complete with inconsistency undetected. Under the rational reading, it denotes the unique periodic sequence (period 3, 4 or period -2, respectively), and is complete but unreduced. Representation stays residual under both readings; no cyclic value was presented.

### P02, especially zero and nonintegral division

Every P02 order was checked by the relations that had arrived, not by the ordinal stage alone. For V1/V2, R1 and R2 together imply u(w + 1) = A and denote exactly the variant's twelve divisor triples even though the program does not enumerate them. With R1 and R3, the report correctly leaves w free. With R2 and R3, it retains the product condition and the fixed u.

V2's complete conjunction requires 3w = 17. The program reports no solution, correctly respecting integers. V3's complete conjunction gives u = v = 0 and leaves w free, correctly representing every integer w. Before R1 arrives in the R2/R3 orders, the program can still hold `0w = v`; that residual is complete even though reducible to v = 0 with w free. A finite enumeration or a single arbitrarily selected w would have denoted a different set, but neither is reported here.

### Reports available through observe()

P01b-1/x1 stage 2 has no collected answer. Its output wraps the closing answer tag, while the observe block exposes both s = (7, 8) and t = (5, 7, 8). The specification explicitly counts readable held bindings as reported, so this entry is complete/explicit/finished. The same values are reported normally by the other configurations.

At detected inconsistencies, several programs still expose intermediate bindings: P02-V2's final stage, contradictory P06 stages, P07e-2, and P08a-2 stage 6. In each case the answer list is empty and the observe block explicitly says `no solution`. I read the whole failed conjunction as the report. Its component bindings are observations of the failed candidate, not independent asserted solutions that override the explicit failure. In particular, P08a-2's candidate a/b values disagree with the earlier equalities, and the program detects and reports that contradiction.

### P04: no report, exhausted failure, and termination after an answer

P04a and P04c report neither an answer nor a residual before stopping. They are `none reported` in all configurations, including P04c-2, whose valid set happens to be empty. A budget stop or error without a report does not establish that there are no solutions.

P04b-1 reports x = 0 before entering the looping alternative. That is the entire valid set, so all three configurations are semantically complete despite their final budget/error states.

P04e-2/report and /x1 finish normally, with no answers and an end marker. The program's documented enumeration procedure returns after exhausting its solutions. That is a report of the empty set, hence complete/explicit, even without a literal `no solution` string. P04e-1/report and /x1 report true. Both x1sim P04e runs error before reporting anything.

For x1sim P04a-1, P04a-2 and P04b-1, the initial attempt hits the 60-second safety limit. Each 600-second rerun ends by SIGKILL before its raised limit, with `safety_limit.hit: false`, no stderr diagnostic, and final recorded state `error`. I preserve that final state; the records do not establish the cause of SIGKILL. P04c's x1sim errors say `Error: Stack overflow`; P04e's say `Error: Unknown descriptor of formal argument: 320126764` and `320134477`. These diagnostics are included in entry reasoning. A process error after a completed stage's end marker, caused by the harness closing input, is not treated as a stage error.

### P05 and P07: retained values and exact unresolved constraints

P05's values held “all at once” have already been enumerated as answers. Keeping them to filter at a later stage does not mean a request for more answers would resume an unreported alternative. The reported execution state is therefore finished once the enumeration for that stage ends.

P07b-1's two equations have the unique solution (-3, 6), but the program retains both equations. This is complete/residual/reducible. P07b-2 has 2x = 13 and no integer solution; its exact retained conjunction is complete with inconsistency undetected. P07f-1 similarly retains incompatible sums, while P07f-2 retains the same sum twice and is complete/reducible. P07d-2 correctly leaves w free in 0w = 0. P07g-1 reports zero once, and P07g-2 correctly reports no integer square root of 50.

### P08: the program's declared open interpretation

The difficult reading-sensitive entries are stages 2–3 of P08a and P08c, for both variants and all configurations. Both the output and the program describe the rev application as awaiting its definition, “neither true nor false”; the program comments explicitly identify this as the open reading. It retains the application and later acts on it.

Under the open reading, the other reported equations determine the current possible assignments, and b remains unconstrained by the pending application. These are complete residual reports. Under the closed reading there are no matching rev instances, so the valid set is empty. The same nonempty open report is unsound under that reading: 24 entries in total. I do not reinterpret the program's explicitly open pending obligation as an asserted closed-world false condition, which would instead make an empty residual with inconsistency undetected. This distinction is why these P08 entries differ from the inconsistent arithmetic residuals and finite P01c.

P08a stages 4–5 give the reverse structure and retain the equalities between elements, so they remain exact but reducible residuals under both readings. P08a-1 stage 6 gives the unique all-minus-eight assignment. P08a-2 stage 6 explicitly reports the contradiction between the unequal prefix and the equal elements. P08c stage 4 reports the correct reverse after both cases arrive. At P08c stage 1, the program exposes future b as free while only conc's definition has arrived; this adds no constraint to the stage's trivial outcome and is recorded as solved form.

## Semantic summary

Counts are stage/reading entries, not runs. No pass/fail comparison is implied.

| Semantic class | report | x1 | x1sim | Total |
|---|---:|---:|---:|---:|
| complete | 185 | 185 | 183 | 553 |
| partial | 0 | 0 | 0 | 0 |
| unsound | 8 | 8 | 8 | 24 |
| undetermined | 0 | 0 | 0 | 0 |
| none reported | 4 | 4 | 6 | 14 |
| not reached | 0 | 0 | 0 | 0 |
| **Total** | **197** | **197** | **197** | **591** |

| Problem | complete | unsound | none reported | Total |
|---|---:|---:|---:|---:|
| P01 | 42 | 0 | 0 | 42 |
| P02 | 198 | 0 | 0 | 198 |
| P03 | 36 | 0 | 0 | 36 |
| P04 | 7 | 0 | 14 | 21 |
| P05 | 48 | 0 | 0 | 48 |
| P06 | 54 | 0 | 0 | 54 |
| P07 | 72 | 0 | 0 | 72 |
| P08 | 96 | 24 | 0 | 120 |

## Reading boundaries and validation

**Files read outside the permitted list: none. No prohibited classification or primary-run record was encountered.** No web access or other classifier's work was used.

Permitted material read included the five root method/specification documents; variants/README.md; the published archive and extracted p01.md–p08.md; the ALGOL 60 substitution manifest and verifier notes; ALGOL-60-filtered status lines; the 285 in-scope raw-variants records; the three ALGOL 60 P04 variant logs; the common harness README/schema/stages data; the ALGOL 60 harness README and systems README; and ALGOL 60 program sources. All in-scope substituted constants files and source programs were read as bytes to check their recorded hashes. Program content was inspected where needed to distinguish held conditions, enumeration, pending definitions and output adaptation. Files such as check.py and __pycache__ were extracted as part of the requested archive unpacking but were not inspected or executed.

The local scripts are review aids: `inspect_records.py` extracts record evidence, `classify.py` writes the classifications with mathematical reasoning and finite-output assertions, and `validate_classification.py` checks coverage and provenance. The final audit passed: one entry per expected stage and reading; no duplicates, omissions, or entries for cannot-substitute lines; manifest program paths and variant identities agree; every run's program and substituted-constants SHA-256 matches its record; execution states agree with final attempts; and all required axis fields are present. No source-clone file was changed.
