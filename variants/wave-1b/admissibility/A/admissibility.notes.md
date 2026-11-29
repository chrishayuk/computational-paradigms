# Admissibility of wave-1b, ruler A: notes

I ruled from the contract only: README.md, SPECIFICATION.md, PROTOCOL.md,
AMENDMENTS.md, METRICS.md, `problems/`, harnesses/README.md,
harnesses/stages.json, harnesses/QUESTIONS.md, variants/README.md, and the
unpacked set in `set/` (its README.md and p01.md–p16.md). I did not open
`set/check.py` or run it. The table is `admissibility.tsv`, one line per
(variant, sub-problem), 145 lines. `make_tsv.py` writes it.

## How I read the contract

- **Constant**: whatever stages.json writes as a placeholder (`<k>`,
  `<atom>`, `<seq>`, `<facts>`). The stages.json `about` and QUESTIONS.md
  Q1 call these "every constant of the stage information".
- **Structure**: everything else in a stage's description. That covers the
  kind of stage or message, which unknown a stage constrains, the relation
  it states, and the structural numbers Q1 keeps (n, j = ⌈n/2⌉, m = n/4).
- **Outcome classes and a sub-problem's purpose are not structure.**
  PROTOCOL.md rule 6 says other constants "can make a finite outcome
  infinite, or a consistent stage inconsistent", and that a variant's
  outcomes "need not have the same classes as the original's". So a
  variant that loses what a title describes is still admissible when only
  placeholders change. Examples are P09b-1 ("Isolation from failure" with
  no failure), P05c-1, P07f-2, P15b-2 (fairness no longer needed),
  P16d-2 and all of P12. I applied this the same way in every problem.
- **The length of a `<seq>` is part of the constant.** stages.json defines
  `<seq>` as "a sequence of values", and ⟨⟩ is one of them
  (SPECIFICATION.md, Values).

## Rulings I found hard

1. **P13-V1, P13-V2 on P13a–d: structural.** stages.json gives
   `range(<k>, n, s)`, so only the start is a placeholder. The second
   argument is the size n, and stages.json `about` and Q1 say sizes are
   structure and are not varied. The variants move the end to m + n − 1
   (n − 8, or −1) so that the sequence keeps n elements. That changes the
   second argument, which is not a placeholder. A substitution of the
   placeholder alone would be `range(−7, n, s)`. The counter-reading,
   which I reject but record, is the custodian's: "size" means the number
   of elements, which the variant keeps, and the end equals n only because
   the start is 1. Nothing in the contract defines n as a count rather
   than the argument written. Problem 13 line 71 makes n the value passed
   in that place.
2. **P13-V1, P13-V2 on P13e/f: ambiguous.**
   - Structure reading: stages.json gives P13e/f, "native: build the
     sequence of n integers …", no placeholder at all. Problem 13 lines
     16–18 and 79–80 fix ⟨1, …, n⟩ as what must be built.
   - Constant reading: harnesses/README.md 11.6 and variants/README.md
     name P04d, P04f and P08b as the only sub-problems with no constant,
     so P13e/f must have one, which can only be the start they share with
     P13a. "n integers" keeps the count n, which the variant keeps.
   - For V2 only, the start −n is also a value that depends on n (item 5).
3. **P12 (all eight): admissible.**
   - Constant reading: stages.json writes each sub-problem's accept as
     `<facts>`, and its P12 note says "the facts depend on n, and the
     program holds them". So both the facts and their dependence on n are
     the constant. Problem 12 gives accept per query in the table at lines
     34–39, unlike pick or Clark's world, which sit in Vocabulary and which
     the custodian rightly left alone. Line 41 calls the positions "for
     reference only, and not as valid outcomes".
   - Structure reading, which I reject: problem 12 lines 5–7 say
     "solutions placed at chosen depths and positions", the accept table
     has a "where they lie" column, and stages.json's titles ("one
     solution, last in both orders", …) describe placements. None of the
     eight variants keeps its sub-problem's placement.
   - I treat placement as an outcome class under rule 6, as for every
     other problem. A ruler who counts placement as structure would make
     all eight structural. A ruler who sees two texts in conflict would
     make them ambiguous.
   - Domain for P12b-2 (ʀⁿ⁺¹): no domain is stated for accept's facts.
     Only choice's candidates are bounded by n, so the value is within.
4. **P14-V1, P14-V2 (P14a, b, c): structural and outside the domain.**
   stages.json writes the INC stages as `message <atom>`, but writes the
   READ stages as `message READ(r1)`, `READ(r2)` and `READ(r3)`, with no
   placeholder. The variants move READs into `<atom>` stages and INCs into
   READ stages, which changes which message a stage carries and which
   unknown it decides. READ(r) is not an atom, so it lies outside the
   `<atom>` domain. The set README calls "which message arrives at which
   stage" a constant. The contract does not.
5. **A value that depends on n (P13-V2's start −n, P16d-1's xₙ = n − 1):
   ambiguous.**
   - Constant reading: at each instance the value is an integer `<k>`.
     Rule 6 and harnesses/README.md 11.6 ask only that the constants sit
     in one replaceable place, not that they be the same at every n.
   - Structure reading: stages.json grants dependence on n only to P12's
     facts. Q1 classes numbers derived from n (j = ⌈n/2⌉, m = n/4) as
     "structural numbers fixed by the problem rather than by its
     constants". harnesses/README.md 11.3 has n come from the harness, with
     the program holding "everything else".
   - This decides P16d-1 (ambiguous). P13-V2 is already structural on
     P13a–d.
6. **P10a-2, P10b-2 ("b becomes b − 9"): ambiguous.**
   - Constant reading: stages.json writes `b becomes b + <k>`, and
     b − 9 = b + (−9), an integer `<k>` with the same valid outcomes.
   - Structure reading: the variant writes a different primitive, and
     SPECIFICATION.md (Arithmetic) lists + and − as separate relations.
     The custodian describes it as "the relative step subtracts", and
     "the relation a stage states" is structure.
   - I lean to the constant reading. The variant's text is a change of
     operator, so it stays ambiguous.
7. **P04b-2 (x = ᴀ for `<k>`): ambiguous, domain within.**
   - Structure reading: stages.json types the placeholder as `<k>`, "an
     integer", so the kind of constant is fixed.
   - Constant reading: problem 04 gives x no domain, SPECIFICATION.md says
     "an unknown ranges over all values", and ᴀ is one of the problem's
     atoms.
   - I put the type question in the element's ruling, not in the domain.
     The problem file states no domain, so the domain column says within.
8. **P16 (a-1, a-2, b-1, b-2, c-1, c-2, d2-1, d2-2): structural.** Each
   changes which unknown a stage constrains: x_j → xₙ or x₁, x₁ → total,
   y₁ → yₙ or y_j. P16d2 changes which unknowns its relation joins, where
   stages.json writes `x_n = x_1`, a stage with no placeholder.
   - The strongest text against this is METRICS.md rule 19: "any stage,
     order or hidden variant may leave any of its places unknown". That
     sentence is about how a relation's evaluator is classed, not about
     what a stage's information may be.
9. **P15d-1, P15d-2: structural.** stages.json writes `<atom> requests`
   and `<atom> releases`. The variants turn a request stage into a release
   and a release stage into a request.
10. **P09e-2: admissible.** stages.json writes two separate placeholders,
    `x = y + <k> and y = x - <k>`. Nothing says they are one constant
    written twice, so making them differ (and the stage inconsistent) is
    a substitution.
11. **New atoms (P15c-1, P15d-2 use ᴄ): within.** Problem 15 names only ᴀ
    and ʙ but fixes no closed set of atoms, and grant's p and q range over
    all values. A ruler who reads the domain as "the problem's atoms"
    would mark these outside.
12. **P05 line 12** ("x > 1 and x ≠ 2 are primitive comparisons") sits in
    Vocabulary but only says what kind of relation they are. stages.json
    writes `x > <k>` and `x != <k>`, so these are constants.

## Every ambiguous case, with both readings (short form)

| line(s) | constant reading | structure reading |
|---|---|---|
| P04b-2 / P04b | x ranges over all values; ᴀ is a value of the problem (SPECIFICATION.md, Values and names; problems/04 line 15) | the placeholder is `<k>`, "an integer" (stages.json about, Q1) |
| P10a-2 / P10a | b − 9 = b + (−9), with `<k>` = −9 (stages.json `b becomes b + <k>`) | + becomes −, a different primitive relation (SPECIFICATION.md, Arithmetic) |
| P10b-2 / P10b | as P10a-2 | as P10a-2 |
| P13-V1 / P13e, P13f | P13e/f have a constant (harnesses/README.md 11.6; variants/README.md), the start they share with P13a; the count n is kept | stages.json gives no placeholder; problems/13 lines 16–18, 79–80 fix ⟨1, …, n⟩ |
| P13-V2 / P13e, P13f | as P13-V1, and −n is an integer at every instance | as P13-V1, and a value defined from n is structural (Q1) |
| P16d-1 / P16d | xₙ = `<k>`; n − 1 is an integer at every n | only P12's facts may depend on n (stages.json); numbers defined from n are structural (Q1) |

## Files read outside the brief's list

- `~/cp-roles/briefs/admissibility-1b-A.md`, the brief
  itself, which I was told to read.
- None other. Output that a few commands printed by the way: the clone's
  top-level directory listing (which names `programs/`, `results/` and so
  on) and the set's file list (which includes `check.py` and a
  `__pycache__`). I opened none of them. I came across no programs,
  results, transcripts or verifier output.

## Counts

By line of the table (145 lines):

| ruling | lines |
|---|---|
| admissible | 113 |
| structural | 24 |
| ambiguous | 8 |

By variant (121):

| ruling | variants |
|---|---|
| admissible | 103 |
| structural | 12: P14-V1, P14-V2, P15d-1, P15d-2, P16a-1, P16a-2, P16b-1, P16b-2, P16c-1, P16c-2, P16d2-1, P16d2-2 |
| ambiguous | 4: P04b-2, P10a-2, P10b-2, P16d-1 |
| differs by sub-problem | 2: P13-V1, P13-V2 (structural on P13a–d, ambiguous on P13e–f) |

Outside the domain: P14-V1 and P14-V2, on P14a, P14b and P14c (6 lines):
READ(r) is placed where stages.json has `<atom>`.
