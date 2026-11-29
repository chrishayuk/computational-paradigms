# Verifier notes: Python, wave 1b

*Verifier for Python on the hidden variants of wave 1 (set `wave-1b`), working
from the clone at commit 1fce714 (`.`,
not modified). Only the constants blocks were substituted; nothing was run
but `harnesses/python/check`.*

## What was done

1. The set `variants/wave-1b/variants-wave-1b.tar` was checked against
   `variants/wave-1b/SHA256` (`eed63996…d9b3`, equal) and unpacked into
   `set/`. Its `__pycache__/check.cpython-312.pyc` is in the tar itself; I
   did not run `set/check.py`.
2. Programs: `programs/python/{core,stdlib-concurrency,extended}/`, 75 files
   each, all primary; the README says no named variant was written in any
   batch, and there is no `variants/` folder under `programs/python/`.
3. Every program's constants block (`CONSTANTS BEGIN` … `CONSTANTS END`) is
   byte-for-byte the same in the three configurations for each sub-problem,
   so one substituted block per (variant, sub-problem) was written
   (`tools/blocks/<variant>/<sub-problem>.block`, by `tools/make_blocks.sh`)
   and spliced into each configuration's program (`tools/splice.sh`).
4. `tools/splice.sh` checks, for every file written: that the original has
   exactly one block; that the new block has the original's shape (the same
   lines, stage tags and names in the same order, with only the values after
   `NAME = ` or a dict key `    n: ` differing); that everything outside the
   block is byte-identical to the original; and that the line count is
   unchanged. All 366 files passed. A further diff confirmed that every
   file differs from its original (no variant left a block unchanged).
5. `harnesses/python/check CONFIGURATION /out/<file>` was run on each of the
   366 files, in the image, as the brief gives it (`check/results.tsv`, one
   log per file in `check/`).
6. `manifest.tsv` was written by `tools/manifest.sh` from
   `tools/variants.tsv` (the 121 variant ids and the sub-problems each
   serves; the list was checked against every id in `set/p*.md`) and
   `tools/instances.tsv` (the instance ids of `harnesses/stages.json`, read
   with `jq`).

Layout: `programs/<configuration>/<variant>/<sub-problem>.py` (no program
had a `variants/` path).

## How each problem's variant was read onto the constants

Encodings are the programs' own (`harnesses/python/README.md` 3.1, and
`programs/python/README.md`): integers as ints, sequences as tuples
(`()`, `(3,)`, `(1, 2)`), atoms as lowercase Python strings (`"a"`,
`"brown"`, `"c101"`, `"inc"`), READ(r) as `("read", "r1")`.

- **P01.** a: `Z_VALUE` (stage 3). b: `PREFIX` (stage 1), `S_VALUE`
  (stage 2). c: `PREFIX` (x = <seq> ++ x).
- **P02.** One variant serves P02a, P02b (six orders) and P02c: A →
  `R1_SUM`, B → `R3_ADDEND`, C → `R3_SUM`. P02b's block repeats the three
  names under every stage (the author's note 2 asks for the same values
  under all three); I gave the same values under each.
- **P03.** a: `FIRST`, `SECOND`; b: `WHOLE`; c: `FIRST`, `WHOLE`; d:
  `SECOND`, `WHOLE`; e: `FORWARDS`; f: `BACKWARDS`.
- **P04.** a, b: `X_VALUE`; c, e: `SEQUENCE`. No variants for d, f.
- **P05.** `PICK_FACTS` kept (1, 2, 3) (vocabulary, not varied); a:
  `GREATER_THAN`, `DIFFERENT_FROM`; b: `GREATER_THAN`; c: `EQUAL_TO` under
  stage 2 and stage 3 with each stage's value.
- **P06.** a, c: `NOT_EQUAL_TO` (stage 1), `EQUAL_TO` (stage 2); b:
  `EQUAL_TO` (stage 1), `NOT_EQUAL_TO` (stage 2); d: `FIRST`, `SECOND`; e1,
  e2: `QUERY_STUDENT` only, the closed-world facts (`STUDENT_FACTS`,
  `MATHS_FACTS`, `TAKES_FACTS`) kept, as the set says they are vocabulary.
  No variants for e3.
- **P07.** a: `SUM_XYZ`, `SUM_YZ`, `Z_VALUE` (all six orders are instances);
  b: `SUM`, `DIFFERENCE`; c: `SUM`; d, e: `U_VALUE`, `V_VALUE`; f:
  `FIRST_SUM`, `SECOND_SUM`; g: `SQUARE`.
- **P08.** a: `PREFIX` (stage 6, b = <seq> ++ c); c: `FORWARDS` (stage 2),
  `CASE1_FIRST`, `CASE1_SECOND` kept `()` (both variants keep rev(⟨⟩, ⟨⟩)).
  No variants for b.
- **P09.** a: `REV_INPUT` (both spawn orders); b: `A_FIRST`, `A_SECOND`,
  `B_VALUE`; c: `GEN_FROM`, with `GEN_LAST` kept 5 (the set: gen's bound is
  vocabulary); d: `GENU_FROM` (one program and one instance serve both
  readings); e: `X_ADDEND` (x = y + k), `Y_SUBTRAHEND` (y = x − k).
- **P10.** a: `B_FIRST`, `B_ADDEND`, `B_THIRD`; b: `D_FACTOR` and the
  same three; c: `B_FIRST`, `D_FACTOR`, `B_ADDEND`, `B_THIRD`; d:
  `GREATER_THAN`, `PICK_FACTS` kept.
- **P11.** `PICK_FACTS` kept; a, b: `AT_LEAST`; c, d: `DIFFERENT_FROM`
  (stage 2 in c, stage 3 in d).
- **P12.** `ACCEPT_FACTS`, a dict from n (8, 12, 16) to the facts, each
  written out for its n, the facts in the order the variant lists them,
  ⟨⟩ as `()`. One file serves the six instances (n × answer mode).
- **P13.** cannot substitute (below).
- **P14.** One variant serves P14a, P14b, P14c. P14a/P14c: `MESSAGE` under
  each stage, the message of that stage (`"inc"` or `("read", "rK")`, reads
  numbered in arrival order); P14b: `MESSAGES`, the five messages of
  P14a's stages in order.
- **P15.** a-k serves P15a1 and P15a2: `FIRST`, `SECOND`. b-k serves P15b
  and P15b2: `OTHER` (the finite sequence merged with z), `SOUGHT` (the
  element position looks for). c: `FIRST`, `SECOND` (grant's two atoms).
  d: cannot substitute (below).
- **P16.** Only P16d-2 substituted: `X_FIRST` = 4 (x₁, stage 2), `X_LAST` =
  3 (xₙ, stage 3), for every n. All others cannot (below).

## Ambiguities, and the reading taken

1. **"b becomes b − 9"** (P10a-2, P10b-2): the programs encode the relative
   step as `b + B_ADDEND` (stages.json: "b becomes b + <k>"); I took
   `B_ADDEND = -9`.
2. **P04b-2's atom at a `<k>` placeholder.** stages.json writes P04b as
   `x = <k>`, an integer placeholder; the variant gives ᴀ. The block's
   literal can hold it in the programs' atom encoding (`"a"`, as P04c's
   `SEQUENCE` and the README's "Atoms are Python strings"), so I
   substituted `X_VALUE = "a"`. Whether the programs treat it as an atom is
   for the runs, not for me.
3. **P06e1-2 and P06e2-2** query nonmajor with a course (ᴄ101, ᴄ301), not a
   student; `QUERY_STUDENT = "c101"` / `"c301"`, the programs' encoding of
   those atoms in `MATHS_FACTS`.
4. **P14: reads at other stages than stages.json's.** stages.json writes
   P14a's stages 3 and 5 (and P14c's 7) as READ, the others as `<atom>`;
   both variants move the reads (V1: stages 1, 5, 6; V2: stages 2, 3, 7).
   The programs hold every stage's message in the block (README batch 1D,
   ambiguity 5) and act on whatever message a stage carries, so the block
   takes the variant without other change. What stages.json's queries
   expect at each stage is the harness's variant setting, not the
   program's; I note it here because it may matter there.
5. **P15b's `SOUGHT`.** In both variants the sought element equals the
   element of the finite sequence (−6, 0), as in the original (9, 9); I
   substituted both.
6. **P12b-2** (ʀⁿ⁺¹, longer than any candidate) is representable as facts
   and was substituted.
7. **Which constants to leave.** Where a block holds a constant that the
   set calls vocabulary (`PICK_FACTS`, P06e's facts, `GEN_LAST`,
   `CASE1_FIRST`/`CASE1_SECOND`), its value was kept as in the original.

## Cannot substitute

Every case below is left unchanged and recorded in the manifest, in all
three configurations, for every instance. The common cause in P13 and P16
is that the variant changes something the block does not hold: which
unknown a fact is about, the end of a range, or a value that depends on n
(the block has one literal for every n).

- **P13-V1** (m = −7, all of P13a–f): the variant poses range(m, m + n − 1,
  s), moving the end with the start. The programs' blocks hold only
  `START`; the end is n, from `s.params["n"]`, in the program text
  (`range_(START, n)`; P13e/f `range(START, n + 1)`). Substituting `START`
  alone would pose range(−7, n, s), with n + 8 elements, not the variant.
- **P13-V2** (m = −n): the start depends on n, and the block holds one
  `START` for every n; and the end (−1) is not in the block either.
- **P15d-1**: stage 2 is a release and stage 3 a request; the programs (and
  stages.json) have stage 2 a request and stage 3 a release, and the block
  holds only who acts (`REQUESTER`, `RELEASER`).
- **P15d-2**: stage 3 is a request (ᴀ requests); the programs' stage 3 is a
  release.
- **P16a-1** (xₙ = −3) and **P16a-2** (x₁ = 17): the programs pose x_j =
  `VALUE` with j = ⌈n/2⌉ in the text (stages.json: "x_j = <k>, where j =
  ceil(n/2)"); the block holds the value, not the unknown.
- **P16b-1** (total = 0) and **P16b-2** (total = 1): the programs' stage 3,
  like stages.json's and the problem file's (line 58, x₁ = 0), is x₁ =
  `VALUE`. Substituting `VALUE` would pose x₁ = 0 (the original) or x₁ = 1,
  not a fact about total.
- **P16c-1** (xₙ = 0, yₙ = −5): the programs pose x₁ = `X_FIRST`, y₁ =
  `Y_FIRST`.
- **P16c-2** (x₁ = −9, y_j = 0 with j = n/2): stage 2 fits, stage 3 does
  not (y₁ in the program); a variant is not substituted in part.
- **P16d-1**: first recorded here as cannot substitute (xₙ = n − 1 depends
  on n, and one `X_LAST` serves every n). **Corrected, see below: now
  substituted per instance.**
- **P16d2-1** (xₙ = yₙ) and **P16d2-2** (xₙ = x₂): the programs have no
  constants block (stages.json gives P16d2 none: "x_n = x_1"); the
  variants change the relation, which is program text.

These are findings about the set as much as about the programs: the P16
variants (except P16d-2), P13's moved end and P15d's reordered events all
vary something stages.json fixes as structure rather than as a `<k>` or
`<atom>` placeholder, so any program written to stages.json's placeholders
would meet the same limit. I report them; I did not repair them.

## Files read, and conduct

- Read, all within the brief's list: `variants/README.md`; the unpacked
  set (`set/README.md`, `set/p01.md` … `p16.md`; not `check.py`);
  `harnesses/python/README.md`; `harnesses/stages.json` (through `jq` and
  `grep`, structure and stage descriptions); `programs/python/README.md`;
  the constants blocks of every program, and, by `grep`/`sed`, the lines of
  some programs that use their constants (P04b, P09e, P10, P07a, P08a/c,
  P13a/e, P14a/b, P15d, P16a–d2), to see what each block's names mean. I did
  not read `problems/` beyond a `grep` of `problems/16-shared-information.md`
  for its stages, nor `README.md`, `SPECIFICATION.md`, `PROTOCOL.md`,
  `AMENDMENTS.md`, `systems/python/`, `harnesses/README.md`.
- **Outside the list:** (1) the brief itself, at
  `~/cp-roles/briefs/verifier-1b-python.md`, which my
  caller told me to read; (2) one long output of my own `cat` of
  `harnesses/python/README.md` was saved by the tool under
  `~/.claude/projects/.../tool-results/`, and I read it there; its content
  was only that allowed file; (3) the session put my user-level memory index
  (`~/.claude/.../memory/MEMORY.md`, two lines about another project) into
  my context unasked. Nothing else under `~/.claude`, `~/cp-roles` (other
  than the brief, the clone and this folder), `~/cp-private`, `~/.codex`,
  `~/chris-source` or the web was opened.
- **Writes outside this folder, removed:** one `awk` redirect of mine wrote
  an empty scratch file `/tmp/x_core` (deleted at once); two lists of
  variant ids (mine and the set's, to compare them) were written to the
  session's scratchpad directory and deleted after the comparison.
- **Commands:** read-only `cat`, `sed`, `grep`, `awk`, `jq`, `diff`, `cmp`,
  `od`, `tar`, `shasum`; my own shell scripts in `tools/`; and the image's
  `harnesses/python/check`. One attempt to run a small Python script of my
  own on the host (to list instances from `stages.json`) was refused by the
  permission system and did not run; I used `jq` instead. No program, or
  fragment of one, was executed.

## Correction after an independent check: P16d-1 (29 November 2026)

At the coordinator's instruction, after an independent check found that
one substitution per instance is possible with no change to the code,
P16d-1 is now substituted **per instance**. For each configuration and each
of P16d's instances (n = 100, 1000, 10000) a separate copy was written at
`programs/<configuration>/P16d-1/<instance id>/P16d.py`, with `X_FIRST = 0`
and `X_LAST = n − 1` (99, 999, 9999), constants only, by
`tools/p16d1_per_instance.sh` (the same checks as `tools/splice.sh`: the same
block shape, everything outside the block byte-identical, the same line
count). `harnesses/python/check` found no errors in all 9. The manifest's 9
P16d-1 lines now read `substituted`, with these paths. This departs from
the brief's "one substitution per program" for this one variant only.
The same per-instance approach was not applied to any other variant.

## Counts

- **Variants:** 121 in the set. 109 substituted, for every sub-problem they
  serve (P16d-1 per instance). 12 cannot be substituted: P13-V1, P13-V2,
  P15d-1, P15d-2, P16a-1, P16a-2, P16b-1, P16b-2, P16c-1, P16c-2, P16d2-1,
  P16d2-2.
- **Programs:** 225 in the repository (75 per configuration), of which 213
  belong to a sub-problem with variants (all but P04d, P04f, P06e3, P08b).
  375 substituted files were written: 366 one per variant and sub-problem
  (122 per configuration), and 9 for P16d-1, one per instance (3 per
  configuration). `harnesses/python/check` found no errors in any of them
  (375 of 375).
- **Manifest:** 840 lines plus the header: **582 `substituted`** (194 per
  configuration) and **258 `cannot substitute`** (86 per configuration).
