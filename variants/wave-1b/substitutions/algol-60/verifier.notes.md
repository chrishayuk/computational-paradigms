# Verifier notes: ALGOL 60, wave 1b

Clone at `1fce714`, not modified. The set `variants/wave-1b/variants-wave-1b.tar`
was checked against `variants/wave-1b/SHA256` (eed63996…b9b3, equal) and unpacked
into `set/`. It holds `0-NONCE`, `README.md`, `p01.md` … `p16.md`, `check.py` and a
`__pycache__/check.cpython-312.pyc` (in the tar as published; not used). `check.py`
was not read or run.

What was written: one constants file per (variant, configuration, program) under
`programs/<configuration>/<variant>/<program>.constants` (P16d-1 alone: one per
instance, below), `manifest.tsv`, this file, and `make.py`, the script that wrote
them from the table of substitutions in it (text only; it runs no program). No
program was copied or changed, and `check` was not run: the programs are unchanged.

## How the programs hold their constants

Each ALGOL 60 program reads its stage constants from a `.constants` file, every
line `k: values`, in the layout its `comment CONSTANTS` states
(`harnesses/algol-60/README.md`, 2.1). Report, x1 and x1sim share one layout: every
x1 and x1sim constants file is byte-identical to the report one, and every
`CONSTANTS` comment is the same text in all three (checked). So each variant's file
is the same in the three configurations, written once into each. Every written
file has exactly the stage tags of the program's own file, in the same order
(checked by `make.py`); only values change. Values are written as decimal
integers, negatives with `-`, as the harness passes them verbatim. Sequences are a
length and then the elements (length 0 for ⟨⟩).

Constants that the variants call vocabulary and do not vary, but that the programs
keep in their files (pick's facts `3 1 2 3` in P05, P10d and P11; P06e's closed
world; P08c's case 1 `0 0`), are kept as the original's.

## Per problem

- **P01.** a: `3: k`. b: stage 1 a, stage 2 b, as sequences (P01b-2's s = ⟨⟩ is
  `2: 0`). c: a of x = a ++ x.
- **P02.** One variant serves P02a, the six P02b orders and P02c. A of R1 is c, and
  R3's u + B = C is `a b` = `B C`. P02a: `1: A`, `3: B C`. P02b: the stage that
  poses R1 gets `A`, the stage that poses R3 gets `B C`, per instance (as the
  author's ambiguity 1 asks). P02c: `1: A B C`.
- **P03.** The lengths first, then the elements, in the layout of each program.
- **P04.** a, b: `1: k`. c, e: the sequence, ᴀ as 1 and the integer 0 as 0.
  P04b-2 cannot be substituted (below).
- **P05.** pick's facts kept; the comparison and equation constants substituted.
- **P06.** a, c: `1: c` of not (x = c), `2: d` of x = d; b the other way round. d:
  L1 L2, s1, s2. e1, e2: the query's atom q (ꜱᴍɪᴛʜ 2, ᴄ101 101, ʙʀᴏᴡɴ 1, ᴄ301 301,
  the program's codes), then the closed world unchanged.
- **P07.** One stage each, in the layouts of the programs. P07a: c1 c2 c3 in the
  order written; one program serves the six instances, so six manifest lines per
  configuration.
- **P08.** a: `6:` the sequence s. c: `2:` the sequence of rev(s, b), `3: 0 0`
  unchanged.
- **P09.** a: B's sequence, the same file for P09a.AB and P09a.BA. b: c1 c2 c3.
  c, d: g. e: c1 of x = y + c1, c2 of y = x − c2.
- **P10.** The values of each stage, in its layout. b − 9 (P10a-2 stage 2, P10b-2
  stage 3) is written e = −9 of "b becomes b + e" (ambiguity 2).
- **P11.** pick's facts kept, then c, in each program's layout.
- **P12.** accept's facts, F then each fact as its length and atoms (ʟ 1, ʀ 2), at
  each n, with h = n/2; the same file for `.all` and `.any`; one per instance, as
  the author's ambiguity 14 asks. Facts are in the variant's order of
  presentation. P12b-2's fact ʀⁿ⁺¹ is written in full (length n + 1).
- **P13.** Cannot be substituted (below).
- **P14.** One variant serves a, b, c. a, c: a line for every stage, INC 1, READ 2;
  b: L and the five messages.
- **P15.** a1, a2: La a Lb b (P15a-2's ⟨⟩ as `0`). b, b2: L, the sequence, e. c:
  p q. d: r p per stage. P15c-1 and P15d-2 cannot be substituted (below).
- **P16.** d-1, d-2 substituted; everything else cannot be (below).

## Ambiguities, and the reading taken

1. **Atoms with no code, and an atom whose code is an integer.** The programs'
   encodings are those their `CONSTANTS` comments state. Where a variant uses an
   atom the stated encoding has no code for (ᴄ in P15c-1 and P15d-2: "A being 1 and
   B being 2", and the observe text prints "A is 1, B is 2"), or an atom where the
   block holds an integer (ᴀ in P04b-2), I took it that the encoding cannot
   represent it. Another reading: give ᴄ a fresh code (3), which the P15 programs
   would carry opaquely and print as `3`; and give ᴀ its P04 code 1 in P04b. I did
   not take it, since it extends the program's stated encoding, and for P04b it
   gives a file byte-identical to the original's, so the run could not be told
   from the original's (`x = 1`, the integer).
   **Both readings are kept for P15c-1 and P15d-2** (the coordinator's addition,
   made after the first pass). Their `cannot substitute` lines stay as they were.
   Under the alternative reading, the encoding of atoms as integer codes is
   extended to ᴄ = 3, with A = 1 and B = 2 as the program has them. The files are
   at `programs/<conf>/P15c-1-C3/P15c.constants` (`1: 2 3`, grant(ʙ, ᴄ, g)) and
   `programs/<conf>/P15d-2-C3/P15d.constants` (`1: 1 3`, `2: 1 2`, `3: 1 1`: ᴄ, ʙ
   and then ᴀ request). Each has its own manifest line, with the variant id
   unchanged and the status `substituted (alternative reading: C coded 3)`. The
   program would print ᴄ as `3`, and its observe text still says
   "A is 1, B is 2". P04b-2 has no alternative file: giving ᴀ its code 1 there
   would reproduce the original's file.
2. **b − e.** P10's programs hold "b becomes b + e"; b − 9 is the same relation as
   b + (−9), so e = −9. A reader who counts the operator as part of the stage's
   form would call these two cannot substitute.
3. **Constants that depend on n in a program serving several n (P16d-1).** P16d's
   one program and one constants file serve n = 100, 1000, 10000; P16d-1's stage 3,
   x_n = n − 1, has a different value at each. I wrote one file per instance,
   `programs/<conf>/P16d-1/P16d.n100.constants` (and n1000, n10000), named by
   instance id rather than by the program's file, since the harness takes any path
   in `ALGOL60_CONSTANTS`. Every other substituted file is named after the
   program's own `.constants`.
4. **P14's and P15d's stage kinds.** P14-V1/V2 move the READs to other stages, and
   P15d-1 makes stage 2 a release and stage 3 a request, where `stages.json`
   describes the original's kinds. Both programs take the kind from the constants
   (author's ambiguities 5 and 6), so these are substitutions of constants only. The
   harness's stages file is structure and is not mine to check.
5. **Representable but possibly untried values.** Empty sequences (length 0:
   P01b-2, P03a-1, P03a-2, P03b-2, P03e-2, P15a-2) and a zero for an atom-free
   sequence element (P04c-2, P04e-2) are in the programs' encodings, so they are
   substituted; what a program does with them (an array sized 0, for instance) is
   for the run, not for me.
6. **Programs with no constants file.** P04d, P04f, P06e3 and P08b have no
   variant, so they have no manifest line. P13e, P13f and P16d2 have variants but no
   constants file: cannot substitute.

## Every `cannot substitute`

| variant | programs | reason |
|---|---|---|
| P04b-2 | P04b (3 configurations) | x = ᴀ: the block holds k as an integer; P04b's encoding has no atom, and the P04 code of ᴀ, 1, is the integer 1 (ambiguity 1) |
| P13-V1, P13-V2 | P13a–P13d (4 n each) | range(m, m + n − 1, s): the block holds only k of range(k, n, s); the end is the instance's size n, from the instance line, so substituting k alone poses another query |
| P13-V1, P13-V2 | P13e, P13f (4 n each) | no constants file: the start 1 and the end n are in the program and the instance line |
| P15c-1 | P15c | grant(ʙ, ᴄ, g): ᴄ has no code in the program's encoding (A 1, B 2) |
| P15d-2 | P15d | stage 1 ᴄ requests: ᴄ has no code (A 1, B 2, none 0) |
| P16a-1 | P16a (9 instances) | x_n = −3: the block holds k of x_j = k; j = ⌈n/2⌉ is computed in the program |
| P16a-2 | P16a (9 instances) | x_1 = 17: the same |
| P16b-1, P16b-2 | P16b (3 n) | total = 0, total = 1: the block holds k of x1 = k; the program poses stage 3 on x1 |
| P16c-1 | P16c (3 n) | x_n = 0, y_n = −5: the block holds k of x1 = k and of y1 = k; the unknowns are fixed in the program |
| P16c-2 | P16c (3 n) | stage 3 y_j = 0 (j = n/2): the block holds only k of y1 = k; stage 2 (x1 = −9) would fit, but a partial substitution is not the variant |
| P16d2-1, P16d2-2 | P16d2 (3 n) | no constants file: x_n = x_1 is in the program, so x_n = y_n and x_n = x_2 cannot be substituted |

Each is in all three configurations. None was repaired.

## Files read outside the brief's list

None. Read: `variants/README.md`; `harnesses/README.md` (section 11 and its file
table), `harnesses/stages.json`, `harnesses/algol-60/README.md` and the constants
parsing of `harnesses/algol-60/run`; `systems/algol-60/README.md` (to Values);
the problem files of P01, P02 and P05–P15 (P11 its first part; P03, P04 and P16
not read, their variant files sufficing with the programs);
`programs/algol-60/README.md` (the layout, constants, ambiguity and design
sections of all four batches); the `.constants` files and `CONSTANTS` comments of
every program, and parts of P04b, P10a, P10b, P13a, P13e, P13f, P15c, P15d,
P16a–P16d (report). In the unpacked set: `README.md` and `p01.md`–`p16.md`.
`README.md`, `SPECIFICATION.md`, `PROTOCOL.md` and `AMENDMENTS.md` were not needed
and were not read.

## Counts

- Variants: 121 (108 with at least one substitution; 13 with none: P04b-2,
  P13-V1, P13-V2, P15c-1, P15d-2, P16a-1, P16a-2, P16b-1, P16b-2, P16c-1, P16c-2,
  P16d2-1, P16d2-2).
- Programs: 291 in the manifest (97 per configuration × 3); 261 with at least one
  substitution, 39 with a `cannot substitute`. Not in the manifest, having no
  variant: P04d, P04f, P06e3, P08b (12 programs).
- Constants files written: 549 (543, plus 6 for the alternative reading).
- Manifest lines: 846, of which **579 `substituted`**, **261 `cannot
  substitute`** and **6 `substituted (alternative reading: C coded 3)`**
  (P15c-1 and P15d-2, three configurations each).
