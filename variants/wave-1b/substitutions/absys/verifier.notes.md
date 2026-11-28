# Verifier notes: Absys, wave 1b

Clone at `1fce714`. The set `variants/wave-1b/variants-wave-1b.tar` was
checked against `wave-1b/SHA256` (eed63996…9ed9b3, equal) and unpacked
into `set/`. Nothing in the clone was modified. No program was run. The
only command that touched a program was the harness's `check`, run once
on each of the 450 substituted files, through the command the brief
names. All 450 report `0 error(s)`, exit 0, and no warnings (logs in
`checks/`).

What is here:

- `programs/<configuration>/<variant>/<path>`: the substituted copies;
- `manifest.tsv`: one line per (variant, configuration, program, instance);
- `substitute.py`: the script that wrote both. Each substitution replaces
  only the VALUE of a `NAME = VALUE` line between the block's markers. The
  script asserts that no other line changed, and that the indentation, the
  name, the `=` and the trailing comment (with its stage tag) are
  byte-identical. Comments that describe the original value (for example
  P12's `<R> (n = 12)` and P11's gelo text) are left as they were, as the
  brief requires;
- `run_checks.sh`, `files.txt`, `substitutions.json`, `checks/`: the
  check loop and its logs.

The three configurations have byte-identical programs (`diff -r`), so
every variant was given to every configuration in the same way.

## How each problem's variant maps onto the constants

The values are written in each program's own notation: 1969 lists `[a;b]`
and 1990 lists `[a, b]`, atoms quoted lower-case as the programs write
them (ᴀ `'a'`, ʙ `'b'`, ᴄ `'c'`, ʟ `'l'`, ʀ `'r'`), and P06e's atoms as
`'SMITH'`, `'C101'`, and so on.

- **P01**: a `zval`; b `left`, `sval`; c `pfx` as the members of the
  sequence without brackets, as the author's note (batch 1A, ambiguity 1)
  says: ⟨3,4⟩ is `3;4` and ⟨−2⟩ is `-2`.
- **P02**: R1's A is `r1sum`, R3's B is `r3add` and its C is `r3sum`. One
  substitution per program: P02a, P02b (which serves all 6 orders, so 6
  manifest lines) and P02c.
- **P03**: `ca`, `cb`, `cc`, `ra`, `rb` as the queries give them; ⟨⟩ is `[]`.
- **P04**: a and b use `xval` (P04b-2's ᴀ is `'a'`); c and e use `sq`.
  P04d and P04f have no variants, so they have no lines.
- **P05**: `gtk`, `nek`, `xeq2`, `xeq3`. pick's facts `pk1`–`pk3` are left
  unchanged, since the set does not vary them.
- **P06**: a–c use `nk1`/`xk2`/`xk1`/`nk2`. d uses `s1v` and `s2v`, in
  `P06d.abs` and in the named variant `variants/P06d.set.abs`. e1 and e2
  use only `who`; the facts are unchanged. P06e3 has no variants.
- **P07**: P07a's `r1sum`, `r2sum`, `r3val` go into all six files (the
  written order and the five other orders), one instance each. b–g use
  their named constants.
- **P08**: a `pfx` (⟨−8⟩ is `-8`, ⟨3,4⟩ is `3;4`); c `rs`, with case 1's
  `r1p` and `r1r` kept at `[]` (the variant's case 1 is rev(⟨⟩, ⟨⟩)), in
  `P08c.ab1` and `variants/P08c.redefine.ab1`. P08b has no variants.
- **P09**: a `ra`, in `P09a.ab1` (instances P09a.AB and P09a.BA) and in
  `variants/P09a.AB.or.ab1` and `P09a.BA.or.ab1` (one instance each).
  b `ak1`, `ak2`, `bk`, in `P09b.ab1` and `variants/P09b.or.ab1`. c `gk`
  (`gmax` = 5 unchanged, as vocabulary). d `gk`, with one instance P09d
  for both readings. e `ek1`, `ek2`.
- **P10**: `c1`, `c2`, `c3`, `dk`, as tagged; d uses `gtk`.
- **P11**: c and d use `nek`. a and b cannot substitute (below).
- **P12**: accept's facts per n, in each variant's order of presentation:
  `acc1` is the first fact and `acc2` the second (P12a), or `acc1` alone
  (P12b–d). Each file serves its `.all` and `.any` instances (2 lines).
- **P15**: a `ma`, `mb` (P15a1 and P15a2); b `bs` = ⟨k⟩ and `pk` = k
  (P15b and P15b2); c `ga`, `gb`.
- **P16d**: `dk2`, `dk3` per n (P16d-1's xₙ = n − 1 gives 99, 999, 9999).

## Ambiguities and the readings I took

1. **Negative integers in the 1969 notation.** The 1969 programs take
   `-13`, `[4;-1;9]`, `bv1 + -9`, `e = -1 * r` and similar, and `check`
   parses them with no error. I took that to mean they are integer
   literals. `check` does not show whether the system reads `-13` as one
   literal or as an expression; only a run can show that.
2. **P10a-2 and P10b-2, "b becomes b − 9".** The program's stage is
   `bv2 = bv1 + c2` (stages.json: "b becomes b + <k>"). I took the
   variant's constant to be −9 and wrote `c2 = -9`. This gives b + (−9),
   which equals b − 9, and changes nothing outside the block. The manifest
   notes it.
3. **P12a-1, which fact is acc1.** The variant lists ⟨⟩ first and then
   ʀʟⁿ⁻¹, so `acc1 = []` and `acc2` is ʀʟⁿ⁻¹. The original's acc1 was ⟨ʀ⟩
   and its acc2 ʟⁿ, so a mapping by shape would be the reverse. I mapped
   by order, as the set's README says ("in the original's presentation
   order").
4. **P11b-1 (x ≥ 1).** No fact of pick is below 1, so the block's encoding
   (`gelo`, "the one value of pick below k") has no value to give. A value
   outside pick's facts, such as 0, would make `not(x = gelo)` always true
   and so act like x ≥ 1. But that value would be my own choice, not the
   program's encoding of k, so I recorded the case as `cannot substitute`.
5. **Variants that do not fit the structure in `stages.json`** (P13, P14,
   P15d, P16a, b, c and d2). These variants change what a stage is about,
   not only its value: a different unknown, a different kind of message
   or request, or a different relation. `stages.json` fixes those as
   structure, and the programs write them in the stage text. I did not
   change the programs; I recorded each case as `cannot substitute`
   (below).

## Every `cannot substitute`, with its reason

| variant(s) | programs | reason |
|---|---|---|
| P06a-1, P06b-2, P06c-2 | P06a/b/c.abs | The value is negative (−3, −1, −2). The 1990 notation has no negative literal: a probe gave ``error: `-` is not in the notation``, and the notation has no arithmetic to form one. |
| P11a-1, P11a-2 | variants/P11a.ne.abs | The block holds `gelo`, the one fact of pick below k. With k = 3 two facts are below k (1 and 2); with k = 4 all three are. No single value encodes x ≥ k. |
| P11b-1, P11b-2 | variants/P11b.ne.abs | The same encoding. With k = 1 no fact is below k (ambiguity 4); with k = 3 two facts are. |
| P13-V1, P13-V2 | P13a–d.ab1 and variants/P13a–d.eq.ab1 | The variant poses range(m, m+n−1, s). The block holds only the start `rk`. The end is the parameter `n`, written in the stage text `range(rk, n, s)`. |
| P13-V1, P13-V2 | P13e.ab1, P13f.ab1 | There is no constants block. The start and end are in upto's definition and the stage text. |
| P14-V1, P14-V2 | P14a, P14b, P14c | The variant moves the READ messages (V1: stages 1, 5, 6; V2: stages 2, 3, 7). The block holds only the INC atoms; the READs are in the stage text at stages 3, 5 and 7. |
| P15d-1, P15d-2 | P15d.abs | The variant's stages are request, release, request (d-1) and request, request, request (d-2). The program's stages are request, request, release, written in the stage text; the block holds only the atoms. |
| P16a-1, P16a-2 | all 9 P16a files | The fact is on xₙ (−3) or x₁ (17). The program's stage 2 is x_{n/2} = xjk, with the unknown written in the stage text. |
| P16b-1, P16b-2 | P16b.n* | The variant's stage 3 is total = 0 or 1. The program's stage 3 is `x1 = bk`. |
| P16c-1, P16c-2 | P16c.n* | The program's stages are `x1 = ck2` and `y1 = ck3`. The variant gives xₙ and yₙ (c-1), or x₁ and y_{n/2} (c-2: y_{n/2} does not fit). |
| P16d2-1, P16d2-2 | P16d2.n* | There is no block. The variant replaces the relation xₙ = x₁ with xₙ = yₙ or xₙ = x₂. |

The sub-problems with no variant in the set (P04d, P04f, P06e3, P08b)
have no lines in the manifest.

## Files read outside the brief's list

- I read the brief itself, at `~/cp-roles/briefs/verifier-1b-absys.md`,
  because the task named it.
- At the start of the session the environment supplied the index of an
  auto-memory file under `~/.claude/projects/…`, two lines naming two
  entries. I did not open the files it points to.
- The tool that ran my commands saved three long outputs (the clone's
  `variants/README.md`, `harnesses/absys/README.md` and
  `programs/absys/README.md`, all on the list) to files under
  `~/.claude/projects/…/tool-results/`, and I read them back from there.
  They held nothing else.

Nothing else outside the list was read. I did not open `results/`,
`transcripts/`, `calibration/`, `reviews/`, any other system's folder, the
problem files beyond the P15 lines checked with grep, or the web. I did
not run the set's `check.py`.

## Counts

- Variants in the set: **121**, and every one has lines in the manifest.
- Programs: **327** of the repository's 339 (109 per configuration; those
  of P04d, P04f, P06e3 and P08b have no variant). Substituted files
  written: **450**, all passing `check`. (Variant, program) pairs: 450
  substituted and 213 cannot substitute.
- Manifest lines: **966**: **573 substituted** and **393 cannot
  substitute**.
