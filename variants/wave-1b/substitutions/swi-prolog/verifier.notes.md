# Verifier notes: SWI-Prolog, wave 1b

Clone at commit 1fce714, left unchanged. The set was unpacked into `set/`
(`tar -xf variants/wave-1b/variants-wave-1b.tar -C .../set`). I read its
`README.md` and `p01.md` … `p16.md`. I did not read or run `check.py`. The
`__pycache__/` folder in `set/` came out of the tar. I ran no program.

Tools I wrote, all in this folder: `tools/blocks.py` (prints each program's
CONSTANTS block, grouped across configurations), `tools/uses.py` (prints the
lines that read each block entry), `tools/substitute.py` (writes the copies
and `manifest.tsv`), `tools/check-all.sh` (runs the harness `check` on every
copy). The `check` output is in `check/`, one log per copy, and the exit
codes are in `check/exit-codes.tsv`.

## Method

The CONSTANTS blocks are the same text in all five configurations, for every
file (`tools/blocks.txt`). Only the code that reads them differs, for example
`X > K` against `X #> K`. For each variant I listed the new value of every
block entry the variant changes, in the program's own encoding
(harnesses/swi-prolog/README.md 2.5; programs/swi-prolog/README.md):

- integers are written as Prolog integers (`-13`);
- sequences are written as lists (`[7, -2]`, `[]`);
- atoms are lower case (ᴀ is `a`, ʙ is `b`, ᴄ is `c`, ꜱᴍɪᴛʜ is `smith`, ᴄ101 is `c101`);
- P12's ʟ and ʀ are `l` and `r`.

`substitute.py` replaces only the lines of those entries. Each entry is
found by its functor, or by its functor and stage or n tag (P10, P12). The
script asserts that every intended entry was found and that nothing else
changed. A second pass then compared every copy with its source, line by
line. Each copy has the same number of lines as its source, and every
difference is an entry line inside the block (0 other differences). Comments,
stage tags, blank lines and the order of entries are kept.

A copy is written to `programs/<configuration>/<variant>/<file>`. No program
of SWI-Prolog lives in a `variants/` folder. Named variants (`P01c-occurs-check`,
`P08a/P08c-unknown-fail`, `P15c-once`, session's `P14a/P14c-engine`) are
files beside the primary, and each gets its own copy or its own
`cannot substitute` line.

## How each problem's variant maps onto the constants

- **P01**:
  - a: `z_value`;
  - b: `conc_first` (stage 1) and `s_value` (stage 2);
  - c: `prefix`, in both P01c files.
- **P02**: A is `r1_sum`, B is `r3_addend`, C is `r3_sum`. One copy per file:
  P02a, the six P02b order files and P02c. Each P02b file has its own block
  order, and the entries stay where they are. Each P02b file serves exactly
  one instance, its own order.
- **P03**: `conc_first`, `conc_second`, `conc_whole`, `rev_first` and `rev_second`, as each query names them.
- **P04** (a, b, e, c): `alternative_value` and `alist_argument`. P04b-2's
  value ᴀ is the atom `a`, the atom alist's definition uses.
- **P05**: `greater_than`, `not_equal_to`, `first_value` and `second_value`. The pick facts are in the block but are vocabulary, so they are left unchanged.
- **P06**:
  - a–c: `negated_value` and `value`;
  - d: `setdiff_first` and `setdiff_second`;
  - e1 and e2: only `queried(...)`. The closed-world facts in the block are left unchanged.
- **P07**: `sum_xyz`, `sum_yz`, `z_value`, `sum_xy`, `difference_xy`, `u_value`, `v_value`, `first_sum`, `second_sum` and `square`.
  P07a has one program for its six orders (`h_param(order, …)`), so each P07a
  copy has six manifest lines.
- **P08**:
  - a: `b_prefix` (stage 6);
  - c: `rev_argument`. `rev_case_1([], [])` is unchanged, as the variants state.
  - Both files of each sub-problem get the substitution.
- **P09**:
  - a: `rev_first`, with two instances (AB and BA);
  - b: `a_first_value`, `a_second_value` and `b_value`;
  - c: `gen_start`. gen's bound 5 is in the code and is not varied;
  - d: `genu_start`. This is one instance; both readings are judged from the same run;
  - e: `x_is_y_plus(K1)` (x = y + K1) and `y_is_x_minus(K2)` (y = x − K2).
- **P10**: the tagged entries `b_becomes(S, V)`, `b_becomes_b_plus(S, K)`,
  `d_equals_times_b(S, K)` and `d_becomes_times_b(S, K)`. P10d uses `greater_than`.
- **P11**: `at_least` and `not_equal_to`. The pick facts are unchanged.
- **P12**: `accept_fact(N, S)`, written literally for n = 8, 12 and 16 with
  h = n/2. The number of facts per n matches the original block in every
  variant (a: 2; b, c, d: 1). Each copy has six lines (three n values, both
  answer modes).
- **P15**:
  - a: `merge_first` and `merge_second`, in both P15a1 and P15a2;
  - b: `merge_second` and `position_of` in P15b, and `merge_first` and `position_of` in P15b2;
  - c: `first_request` and `second_request`, in P15c and P15c-once.
- **P16d-2**: `x1_value(4)` and `xn_value(3)`, with three instances.

## Ambiguities and the readings taken

1. **"b becomes b − 9"** (P10a-2 stage 2, P10b-2 stage 3) is encoded as
   `b_becomes_b_plus(_, -9)`. The program notes say the form is
   "b becomes b + k" with only k a constant, and b − 9 = b + (−9), so
   `V is B0 + -9` computes the variant's value. A reader who takes the minus
   sign as a change of the relation's form would class these two variants
   `cannot substitute`.
2. **"d = −1 · b"** (P10b-2) is encoded as `d_equals_times_b(1, -1)`. The form is unchanged.
3. **P12a-1's ⟨⟩** is encoded as `accept_fact(N, [])`. `choice/2`'s first clause produces `[]`.
   Within each n, the facts are in the order the variant lists them. This
   cannot change the answers: `member/2` is called with S already bound, and at most one fact matches it.
4. **Block entries that are vocabulary** are left unchanged, because the
   variants state they are not varied: the pick facts (P05, P10d, P11), P06e's
   closed world and P08c's `rev_case_1`.
5. **P13e and P13f.** The variant names their native task's start m, so it
   applies to them. They are recorded as `cannot substitute`, for the same reason as P13a–d (below).
6. **P16c-2.** Its stage 2 (x₁ = −9) would fit `x1_value`, but its stage 3
   does not. A part-substitution would pose a different problem, so the
   program is recorded as `cannot substitute` and left unchanged.
7. **P16d-1 (correction after the independent check).** At first I recorded
   P16d-1 as `cannot substitute`, because its stage 3 value xₙ = n − 1 depends
   on n. An independent check found that one copy per instance needs no code
   change, and the coordinator asked for it. For each P16d program and each
   instance there is now a copy at
   `programs/<configuration>/P16d-1/<instance id>/P16d.pl`. Stage 2 keeps
   `x1_value(0)`, the variant's value, and stage 3 has `xn_value(99)`,
   `xn_value(999)` or `xn_value(9999)`. That makes 15 copies. Each differs
   from its source in that one line, and `check` exited 0 on each with no
   errors and no warnings. The 15 manifest lines for P16d-1 are now
   `substituted`, with these paths. This departs from the brief's "one
   substitution per program": P16d-1 is the only variant with one
   substitution per instance.

## cannot substitute (each recorded in the manifest, nothing repaired)

- **P13-V1 and P13-V2**: every P13a–f program, in every configuration, at every n.
  The block holds only `range_start(K)`. The end of the range is n, taken from
  `h_param(n, N)` in the code (`range(K, N, S)` and `numlist(K, N, S)`), so the
  variant's range(m, m + n − 1, s) cannot be posed from the block alone:
  `range_start(m)` would give m … n. For V2, m = −n also depends on n.
- **P14-V1 and P14-V2**: P14a, P14b, P14c and session's P14a-engine and
  P14c-engine. The block holds only the ɪɴᴄ messages, at stages (or
  positions) 1, 2, 4 and 6. The READs are code: stages 3, 5 and 7, and
  positions 3 and 5 of P14b's `run/2` list. The variants move the reads, so
  the order of messages cannot be expressed in the block.
- **P15d-1 and P15d-2**: the kind of each stage is in the code (stages 1 and 2
  request, stage 3 release). The block names only who acts. In d-1, stage 2
  is a release and stage 3 a request. In d-2, stage 3 is a request.
- **P16a-1 and P16a-2**: the block holds only the value given to x_j, and
  j = (n + 1) // 2 is computed in the code. The variants' facts are on xₙ and on x₁.
- **P16b-1 and P16b-2**: the block holds `x1_value`, for stage 3's x₁ = K. The
  variants' stage 3 is a fact on total (total = 0, total = 1).
- **P16c-1**: the block gives x₁ and y₁, positions fixed in the code. The variant's facts are on xₙ and yₙ.
- **P16c-2**: stage 3 is y_j = 0 with j = n/2, and the block gives y₁ (see ambiguity 6).
- **P16d-1**: was listed here at first and is now withdrawn: it is
  substituted per instance (ambiguity 7).
- **P16d2-1 and P16d2-2**: the program has no CONSTANTS block. Its last stage
  (xₙ = x₁) is code, and the variants replace it with xₙ = yₙ and xₙ = x₂.

## Files read outside the brief's list

- The brief itself, `~/cp-roles/briefs/verifier-1b-swi-prolog.md`, which my caller told me to read.
- My session context was given the owner's auto-memory index
  (`~/.claude/projects/.../memory/MEMORY.md`, two one-line entries) before I
  started. I did not open it or any file it names.
- One `cat` of `harnesses/swi-prolog/README.md` and
  `programs/swi-prolog/README.md`, both allowed files, was too long for my
  output. The tool saved it under `~/.claude/projects/.../tool-results/`. I
  did not read that copy; I read the two files from the clone instead.
- Nothing else. From the clone I read only the allowed files:
  - README, SPECIFICATION, PROTOCOL and AMENDMENTS are on the allowed list, but I did not need them;
  - `problems/16-shared-information.md`, by grep;
  - `variants/README.md`;
  - `harnesses/stages.json`;
  - `harnesses/swi-prolog/README.md` and `check`;
  - `programs/swi-prolog/`.

## check

`check` ran on all 710 copies (695, plus the 15 P16d-1 copies of the
correction). Every one exited 0 with "check: no errors". It warned on 40
copies only, all of P08a and P08c (both files, every configuration). In each,
stage/3 calls `rev/2` (and in P08a `conc/3`), which nothing defines until a
later stage asserts it. The program author's notes expect this warning
(programs/swi-prolog/README.md, 1B ambiguity 8). It does not come from the
substitution. The exit codes are in `check/exit-codes.tsv`.

## Counts

These counts are after the P16d-1 correction.

- variants: 121, all in the manifest. 107 are substituted in full, and 14
  have `cannot substitute` lines (P13-V1/V2, P14-V1/V2, P15d-1/2, P16a-1/2,
  P16b-1/2, P16c-1/2, P16d2-1/2).
- programs: 427 in `programs/swi-prolog` and 402 served by some variant. The
  other 25 are P04d, P04f, P06e3, P08b and P08b-unknown-fail in five
  configurations, which have no variant.
  - 330 programs have at least one substitution and 72 at least one `cannot substitute`.
  - Copies written: 710 (695 one per variant and program, and 15 one per
    P16d-1 instance). 144 (variant, program) pairs are `cannot substitute`.
- manifest lines: 1,444 (header not counted):
  - substituted: 980;
  - cannot substitute: 464.
    - P13: 240;
    - P16a: 90;
    - P16b, P16c and P16d2: 90;
    - P14: 34;
    - P15d: 10.
