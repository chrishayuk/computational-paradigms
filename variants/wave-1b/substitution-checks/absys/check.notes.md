# Independent substitution check: Absys, wave 1b

Checked every manifest row in its original order against the unpacked variant
statements and the committed program, using static inspection only. The source
clone was left untouched. No repository script, harness, parser, interpreter,
program or system was run, and no network source was consulted. The supplied
commit identity was taken from the brief; no Git metadata was read.

## Method

- Unpacked the supplied tar archive into `set/`. Read `set/p01.md` through
  `set/p16.md`; did not execute or read the archive's checker. Read the original
  P01–P16 problem statements, `harnesses/stages.json`, the constants contract,
  the Absys README, the committed programs named by the manifest, and the
  manifest and verifier notes. The verifier notes were treated as claims to
  check, not as the source of expected substituted values.
- Independently transcribed each variant's constants into `audit.py` from those
  variant statements. Read the committed stage expressions and definitions to
  map these values to the program's own constant names. The expected values do
  not come from manifest notes, `substitute.py`, or `substitutions.json`; the
  latter two files were not read or executed.
- The script reads every named committed file and every substituted file and
  checks every row, including repeated instances and all three configurations.
  It checks the entire expected constants table: variant values, unchanged
  original values, integer versus atom versus sequence types, sequence members
  and order, empty sequences, and unbracketed list prefixes. It also compares
  the complete file after masking only constant values, retaining names,
  entry order, comments, stage tags, whitespace and all surrounding text.
  Thus a changed value outside the expected variant mapping, or a required
  change left at its original value, would fail.
- Used `stages.json` instance parameters to evaluate each P12 sequence at
  n = 8, 12 and 16, and each P16d endpoint at n = 100, 1,000 and 10,000.
  Checked P13 refusals at all four sizes: V1 needs endpoints -7 and n-8;
  V2 needs -n and -1. The committed relational programs have only `rk` and
  retain endpoint `n`; native programs have no constants block.
- For each `cannot substitute` row, checked the relevant committed table and
  stage text directly. P14 fixes existing READ messages outside the block;
  P15d fixes request/release operations; P16a/b/c fix the target unknowns;
  P16d2 fixes the final relation and has no table. These are checks of the
  verifier's descriptions of the programs. No admissibility decision was made.

## Encoding details resolved

1969 sequences use semicolons; 1990 sequences use commas. P01c and P08a
`pfx` values are members without surrounding brackets, because the stage
already writes `[pfx&tail]`. Atom encodings are the quoted forms already used
by the committed code: `'a'`, `'b'`, `'c'`, `'l'`, `'r'`, and the uppercase
P06e names. Negative 1969 numeric values are read as signed integers in this
value check; no claim about runtime behavior or parsing was tested.

P10a-2 and P10b-2 correctly use `c2 = -9` in the fixed addition expression
`bv2 = bv1 + c2`. P12a's `acc1` and `acc2` preserve the variant's fact
presentation order: a-1 is empty first, then R followed by n-1 Ls; a-2 is
L^(n/2)R^(n/2) first, then RR. P08c's empty case-1 arguments remain empty.
Unvaried pick facts, P06e facts and gen's bound remain at their original values.

P11a/b refusals are correct under their explicitly documented `gelo` encoding:
`gelo` must be the single pick fact below k. The variant thresholds leave
zero, two or three such facts. For P11b-1, choosing a value outside pick could
make the negated equality vacuous, but would abandon this documented encoding;
this check does not invent a replacement encoding.

## Wrong

None. All 573 `substituted` rows match their expected tables and preserve
the original entries, stage tags and order.

## Unclear

Nine rows, all `cannot substitute`, concern the claimed inability of 1990
notation to represent a negative integer. The committed `.abs` programs have
exactly the slots the variants need: P06a-1 requires `nk1 = xk2 = -3`,
P06b-2 requires `xk1 = -1` (and `nk2 = 7`), and P06c-2 requires
`nk1 = xk2 = -2`. Their tables and stage expressions do not themselves
establish that a signed integer literal is invalid. The allowed independent
README/program material establishes the notation choice and lack of arithmetic,
but does not specify the negative-literal grammar. The verifier reports a
parser rejection; repeating that claim would not independently verify it.
Running a parser or reading system grammar sources is outside this brief.
These verdicts express an evidence limit, not a finding that the refusals
are false. They do not affect the numeric-value checks of 1969 substitutions.

- `P06a-1` / `absys` / `P06a` / `programs/absys/absys/P06a.abs`.
- `P06a-1` / `absys-depth-first` / `P06a` / `programs/absys/absys-depth-first/P06a.abs`.
- `P06a-1` / `absys-wake-back` / `P06a` / `programs/absys/absys-wake-back/P06a.abs`.
- `P06b-2` / `absys` / `P06b` / `programs/absys/absys/P06b.abs`.
- `P06b-2` / `absys-depth-first` / `P06b` / `programs/absys/absys-depth-first/P06b.abs`.
- `P06b-2` / `absys-wake-back` / `P06b` / `programs/absys/absys-wake-back/P06b.abs`.
- `P06c-2` / `absys` / `P06c` / `programs/absys/absys/P06c.abs`.
- `P06c-2` / `absys-depth-first` / `P06c` / `programs/absys/absys-depth-first/P06c.abs`.
- `P06c-2` / `absys-wake-back` / `P06c` / `programs/absys/absys-wake-back/P06c.abs`.

## Scope and files read beyond the allowed portions

Two initial broad reads included more of the named harness README files than
this brief permits:

- `./harnesses/README.md`:
  all of section 11, including its preamble, points 1–5 and 7 and the
  following H-token paragraph, beyond the permitted point 6.
- `./harnesses/absys/README.md`:
  the full README, including operational, measurement, qualification and
  other sections beyond the constants block and value-encoding material.

These are the only reads beyond the permitted file portions. No other file
outside the stated source list or the designated output workspace was
intentionally opened or read. In particular no results, transcripts, other
system folders, admissibility rulings, system sources or web pages were read.
The first combined read-only command used the source clone as its working
directory; subsequent scripts ran in the designated output workspace. Nothing
in the clone was modified, and all extracted data, scripts and reports were
written under `variants/wave-1b/substitution-checks/absys`.

## Counts by status and verdict

| status | correct | wrong | unclear | total |
|---|---:|---:|---:|---:|
| substituted | 573 | 0 | 0 | 573 |
| cannot substitute | 384 | 0 | 9 | 393 |
| total | 957 | 0 | 9 | 966 |
